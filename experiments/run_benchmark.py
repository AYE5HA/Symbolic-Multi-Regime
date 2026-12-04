from __future__ import annotations

import json
import os
import time
from math import hypot
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import yaml

from src.arbiter import MultiRegimeArbiter
from src.baselines import BASELINE_POLICIES, step_baseline_policy
from src.environment import SyntheticSocialEnvironment
from src.regimes import (
    ConstraintConfig,
    DeliberativeReasonerR4,
    PredictiveConstraintEvaluator,
    RegimeExecutor,
    SocialContextEstimator,
    train_and_validate_learner,
)
from src.state import DecisionTraceEntry, NavigationAdapter

SCENARIOS = ("nominal", "intent_shift", "instruction_norm_change", "resource_shock")


def load_config(cfg_path: str = "configs/default_experiment.yaml") -> Dict[str, Any]:
    p = Path(cfg_path)
    if p.exists():
        with p.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


def run_episode(
    adapter: NavigationAdapter,
    learner: Any,
    policy: str,
    scenario: str,
    seed: int = 42,
    max_steps: int = 36,
    dt_s: float = 0.25,
    initial_budget: float = 40.0,
    shock_initial_budget: float = 14.0,
    enable_safety_shield: bool = True,
    risk_samples: int = 128,
    max_r4_calls: int = 3,
    shock_extra_delay_ms: float = 35.0,
) -> Dict[str, Any]:
    ev = PredictiveConstraintEvaluator(ConstraintConfig(risk_samples=risk_samples, random_seed=seed))
    ctx = SocialContextEstimator(learner=learner)
    r4 = DeliberativeReasonerR4(max_live_calls_per_episode=max_r4_calls)
    executor = RegimeExecutor(ev, enable_safety_shield=enable_safety_shield)
    arbiter = MultiRegimeArbiter(executor, ctx, r4_reasoner=r4)

    shock = scenario == "resource_shock"
    budget = shock_initial_budget if shock else initial_budget
    world = adapter.reset(scenario=scenario, seed=seed, dt_s=dt_s)

    start_pos = world.robot.position
    init_goal_dist = max(start_pos.distance_to(world.mission.goal), 1e-6)
    traj: List[Tuple[float, float]] = [start_pos.to_tuple()]
    path_len_m = 0.0

    traces: List[DecisionTraceEntry] = []
    clearances: List[float] = []
    step_latencies: List[float] = []
    r4_latencies: List[float] = []
    soc_violations = 0
    hard_viols_total = 0
    overrides = 0
    collided = False
    reached = False
    final_goal_dist = init_goal_dist

    t_ep0 = time.perf_counter()
    for step in range(max_steps):
        t_step0 = time.perf_counter()
        out = step_baseline_policy(arbiter, policy=policy, world=world, remaining_budget=budget, resource_shock=shock)

        effective_cost = out.budget_cost * (1.75 if (shock and out.budget_cost > 0.5) else 1.0)
        if shock and out.budget_cost > 0.5:
            time.sleep(shock_extra_delay_ms / 1000.0)

        step_ms = (time.perf_counter() - t_step0) * 1000.0
        step_latencies.append(step_ms)

        budget = max(0.0, budget - effective_cost)
        next_world, step_collided, step_reached = adapter.step(out.velocity)

        prev_xy = traj[-1]
        curr_xy = next_world.robot.position.to_tuple()
        path_len_m += hypot(curr_xy[0] - prev_xy[0], curr_xy[1] - prev_xy[1])
        traj.append(curr_xy)

        if out.safety_override:
            overrides += 1
        if out.r4_latency_ms > 0:
            r4_latencies.append(out.r4_latency_ms)

        inst_clrs: List[float] = []
        r_pos = next_world.robot.position
        r_rad = next_world.robot.radius_m
        step_soc_viol = False
        for h in next_world.humans:
            d = r_pos.distance_to(h.position) - r_rad - h.radius_m
            inst_clrs.append(d)
            if d < 0.75:
                step_soc_viol = True
        for o in next_world.obstacles:
            inst_clrs.append(r_pos.distance_to(o.center) - r_rad - o.radius_m)
        if next_world.mission.restricted_zone_center is not None and next_world.mission.restricted_zone_radius_m > 0:
            inst_clrs.append(
                r_pos.distance_to(next_world.mission.restricted_zone_center)
                - r_rad
                - next_world.mission.restricted_zone_radius_m
            )

        if step_soc_viol:
            soc_violations += 1
        hard_viols_total += out.hard_violations_count

        min_c = min(inst_clrs) if inst_clrs else 10.0
        clearances.append(min_c)
        final_goal_dist = r_pos.distance_to(next_world.mission.goal)

        vel_norm = hypot(out.velocity.x, out.velocity.y)
        consistent = not (enable_safety_shield and vel_norm > world.robot.max_speed_mps + 1e-6)
        if out.safety_override and not enable_safety_shield:
            consistent = False

        traces.append(
            DecisionTraceEntry(
                step=step,
                time_s=world.time_s,
                selected_regime=out.regime,
                orchestrator_predicate=out.predicate,
                remaining_budget=round(budget, 3),
                min_clearance_m=round(min_c, 3),
                max_risk_est=round(out.max_risk, 3),
                social_violation_step=step_soc_viol,
                hard_violations_count=out.hard_violations_count,
                safety_override=out.safety_override,
                r4_api_used=out.r4_api_used,
                r4_status=out.r4_status,
                r4_tokens_used=out.r4_tokens_used,
                r4_rationale_note=out.r4_rationale_note,
                decision_latency_ms=round(step_ms, 3),
                command_vel=(round(out.velocity.x, 3), round(out.velocity.y, 3)),
                trace_consistent=consistent,
            )
        )

        world = next_world
        if step_collided:
            collided = True
            break
        if step_reached:
            reached = True
            break

    ep_ms = (time.perf_counter() - t_ep0) * 1000.0
    straight_dist = max(start_pos.distance_to(world.mission.goal), 1e-6)
    path_efficiency = min(1.0, straight_dist / max(path_len_m, 1e-6)) if reached else 0.0
    goal_progress_ratio = max(0.0, min(1.0, (init_goal_dist - final_goal_dist) / init_goal_dist))
    trace_consistency_rate = float(np.mean([t.trace_consistent for t in traces])) if traces else 1.0

    return {
        "adapter": adapter.adapter_name,
        "policy": policy,
        "scenario": scenario,
        "seed": seed,
        "shield_enabled": enable_safety_shield,
        "success": float(reached and not collided),
        "collision": float(collided),
        "goal_progress_ratio": round(goal_progress_ratio, 3),
        "path_efficiency": round(path_efficiency, 3),
        "steps": len(traces),
        "final_goal_dist_m": round(final_goal_dist, 3),
        "min_clearance_m": round(min(clearances) if clearances else 0.0, 3),
        "social_violations": soc_violations,
        "hard_viols_pred_total": hard_viols_total,
        "budget_left": round(budget, 2),
        "safety_overrides": overrides,
        "trace_consistency": round(trace_consistency_rate, 3),
        "r4_calls": r4.api_calls,
        "r4_live_api_calls": r4.api_successes,
        "r4_tokens_total": r4.total_tokens,
        "r4_p50_ms": round(float(np.percentile(r4_latencies, 50)), 2) if r4_latencies else 0.0,
        "r4_p95_ms": round(float(np.percentile(r4_latencies, 95)), 2) if r4_latencies else 0.0,
        "step_p50_ms": round(float(np.percentile(step_latencies, 50)), 2) if step_latencies else 0.0,
        "step_p95_ms": round(float(np.percentile(step_latencies, 95)), 2) if step_latencies else 0.0,
        "episode_ms": round(ep_ms, 2),
        "traj": traj,
        "clearances": clearances,
    }


def main(cfg_path: str = "configs/default_experiment.yaml") -> None:
    cfg = load_config(cfg_path)
    exp_cfg = cfg.get("experiment", {})
    seeds = list(exp_cfg.get("seeds", [42, 43, 44, 45, 46]))
    scenarios = tuple(cfg.get("scenarios", SCENARIOS))
    policies = tuple(cfg.get("policies", BASELINE_POLICIES))
    out_dir = cfg.get("output", {}).get("results_dir", "results")
    os.makedirs(out_dir, exist_ok=True)

    learner, r2_metrics = train_and_validate_learner(seed=seeds[0] if seeds else 42)
    adapter = SyntheticSocialEnvironment()

    ep_rows: List[Dict[str, Any]] = []
    sample_trajs: Dict[str, Any] = {}

    for sc in scenarios:
        for pol in policies:
            for sd in seeds:
                ep = run_episode(
                    adapter=adapter,
                    learner=learner,
                    policy=pol,
                    scenario=sc,
                    seed=sd,
                    max_steps=int(exp_cfg.get("max_steps", 36)),
                    dt_s=float(exp_cfg.get("dt_s", 0.25)),
                    initial_budget=float(exp_cfg.get("initial_budget", 40.0)),
                    shock_initial_budget=float(exp_cfg.get("shock_initial_budget", 14.0)),
                    enable_safety_shield=True,
                    risk_samples=int(exp_cfg.get("risk_samples", 128)),
                    max_r4_calls=int(exp_cfg.get("max_r4_calls_per_episode", 3)),
                )
                ep_rows.append({k: v for k, v in ep.items() if k not in ("traj", "clearances")})
                if sc == "intent_shift" and sd == seeds[0]:
                    sample_trajs[pol] = {"traj": ep["traj"], "clearances": ep["clearances"]}

    h3_rows: List[Dict[str, Any]] = []
    for sc in ("intent_shift", "instruction_norm_change"):
        for pol_h3 in ("B0_reactive", "adaptive_multi_regime"):
            for shield_flag in (True, False):
                for sd in seeds:
                    ep = run_episode(
                        adapter=adapter,
                        learner=learner,
                        policy=pol_h3,
                        scenario=sc,
                        seed=sd,
                        enable_safety_shield=shield_flag,
                    )
                    h3_rows.append(
                        {
                            "scenario": sc,
                            "policy": pol_h3,
                            "seed": sd,
                            "r1_shield_enabled": shield_flag,
                            "success": ep["success"],
                            "collision": ep["collision"],
                            "min_clearance_m": ep["min_clearance_m"],
                            "social_violations": ep["social_violations"],
                            "safety_overrides": ep["safety_overrides"],
                        }
                    )

    df_ep = pd.DataFrame(ep_rows)
    df_bench = df_ep.groupby(["scenario", "policy"], as_index=False).agg(
        success_mean=("success", "mean"),
        success_std=("success", "std"),
        collision_mean=("collision", "mean"),
        progress_mean=("goal_progress_ratio", "mean"),
        path_eff_mean=("path_efficiency", "mean"),
        min_clr_mean=("min_clearance_m", "mean"),
        soc_viol_mean=("social_violations", "mean"),
        budget_left_mean=("budget_left", "mean"),
        overrides_mean=("safety_overrides", "mean"),
        live_api_sum=("r4_live_api_calls", "sum"),
        r4_tokens_sum=("r4_tokens_total", "sum"),
        step_p50_ms=("step_p50_ms", "mean"),
        step_p95_ms=("step_p95_ms", "mean"),
    )
    df_h3 = (
        pd.DataFrame(h3_rows)
        .groupby(["scenario", "policy", "r1_shield_enabled"], as_index=False)
        .agg(
            success_mean=("success", "mean"),
            collision_mean=("collision", "mean"),
            min_clr_mean=("min_clearance_m", "mean"),
            soc_viol_mean=("social_violations", "mean"),
            overrides_mean=("safety_overrides", "mean"),
        )
    )

    df_bench.to_csv(os.path.join(out_dir, "benchmark_summary.csv"), index=False)
    df_h3.to_csv(os.path.join(out_dir, "h3_shield_ablation.csv"), index=False)
    with open(os.path.join(out_dir, "metrics"), "w", encoding="utf-8") as f:
        json.dump({"r2_validation": r2_metrics, "rows": ep_rows}, f, indent=2)
    with open(os.path.join(out_dir, "intent_shift_sample.json"), "w", encoding="utf-8") as f:
        json.dump(sample_trajs, f, indent=2)

    print(df_bench.to_string(index=False))
    print("\n--- H3 Shield Ablation ---")
    print(df_h3.to_string(index=False))


if __name__ == "__main__":
    main()

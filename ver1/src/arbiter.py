from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .regimes import DeliberativeReasonerR4, RegimeExecutor, SocialContextEstimator
from .state import Vec2, WorldState


@dataclass(frozen=True, slots=True)
class ArbiterDecision:
    regime: str
    predicate: str
    velocity: Vec2
    budget_cost: float
    safety_override: bool
    r4_api_used: bool
    r4_status: str
    r4_tokens_used: int
    r4_latency_ms: float
    r4_rationale_note: str
    max_risk: float
    min_clearance: float
    social_violation_pred: bool
    hard_violations_count: int


class MultiRegimeArbiter:
    """Dynamically chooses R0/R3/R4 regimes based on state, ambiguity, and budget."""

    def __init__(
        self,
        executor: RegimeExecutor,
        context_est: SocialContextEstimator,
        r4_reasoner: Optional[DeliberativeReasonerR4] = None,
    ) -> None:
        self.executor = executor
        self.context = context_est
        self.r4 = r4_reasoner or DeliberativeReasonerR4()

    def decide(
        self,
        world: WorldState,
        policy: str,
        remaining_budget: float,
        resource_shock: bool = False,
    ) -> ArbiterDecision:
        ctx = self.context.update(world)
        api_used = False
        r4_status = "not_invoked"
        r4_tokens = 0
        r4_ms = 0.0
        rationale_note = "no_r4_deliberation"

        if policy == "B0_reactive":
            regime = "R0+R1" if self.executor.enable_safety_shield else "R0_unshielded"
            predicate = "fixed_reactive"
            prop = self.executor.r0_reflexive(world)
            cost = 0.1
        elif policy == "B1_fixed_pipeline":
            regime = "R2+R3+R1"
            predicate = "fixed_plan"
            prop = self.executor.r3_plan(world, ctx)
            cost = 1.0
        elif policy == "B2_act_think_budget":
            ambig = any(
                len([b for b in e.behaviours if b.evidence_available]) >= 2
                and (
                    sorted((b.confidence for b in e.behaviours if b.evidence_available), reverse=True)[0]
                    - sorted((b.confidence for b in e.behaviours if b.evidence_available), reverse=True)[1]
                )
                < 0.12
                for e in ctx.human_estimates
            )
            if not resource_shock and remaining_budget > 25.0 and ambig:
                ang, _, rationale_note, api_used, r4_status, r4_tokens, r4_ms = self.r4.propose_deliberation(world, ctx)
                regime = "R4_think+R1"
                predicate = f"act_think:budget={remaining_budget:.1f}>25_and_ambig"
                prop = self.executor.r3_plan(world, ctx, target_heading=ang)
                cost = 2.5
            else:
                regime = "R0_act+R1"
                predicate = f"act_think:fast(shock={resource_shock},budget={remaining_budget:.1f})"
                prop = self.executor.r0_reflexive(world)
                cost = 0.2
        elif policy == "adaptive_multi_regime":
            near_humans = [e for e in ctx.human_estimates if e.features.distance_to_robot_m < 4.2]
            ambig = any(
                len([b for b in e.behaviours if b.evidence_available]) >= 2
                and (
                    sorted((b.confidence for b in e.behaviours if b.evidence_available), reverse=True)[0]
                    - sorted((b.confidence for b in e.behaviours if b.evidence_available), reverse=True)[1]
                )
                < 0.15
                for e in near_humans
            )
            mission_shifted = world.mission.instruction_revision > 0 and (world.time_s - world.mission.changed_at_s) < 1.5

            if resource_shock or remaining_budget <= 12.0:
                regime = "R0_conserve+R1"
                predicate = f"conserve:shock={resource_shock}_or_budget={remaining_budget:.1f}<=12"
                prop = self.executor.r0_reflexive(world)
                cost = 0.15
            elif (ambig or mission_shifted) and remaining_budget >= 6.0:
                ang, hint, rationale_note, api_used, r4_status, r4_tokens, r4_ms = self.r4.propose_deliberation(world, ctx)
                regime = "R4_deliberate+R3+R1"
                predicate = f"deliberate:ambig={ambig}_shifted={mission_shifted}_hint={hint}"
                prop = self.executor.r0_reflexive(world) if hint == "R0" else self.executor.r3_plan(world, ctx, target_heading=ang)
                cost = 2.0
            elif near_humans:
                regime = "R3_plan+R1"
                predicate = f"local_plan:near={len(near_humans)}"
                prop = self.executor.r3_plan(world, ctx)
                cost = 1.0
            else:
                regime = "R0_cruise+R1"
                predicate = "cruise:open_path"
                prop = self.executor.r0_reflexive(world)
                cost = 0.2
        else:
            raise ValueError(f"Unknown policy: {policy}")

        final_v, overridden, assess = self.executor.r1_shield(world, prop)
        min_clr = min(assess.minimum_static_clearance_m, assess.minimum_human_clearance_m)
        soc_viol_pred = any(hr.social_space_violation for hr in assess.human_risks)

        return ArbiterDecision(
            regime=regime,
            predicate=predicate,
            velocity=final_v,
            budget_cost=cost,
            safety_override=overridden,
            r4_api_used=api_used,
            r4_status=r4_status,
            r4_tokens_used=r4_tokens,
            r4_latency_ms=r4_ms,
            r4_rationale_note=rationale_note,
            max_risk=assess.max_human_risk,
            min_clearance=min_clr,
            social_violation_pred=soc_viol_pred,
            hard_violations_count=len(assess.hard_violations),
        )

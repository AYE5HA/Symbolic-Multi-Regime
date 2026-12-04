from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from math import exp, sqrt
from random import Random
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from pydantic import BaseModel, Field

from .state import HumanTrack, Vec2, WorldState

BEHAVIOUR_LABELS = (
    "yielding_like_response",
    "hurried_movement",
    "stationary_blockage",
    "crossing",
)

FEATURE_NAMES = (
    "distance_to_robot",
    "human_speed",
    "relative_closing_speed",
    "predicted_minimum_separation",
    "time_to_closest_approach",
    "distance_to_mission_path",
    "speed_change",
    "position_uncertainty",
    "velocity_uncertainty",
)

R4_MODEL_NAME = "gemini-2.5-flash"


@dataclass(frozen=True, slots=True)
class ConstraintConfig:
    prediction_horizon_s: float = 2.5
    prediction_steps: int = 21
    risk_samples: int = 128
    physical_safety_margin_m: float = 0.12
    personal_space_buffer_m: float = 0.75
    random_seed: int = 42


@dataclass(frozen=True, slots=True)
class HumanRisk:
    human_id: str
    nominal_minimum_clearance_m: float
    estimated_collision_risk: float
    collision_samples: int
    sample_count: int
    risk_standard_error: float
    confidence_interval_95: Tuple[float, float]
    social_space_violation: bool


@dataclass(frozen=True, slots=True)
class ObstacleAssessment:
    obstacle_id: str
    minimum_clearance_m: float
    physical_violation: bool


@dataclass(frozen=True, slots=True)
class ConstraintAssessment:
    candidate_velocity: Vec2
    speed_limit_violation: bool
    hard_violations: Tuple[str, ...]
    human_risks: Tuple[HumanRisk, ...]
    obstacle_assessments: Tuple[ObstacleAssessment, ...]
    minimum_static_clearance_m: float
    minimum_human_clearance_m: float
    max_human_risk: float

    @property
    def feasible(self) -> bool:
        return not self.hard_violations


@dataclass(frozen=True, slots=True)
class CandidateRiskAssessment:
    assessments: Tuple[ConstraintAssessment, ...]

    @property
    def candidate_count(self) -> int:
        return len(self.assessments)


def _closest_approach(rel_pos: Vec2, rel_vel: Vec2, horizon_s: float) -> Tuple[float, float]:
    spd_sq = rel_vel.dot(rel_vel)
    if spd_sq <= 1e-18:
        t_c = 0.0
    else:
        t_c = min(max(-rel_pos.dot(rel_vel) / spd_sq, 0.0), horizon_s)
    sep = (rel_pos + rel_vel.scaled(t_c)).norm
    return t_c, sep


def _wilson_interval(successes: int, trials: int, z: float = 1.96) -> Tuple[float, float]:
    p = successes / trials
    z2 = z * z
    denom = 1.0 + z2 / trials
    center = (p + z2 / (2.0 * trials)) / denom
    rad = z * sqrt(max(0.0, p * (1.0 - p) / trials + z2 / (4.0 * trials ** 2))) / denom
    return max(0.0, center - rad), min(1.0, center + rad)


class PredictiveConstraintEvaluator:
    """R1 safety & Monte Carlo risk check over a constant-velocity horizon."""

    def __init__(self, config: Optional[ConstraintConfig] = None) -> None:
        self.config = config or ConstraintConfig()

    def _sample_human_trajectories(
        self, world: WorldState, human: HumanTrack, idx: int
    ) -> Tuple[Vec2, float, np.ndarray, np.ndarray]:
        cfg = self.config
        obs_age = max(0.0, world.time_s - human.observed_at_s)
        curr_pos = human.position + human.velocity.scaled(obs_age)
        pos_sigma = sqrt(human.position_sigma_m ** 2 + (obs_age * human.velocity_sigma_mps) ** 2)

        rng = np.random.default_rng(cfg.random_seed + idx * 1_000_003)
        n = cfg.risk_samples
        s_px = curr_pos.x + rng.normal(0.0, pos_sigma, size=(n, 1))
        s_py = curr_pos.y + rng.normal(0.0, pos_sigma, size=(n, 1))
        s_vx = human.velocity.x + rng.normal(0.0, human.velocity_sigma_mps, size=(n, 1))
        s_vy = human.velocity.y + rng.normal(0.0, human.velocity_sigma_mps, size=(n, 1))

        times = np.linspace(0.0, cfg.prediction_horizon_s, cfg.prediction_steps)[None, :]
        return curr_pos, float(times[0, -1]), s_px + s_vx * times, s_py + s_vy * times

    def _risk_from_precomputed(
        self,
        world: WorldState,
        cand_vel: Vec2,
        human: HumanTrack,
        curr_pos: Vec2,
        horizon_s: float,
        hx_t: np.ndarray,
        hy_t: np.ndarray,
    ) -> HumanRisk:
        cfg = self.config
        robot = world.robot
        rel_pos = curr_pos - robot.position
        rel_vel = human.velocity - cand_vel
        _, nom_sep = _closest_approach(rel_pos, rel_vel, horizon_s)
        nom_clr = nom_sep - robot.radius_m - human.radius_m
        social_limit = (
            robot.radius_m + human.radius_m + cfg.physical_safety_margin_m + cfg.personal_space_buffer_m
        )

        times = np.linspace(0.0, horizon_s, cfg.prediction_steps)[None, :]
        rx_t = robot.position.x + cand_vel.x * times
        ry_t = robot.position.y + cand_vel.y * times
        dist_t = np.hypot(hx_t - rx_t, hy_t - ry_t)
        comb_rad = robot.radius_m + human.radius_m + cfg.physical_safety_margin_m

        hits = int(np.any(dist_t <= comb_rad, axis=1).sum())
        n = cfg.risk_samples
        risk = hits / n
        se = sqrt(max(0.0, risk * (1.0 - risk) / n))
        return HumanRisk(
            human_id=human.track_id,
            nominal_minimum_clearance_m=nom_clr,
            estimated_collision_risk=risk,
            collision_samples=hits,
            sample_count=n,
            risk_standard_error=se,
            confidence_interval_95=_wilson_interval(hits, n),
            social_space_violation=nom_sep < social_limit,
        )

    def evaluate(self, world: WorldState, cand_vel: Vec2) -> ConstraintAssessment:
        cfg = self.config
        robot = world.robot
        hard_viols: List[str] = []
        human_risks: List[HumanRisk] = []
        obs_asses: List[ObstacleAssessment] = []

        if cand_vel.norm > robot.max_speed_mps + 1e-9:
            hard_viols.append("robot:speed_limit")

        if world.mission.restricted_zone_center is not None and world.mission.restricted_zone_radius_m > 0:
            _, z_sep = _closest_approach(
                world.mission.restricted_zone_center - robot.position,
                cand_vel.scaled(-1.0),
                cfg.prediction_horizon_s,
            )
            if z_sep - robot.radius_m - world.mission.restricted_zone_radius_m <= 0.0:
                hard_viols.append("mission:restricted_zone")

        static_clrs: List[float] = []
        for obs in world.obstacles:
            _, sep = _closest_approach(
                obs.center - robot.position,
                cand_vel.scaled(-1.0),
                cfg.prediction_horizon_s,
            )
            clr = sep - robot.radius_m - obs.radius_m
            viol = clr <= cfg.physical_safety_margin_m
            if viol:
                hard_viols.append(f"obstacle:{obs.obstacle_id}:physical_clearance")
            static_clrs.append(clr)
            obs_asses.append(ObstacleAssessment(obs.obstacle_id, clr, viol))

        for idx, human in enumerate(world.humans):
            curr_pos, h_s, hx_t, hy_t = self._sample_human_trajectories(world, human, idx)
            hr = self._risk_from_precomputed(world, cand_vel, human, curr_pos, h_s, hx_t, hy_t)
            human_risks.append(hr)
            if hr.nominal_minimum_clearance_m <= cfg.physical_safety_margin_m:
                hard_viols.append(f"human:{human.track_id}:nominal_clearance")

        return ConstraintAssessment(
            candidate_velocity=cand_vel,
            speed_limit_violation=cand_vel.norm > robot.max_speed_mps + 1e-9,
            hard_violations=tuple(hard_viols),
            human_risks=tuple(human_risks),
            obstacle_assessments=tuple(obs_asses),
            minimum_static_clearance_m=min(static_clrs) if static_clrs else float("inf"),
            minimum_human_clearance_m=min((h.nominal_minimum_clearance_m for h in human_risks), default=float("inf")),
            max_human_risk=max((h.estimated_collision_risk for h in human_risks), default=0.0),
        )


def evaluate_candidates(
    evaluator: PredictiveConstraintEvaluator, world: WorldState, cands: Sequence[Vec2]
) -> CandidateRiskAssessment:
    tup = tuple(cands)
    if not tup:
        raise ValueError("At least one candidate velocity is required")
    precomp = [
        (idx, human, *evaluator._sample_human_trajectories(world, human, idx))
        for idx, human in enumerate(world.humans)
    ]
    cfg = evaluator.config
    robot = world.robot
    out_list: List[ConstraintAssessment] = []

    for cand_vel in tup:
        hard_viols: List[str] = []
        human_risks: List[HumanRisk] = []
        obs_asses: List[ObstacleAssessment] = []

        if cand_vel.norm > robot.max_speed_mps + 1e-9:
            hard_viols.append("robot:speed_limit")

        if world.mission.restricted_zone_center is not None and world.mission.restricted_zone_radius_m > 0:
            _, z_sep = _closest_approach(
                world.mission.restricted_zone_center - robot.position,
                cand_vel.scaled(-1.0),
                cfg.prediction_horizon_s,
            )
            if z_sep - robot.radius_m - world.mission.restricted_zone_radius_m <= 0.0:
                hard_viols.append("mission:restricted_zone")

        static_clrs: List[float] = []
        for obs in world.obstacles:
            _, sep = _closest_approach(
                obs.center - robot.position,
                cand_vel.scaled(-1.0),
                cfg.prediction_horizon_s,
            )
            clr = sep - robot.radius_m - obs.radius_m
            viol = clr <= cfg.physical_safety_margin_m
            if viol:
                hard_viols.append(f"obstacle:{obs.obstacle_id}:physical_clearance")
            static_clrs.append(clr)
            obs_asses.append(ObstacleAssessment(obs.obstacle_id, clr, viol))

        for _, human, curr_pos, h_s, hx_t, hy_t in precomp:
            hr = evaluator._risk_from_precomputed(world, cand_vel, human, curr_pos, h_s, hx_t, hy_t)
            human_risks.append(hr)
            if hr.nominal_minimum_clearance_m <= cfg.physical_safety_margin_m:
                hard_viols.append(f"human:{human.track_id}:nominal_clearance")

        out_list.append(
            ConstraintAssessment(
                candidate_velocity=cand_vel,
                speed_limit_violation=cand_vel.norm > robot.max_speed_mps + 1e-9,
                hard_violations=tuple(hard_viols),
                human_risks=tuple(human_risks),
                obstacle_assessments=tuple(obs_asses),
                minimum_static_clearance_m=min(static_clrs) if static_clrs else float("inf"),
                minimum_human_clearance_m=min((h.nominal_minimum_clearance_m for h in human_risks), default=float("inf")),
                max_human_risk=max((h.estimated_collision_risk for h in human_risks), default=0.0),
            )
        )

    return CandidateRiskAssessment(assessments=tuple(out_list))


@dataclass(frozen=True, slots=True)
class BehaviourFeatures:
    distance_to_robot_m: float
    human_speed_mps: float
    relative_closing_speed_mps: float
    predicted_minimum_separation_m: float
    time_to_closest_approach_s: float
    distance_to_mission_path_m: float
    speed_change_mps2: Optional[float]
    position_uncertainty_m: float
    velocity_uncertainty_mps: float

    def as_vector(self) -> Tuple[float, ...]:
        return (
            self.distance_to_robot_m,
            self.human_speed_mps,
            self.relative_closing_speed_mps,
            self.predicted_minimum_separation_m,
            self.time_to_closest_approach_s,
            self.distance_to_mission_path_m,
            self.speed_change_mps2 or 0.0,
            self.position_uncertainty_m,
            self.velocity_uncertainty_mps,
        )


@dataclass(frozen=True, slots=True)
class BehaviourEstimate:
    label: str
    heuristic_evidence: float
    learned_score: Optional[float]
    confidence: float
    uncertainty: float
    evidence_available: bool


@dataclass(frozen=True, slots=True)
class HumanSocialEstimate:
    track_id: str
    features: BehaviourFeatures
    behaviours: Tuple[BehaviourEstimate, ...]

    def for_behaviour(self, label: str) -> BehaviourEstimate:
        for b in self.behaviours:
            if b.label == label:
                return b
        raise KeyError(label)


@dataclass(frozen=True, slots=True)
class SocialContextAssessment:
    episode_id: str
    time_s: float
    human_estimates: Tuple[HumanSocialEstimate, ...]


@dataclass(frozen=True, slots=True)
class Demonstration:
    features: Tuple[float, ...]
    labels: Tuple[int, ...]
    episode_id: str

    def __post_init__(self) -> None:
        if len(self.features) != len(FEATURE_NAMES):
            raise ValueError("Incorrect feature dimension")
        if len(self.labels) != len(BEHAVIOUR_LABELS):
            raise ValueError("Incorrect label dimension")
        if any(v not in (0, 1) for v in self.labels):
            raise ValueError("Labels must be 0 or 1")
        if not self.episode_id.strip():
            raise ValueError("episode_id is required")


class BehaviourLearner:
    """Offline-trained multi-label logistic model; weights stay frozen during episodes."""

    def __init__(self, learning_rate: float = 0.05, epochs: int = 300, l2: float = 0.002) -> None:
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.l2 = l2
        self.means: Optional[List[float]] = None
        self.scales: Optional[List[float]] = None
        self.weights: Optional[List[List[float]]] = None
        self.biases: Optional[List[float]] = None

    @staticmethod
    def _sigmoid(x: float) -> float:
        x = max(-30.0, min(30.0, x))
        return 1.0 / (1.0 + exp(-x))

    def fit(self, demos: Sequence[Demonstration]) -> "BehaviourLearner":
        if len({d.episode_id for d in demos}) < 2:
            raise ValueError("Need demonstrations from at least two episodes")
        dim = len(FEATURE_NAMES)
        rows = [list(d.features) for d in demos]
        self.means = [sum(r[j] for r in rows) / len(rows) for j in range(dim)]
        self.scales = [
            max(sqrt(sum((r[j] - self.means[j]) ** 2 for r in rows) / len(rows)), 1e-6)
            for j in range(dim)
        ]
        norm_rows = [[(r[j] - self.means[j]) / self.scales[j] for j in range(dim)] for r in rows]
        self.weights = [[0.0] * dim for _ in BEHAVIOUR_LABELS]
        self.biases = [0.0] * len(BEHAVIOUR_LABELS)
        n = len(demos)

        for c_idx in range(len(BEHAVIOUR_LABELS)):
            w = self.weights[c_idx]
            b = 0.0
            for _ in range(self.epochs):
                gw = [0.0] * dim
                gb = 0.0
                for x_row, demo in zip(norm_rows, demos):
                    pred = self._sigmoid(sum(w[j] * x_row[j] for j in range(dim)) + b)
                    err = pred - demo.labels[c_idx]
                    for j in range(dim):
                        gw[j] += err * x_row[j]
                    gb += err
                for j in range(dim):
                    w[j] -= self.learning_rate * (gw[j] / n + self.l2 * w[j])
                b -= self.learning_rate * (gb / n)
            self.biases[c_idx] = b
        return self

    def predict(self, feats: BehaviourFeatures) -> Dict[str, float]:
        if self.means is None or self.scales is None or self.weights is None or self.biases is None:
            raise RuntimeError("BehaviourLearner must be fitted first")
        row = feats.as_vector()
        x = [(row[j] - self.means[j]) / self.scales[j] for j in range(len(FEATURE_NAMES))]
        return {
            lbl: self._sigmoid(
                sum(self.weights[idx][j] * x[j] for j in range(len(FEATURE_NAMES))) + self.biases[idx]
            )
            for idx, lbl in enumerate(BEHAVIOUR_LABELS)
        }


def train_and_validate_learner(seed: int = 42) -> Tuple[BehaviourLearner, Dict[str, Any]]:
    rng = Random(seed)
    demos: List[Demonstration] = []
    for ep in range(10):
        ep_id = f"ep_{ep:02d}"
        for _ in range(4):
            mode = rng.choice(["yield", "hurry", "block", "cross"])
            if mode == "yield":
                f = (rng.uniform(1.4, 3.2), rng.uniform(0.10, 0.45), rng.uniform(0.15, 0.75), rng.uniform(0.45, 1.35), rng.uniform(0.6, 1.8), rng.uniform(0.15, 1.1), rng.uniform(-1.1, -0.35), rng.uniform(0.03, 0.12), rng.uniform(0.05, 0.18))
                y = (1, 0, 0, 0)
            elif mode == "hurry":
                f = (rng.uniform(2.5, 6.0), rng.uniform(1.45, 2.35), rng.uniform(-0.2, 0.8), rng.uniform(1.2, 3.5), rng.uniform(0.8, 2.4), rng.uniform(1.0, 3.8), rng.uniform(-0.15, 0.25), rng.uniform(0.04, 0.15), rng.uniform(0.08, 0.25))
                y = (0, 1, 0, 0)
            elif mode == "block":
                f = (rng.uniform(1.5, 4.5), rng.uniform(0.0, 0.10), rng.uniform(-0.1, 0.4), rng.uniform(0.1, 0.85), rng.uniform(0.5, 2.2), rng.uniform(0.05, 0.80), rng.uniform(-0.05, 0.05), rng.uniform(0.03, 0.10), rng.uniform(0.03, 0.08))
                y = (0, 0, 1, 0)
            else:
                f = (rng.uniform(1.5, 4.0), rng.uniform(0.65, 1.30), rng.uniform(0.35, 1.05), rng.uniform(0.20, 0.95), rng.uniform(0.4, 1.6), rng.uniform(0.4, 2.2), rng.uniform(-0.2, 0.2), rng.uniform(0.04, 0.12), rng.uniform(0.08, 0.20))
                y = (0, 0, 0, 1)
            demos.append(Demonstration(f, y, ep_id))

    val_eps = {"ep_08", "ep_09"}
    train_set = [d for d in demos if d.episode_id not in val_eps]
    val_set = [d for d in demos if d.episode_id in val_eps]

    learner = BehaviourLearner().fit(train_set)
    correct = 0
    for item in val_set:
        f_obj = BehaviourFeatures(
            *item.features[:6],
            speed_change_mps2=item.features[6],
            position_uncertainty_m=item.features[7],
            velocity_uncertainty_mps=item.features[8],
        )
        preds = learner.predict(f_obj)
        for idx, lbl in enumerate(BEHAVIOUR_LABELS):
            if (1 if preds[lbl] >= 0.5 else 0) == item.labels[idx]:
                correct += 1

    return learner, {
        "train_episodes": len({d.episode_id for d in train_set}),
        "val_episodes": len(val_eps),
        "val_label_acc": round(correct / (len(val_set) * len(BEHAVIOUR_LABELS)), 4),
    }


@dataclass(slots=True)
class _TrackHist:
    prev_speed: float
    prev_time: float
    obs_count: int
    smoothed: Dict[str, float]


class SocialContextEstimator:
    """R2 context estimator: within-episode smoothing with frozen offline weights."""

    def __init__(
        self,
        horizon_s: float = 2.5,
        alpha: float = 0.45,
        learner: Optional[BehaviourLearner] = None,
        use_learned_weight: float = 0.5,
    ) -> None:
        self.horizon_s = horizon_s
        self.alpha = alpha
        self.learner = learner
        self.use_learned_weight = float(np.clip(use_learned_weight, 0.0, 1.0))
        self._hist: Dict[str, _TrackHist] = {}
        self._ep_id: Optional[str] = None
        self._last_t: Optional[float] = None

    def reset(self) -> None:
        self._hist.clear()
        self._ep_id = None
        self._last_t = None

    @staticmethod
    def _seg_dist(pt: Vec2, a: Vec2, b: Vec2) -> float:
        seg = b - a
        l2 = seg.dot(seg)
        if l2 <= 1e-12:
            return pt.distance_to(a)
        proj = min(max((pt - a).dot(seg) / l2, 0.0), 1.0)
        return pt.distance_to(a + seg.scaled(proj))

    def update(self, world: WorldState) -> SocialContextAssessment:
        if self._ep_id != world.episode_id:
            self.reset()
            self._ep_id = world.episode_id
        if self._last_t is not None and world.time_s <= self._last_t:
            raise ValueError("Timestamps must increase strictly within an episode")

        active = {h.track_id for h in world.humans}
        self._hist = {k: v for k, v in self._hist.items() if k in active}

        ests: List[HumanSocialEstimate] = []
        for h in world.humans:
            prev = self._hist.get(h.track_id)
            age = max(0.0, world.time_s - h.observed_at_s)
            pos = h.position + h.velocity.scaled(age)
            rel_p = pos - world.robot.position
            rel_v = h.velocity - world.robot.velocity
            dist = rel_p.norm
            spd = h.velocity.norm
            closing = -rel_p.dot(rel_v) / max(dist, 1e-8)

            v_sq = rel_v.dot(rel_v)
            t_c = min(max(-rel_p.dot(rel_v) / v_sq, 0.0), self.horizon_s) if v_sq > 1e-18 else 0.0
            min_sep = (rel_p + rel_v.scaled(t_c)).norm
            path_d = self._seg_dist(pos, world.robot.position, world.mission.goal)

            spd_chg = None
            if prev is not None and (world.time_s - prev.prev_time) > 1e-8:
                spd_chg = (spd - prev.prev_speed) / (world.time_s - prev.prev_time)

            pos_unc = sqrt(h.position_sigma_m ** 2 + (age * h.velocity_sigma_mps) ** 2)
            feats = BehaviourFeatures(
                distance_to_robot_m=dist,
                human_speed_mps=spd,
                relative_closing_speed_mps=closing,
                predicted_minimum_separation_m=min_sep,
                time_to_closest_approach_s=t_c,
                distance_to_mission_path_m=path_d,
                speed_change_mps2=spd_chg,
                position_uncertainty_m=pos_unc,
                velocity_uncertainty_mps=h.velocity_sigma_mps,
            )

            prox = max(0.0, 1.0 - dist / 4.0)
            enc = max(0.0, 1.0 - min_sep / 1.6)
            yielding = min(1.0, max(0.0, -spd_chg / 0.30)) * prox if (spd_chg is not None and dist <= 4.0) else 0.0
            hurried = min(1.0, spd / 1.4)
            blockage = 1.0 if (spd <= 0.12 and path_d <= 0.9) else 0.0
            crossing = enc if spd > 0.12 else 0.0
            raw_ev = {
                "yielding_like_response": yielding,
                "hurried_movement": hurried,
                "stationary_blockage": blockage,
                "crossing": crossing,
            }

            obs_cnt = (prev.obs_count + 1) if prev is not None else 1
            smoothed = raw_ev.copy() if prev is None else {
                lbl: (1.0 - self.alpha) * prev.smoothed[lbl] + self.alpha * raw_ev[lbl]
                for lbl in BEHAVIOUR_LABELS
            }

            learned_scores = self.learner.predict(feats) if self.learner is not None else None
            unc = min(1.0, (pos_unc + h.velocity_sigma_mps) / 4.0)
            b_list: List[BehaviourEstimate] = []
            for lbl in BEHAVIOUR_LABELS:
                avail = not (lbl == "yielding_like_response" and obs_cnt < 2)
                l_score = learned_scores[lbl] if learned_scores is not None else None
                if not avail:
                    conf = 0.0
                elif l_score is not None:
                    w_l = self.use_learned_weight
                    conf = (1.0 - w_l) * smoothed[lbl] + w_l * l_score
                else:
                    conf = smoothed[lbl]
                b_list.append(
                    BehaviourEstimate(
                        label=lbl,
                        heuristic_evidence=smoothed[lbl],
                        learned_score=l_score,
                        confidence=conf,
                        uncertainty=1.0 if not avail else unc,
                        evidence_available=avail,
                    )
                )

            ests.append(HumanSocialEstimate(track_id=h.track_id, features=feats, behaviours=tuple(b_list)))
            self._hist[h.track_id] = _TrackHist(
                prev_speed=spd, prev_time=world.time_s, obs_count=obs_cnt, smoothed=smoothed
            )

        self._last_t = world.time_s
        return SocialContextAssessment(
            episode_id=world.episode_id, time_s=world.time_s, human_estimates=tuple(ests)
        )


class R4DeliberationSchema(BaseModel):
    steering_bias_rad: float = Field(ge=-0.45, le=0.45)
    suggested_regime: str = Field(pattern="^(R0|R3|R4)$")
    confidence: float = Field(ge=0.0, le=1.0)
    rationale_note: str = Field(max_length=180)


def _build_gemini_client() -> Tuple[Optional[Any], Optional[Any], str]:
    key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not key:
        return None, None, "no_api_key"
    try:
        from google import genai  # type: ignore
        from google.genai import types as genai_types  # type: ignore
        return genai.Client(api_key=key), genai_types, "ready"
    except Exception as exc:
        return None, None, f"init_error:{type(exc).__name__}"


class DeliberativeReasonerR4:
    """R4 deliberative call using structured Gemini output when budgeted, with rule fallback."""

    def __init__(self, model: str = R4_MODEL_NAME, max_live_calls_per_episode: int = 3) -> None:
        self.model = model
        self.max_live_calls_per_episode = max_live_calls_per_episode
        self._client, self._types, self._init_status = _build_gemini_client()
        self.api_calls = 0
        self.api_successes = 0
        self.total_tokens = 0
        self.latencies_ms: List[float] = []
        self.last_status = self._init_status

    def propose_deliberation(
        self, world: WorldState, ctx: SocialContextAssessment
    ) -> Tuple[float, Optional[str], str, bool, str, int, float]:
        t0 = time.perf_counter()
        api_used = False
        status = self._init_status
        regime_hint: Optional[str] = None
        tokens_used = 0

        to_goal = world.mission.goal - world.robot.position
        base_ang = float(np.arctan2(to_goal.y, to_goal.x)) if to_goal.norm > 1e-6 else 0.0

        has_block = any(e.for_behaviour("stationary_blockage").confidence >= 0.55 for e in ctx.human_estimates)
        bias_rad = 0.25 if has_block else (0.14 if world.mission.instruction_revision > 0 else 0.0)
        rationale_note = (
            "fallback_rule:blockage_or_revision" if bias_rad != 0.0 else "fallback_rule:nominal_goal"
        )

        if self._client is not None:
            if self.api_successes >= self.max_live_calls_per_episode:
                status = "capped_per_episode"
                rationale_note = "capped_per_episode_fallback"
            else:
                self.api_calls += 1
                try:
                    humans_payload = [
                        {
                            "id": e.track_id,
                            "dist_m": round(e.features.distance_to_robot_m, 2),
                            "min_sep_m": round(e.features.predicted_minimum_separation_m, 2),
                            "behaviours": {
                                b.label: round(b.confidence, 2)
                                for b in e.behaviours
                                if b.evidence_available
                            },
                        }
                        for e in ctx.human_estimates
                    ]
                    zone_str = (
                        f"({world.mission.restricted_zone_center.x:.2f},{world.mission.restricted_zone_center.y:.2f},r={world.mission.restricted_zone_radius_m:.2f})"
                        if world.mission.restricted_zone_center is not None and world.mission.restricted_zone_radius_m > 0
                        else "none"
                    )
                    prompt = (
                        "Suggest a bounded steering bias and regime hint for social navigation.\n"
                        f"Robot=({world.robot.position.x:.2f},{world.robot.position.y:.2f}), "
                        f"Goal=({world.mission.goal.x:.2f},{world.mission.goal.y:.2f}), "
                        f"Urgency={world.mission.urgency:.2f}, Rev={world.mission.instruction_revision}, "
                        f"Zone={zone_str}, Humans={json.dumps(humans_payload)}."
                    )

                    if self._types is not None and hasattr(self._types, "GenerateContentConfig"):
                        cfg = self._types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=R4DeliberationSchema,
                            temperature=0.0,
                        )
                        resp = self._client.models.generate_content(
                            model=self.model, contents=prompt, config=cfg
                        )
                    else:
                        resp = self._client.models.generate_content(model=self.model, contents=prompt)

                    usage = getattr(resp, "usage_metadata", None)
                    if usage is not None:
                        tokens_used = int(getattr(usage, "total_token_count", 0) or 0)
                        self.total_tokens += tokens_used

                    raw_text = (resp.text or "").strip()
                    if raw_text.startswith("```"):
                        raw_text = raw_text.strip("`").replace("json", "", 1).strip()
                    parsed = R4DeliberationSchema.model_validate_json(raw_text)

                    bias_rad = float(np.clip(parsed.steering_bias_rad, -0.45, 0.45))
                    regime_hint = parsed.suggested_regime
                    rationale_note = f"llm_note(conf={parsed.confidence:.2f}): {parsed.rationale_note}"
                    api_used = True
                    status = "ok_live_json"
                    self.api_successes += 1
                except Exception as exc:
                    status = f"fallback_{type(exc).__name__}"
                    rationale_note = f"fallback_error:{type(exc).__name__}"

        dt_ms = (time.perf_counter() - t0) * 1000.0
        self.latencies_ms.append(dt_ms)
        self.last_status = status
        return (
            float(np.clip(base_ang + bias_rad, -np.pi, np.pi)),
            regime_hint,
            rationale_note,
            api_used,
            status,
            tokens_used,
            dt_ms,
        )


class RegimeExecutor:
    """Implements R0 fast control, R1 safety shielding, and R3 local candidate planning."""

    def __init__(self, evaluator: PredictiveConstraintEvaluator, enable_safety_shield: bool = True) -> None:
        self.evaluator = evaluator
        self.enable_safety_shield = enable_safety_shield

    def r0_reflexive(self, world: WorldState) -> Vec2:
        robot = world.robot
        to_goal = world.mission.goal - robot.position
        dist = to_goal.norm
        if dist <= 1e-6:
            return Vec2(0.0, 0.0)
        spd = min(robot.max_speed_mps, dist / max(world.dt_s, 0.1))
        cmd = to_goal.scaled(spd / dist)

        rep = Vec2(0.0, 0.0)
        for h in world.humans:
            diff = robot.position - h.position
            d = diff.norm
            inf = robot.radius_m + h.radius_m + 1.05
            if 1e-6 < d < inf:
                rep = rep + diff.scaled(((inf - d) / inf) * 0.90 / d)
        for o in world.obstacles:
            diff = robot.position - o.center
            d = diff.norm
            inf = robot.radius_m + o.radius_m + 0.90
            if 1e-6 < d < inf:
                rep = rep + diff.scaled(((inf - d) / inf) * 1.00 / d)
        if world.mission.restricted_zone_center is not None and world.mission.restricted_zone_radius_m > 0:
            diff = robot.position - world.mission.restricted_zone_center
            d = diff.norm
            inf = robot.radius_m + world.mission.restricted_zone_radius_m + 0.80
            if 1e-6 < d < inf:
                rep = rep + diff.scaled(((inf - d) / inf) * 1.15 / d)

        out = cmd + rep
        if out.norm > robot.max_speed_mps:
            out = out.scaled(robot.max_speed_mps / out.norm)
        return out

    def r1_shield(self, world: WorldState, proposed: Vec2) -> Tuple[Vec2, bool, ConstraintAssessment]:
        assess = self.evaluator.evaluate(world, proposed)
        if not self.enable_safety_shield:
            return proposed, False, assess
        if assess.feasible and assess.max_human_risk <= 0.30:
            return proposed, False, assess

        candidates: List[Vec2] = [self.r0_reflexive(world)]
        goal_dir = world.mission.goal - world.robot.position
        base_ang = float(np.arctan2(goal_dir.y, goal_dir.x)) if goal_dir.norm > 1e-6 else 0.0
        for ang in base_ang + np.linspace(-np.pi * 0.75, np.pi * 0.75, 9):
            for frac in (0.75, 0.45, 0.20):
                s = world.robot.max_speed_mps * frac
                candidates.append(Vec2(float(np.cos(ang)) * s, float(np.sin(ang)) * s))
        candidates.append(Vec2(0.0, 0.0))

        batch = evaluate_candidates(self.evaluator, world, candidates)
        best_v = Vec2(0.0, 0.0)
        best_a = batch.assessments[-1]
        best_key = (float("inf"), float("inf"))
        for a in batch.assessments:
            c = a.candidate_velocity
            feas_pen = 0.0 if a.feasible else 50.0 + 10.0 * len(a.hard_violations)
            goal_d = Vec2(world.robot.position.x + c.x, world.robot.position.y + c.y).distance_to(world.mission.goal)
            key = (feas_pen + 15.0 * a.max_human_risk, goal_d)
            if key < best_key:
                best_key = key
                best_v = c
                best_a = a

        return best_v, best_v.distance_to(proposed) > 1e-6, best_a

    def r3_plan(self, world: WorldState, ctx: SocialContextAssessment, target_heading: Optional[float] = None) -> Vec2:
        robot = world.robot
        to_goal = world.mission.goal - robot.position
        if to_goal.norm <= 1e-6:
            return Vec2(0.0, 0.0)
        center_ang = target_heading if target_heading is not None else float(np.arctan2(to_goal.y, to_goal.x))
        offsets = np.linspace(-np.pi * 0.6, np.pi * 0.6, 9)
        cands: List[Vec2] = [
            Vec2(
                float(np.cos(float(center_ang + off))) * robot.max_speed_mps * frac,
                float(np.sin(float(center_ang + off))) * robot.max_speed_mps * frac,
            )
            for off in offsets
            for frac in (0.55, 0.85, 1.0)
        ]

        batch = evaluate_candidates(self.evaluator, world, cands)
        best_v = self.r0_reflexive(world)
        best_score = float("inf")
        for item in batch.assessments:
            if not item.feasible:
                continue
            v = item.candidate_velocity
            end_p = Vec2(robot.position.x + v.x * 1.5, robot.position.y + v.y * 1.5)
            goal_rem = end_p.distance_to(world.mission.goal)
            soc_pen = 0.5 * sum(1 for hr in item.human_risks if hr.social_space_violation)
            risk_pen = 14.0 * item.max_human_risk
            sc = goal_rem * (0.75 + 0.5 * world.mission.urgency) + soc_pen + risk_pen
            if sc < best_score:
                best_score = sc
                best_v = v
        return best_v

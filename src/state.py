from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import hypot, isfinite
from typing import Optional, Tuple

import numpy as np


def _require_finite(name: str, value: float) -> None:
    if not isfinite(value):
        raise ValueError(f"{name} must be finite; got {value!r}")


def _require_nonempty(name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


@dataclass(frozen=True, slots=True)
class Vec2:
    x: float
    y: float

    def __post_init__(self) -> None:
        _require_finite("x", self.x)
        _require_finite("y", self.y)

    @property
    def norm(self) -> float:
        return hypot(self.x, self.y)

    def distance_to(self, other: "Vec2") -> float:
        return hypot(self.x - other.x, self.y - other.y)

    def dot(self, other: "Vec2") -> float:
        return self.x * other.x + self.y * other.y

    def __add__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: "Vec2") -> "Vec2":
        return Vec2(self.x - other.x, self.y - other.y)

    def scaled(self, factor: float) -> "Vec2":
        _require_finite("factor", factor)
        return Vec2(self.x * factor, self.y * factor)

    def to_tuple(self) -> Tuple[float, float]:
        return (self.x, self.y)


@dataclass(frozen=True, slots=True)
class HumanTrack:
    track_id: str
    position: Vec2
    velocity: Vec2
    radius_m: float = 0.30
    position_sigma_m: float = 0.05
    velocity_sigma_mps: float = 0.10
    observed_at_s: float = 0.0

    def __post_init__(self) -> None:
        _require_nonempty("track_id", self.track_id)
        for name, val in (
            ("radius_m", self.radius_m),
            ("position_sigma_m", self.position_sigma_m),
            ("velocity_sigma_mps", self.velocity_sigma_mps),
            ("observed_at_s", self.observed_at_s),
        ):
            _require_finite(name, val)
        if self.radius_m <= 0 or self.position_sigma_m < 0 or self.velocity_sigma_mps < 0 or self.observed_at_s < 0:
            raise ValueError("Invalid HumanTrack values")


@dataclass(frozen=True, slots=True)
class CircularObstacle:
    obstacle_id: str
    center: Vec2
    radius_m: float

    def __post_init__(self) -> None:
        _require_nonempty("obstacle_id", self.obstacle_id)
        _require_finite("radius_m", self.radius_m)
        if self.radius_m <= 0:
            raise ValueError("Obstacle radius must be positive")


@dataclass(frozen=True, slots=True)
class RobotState:
    position: Vec2
    velocity: Vec2
    heading_rad: float
    radius_m: float = 0.35
    max_speed_mps: float = 1.4

    def __post_init__(self) -> None:
        for name, val in (
            ("heading_rad", self.heading_rad),
            ("radius_m", self.radius_m),
            ("max_speed_mps", self.max_speed_mps),
        ):
            _require_finite(name, val)
        if self.radius_m <= 0 or self.max_speed_mps <= 0:
            raise ValueError("Robot radius and max speed must be positive")


@dataclass(frozen=True, slots=True)
class MissionState:
    goal: Vec2
    urgency: float = 0.5
    instruction_revision: int = 0
    changed_at_s: float = 0.0
    restricted_zone_center: Optional[Vec2] = None
    restricted_zone_radius_m: float = 0.0

    def __post_init__(self) -> None:
        _require_finite("urgency", self.urgency)
        _require_finite("changed_at_s", self.changed_at_s)
        _require_finite("restricted_zone_radius_m", self.restricted_zone_radius_m)
        if not 0.0 <= self.urgency <= 1.0:
            raise ValueError("Mission urgency must be between 0.0 and 1.0")
        if self.instruction_revision < 0 or self.changed_at_s < 0 or self.restricted_zone_radius_m < 0:
            raise ValueError("Invalid mission timing or zone values")


@dataclass(frozen=True, slots=True)
class WorldState:
    episode_id: str
    time_s: float
    dt_s: float
    robot: RobotState
    mission: MissionState
    humans: Tuple[HumanTrack, ...] = ()
    obstacles: Tuple[CircularObstacle, ...] = ()

    def __post_init__(self) -> None:
        _require_nonempty("episode_id", self.episode_id)
        _require_finite("time_s", self.time_s)
        _require_finite("dt_s", self.dt_s)
        if self.time_s < 0 or self.dt_s <= 0:
            raise ValueError("Invalid time_s or dt_s")
        humans = tuple(self.humans)
        obstacles = tuple(self.obstacles)
        object.__setattr__(self, "humans", humans)
        object.__setattr__(self, "obstacles", obstacles)
        if len({h.track_id for h in humans}) != len(humans):
            raise ValueError("Human track IDs must be unique")
        if len({o.obstacle_id for o in obstacles}) != len(obstacles):
            raise ValueError("Obstacle IDs must be unique")
        tol = 1e-9
        if self.mission.changed_at_s > self.time_s + tol:
            raise ValueError("Mission change cannot be in the future")
        if any(h.observed_at_s > self.time_s + tol for h in humans):
            raise ValueError("Human observation cannot be in the future")


@dataclass(frozen=True, slots=True)
class DecisionTraceEntry:
    step: int
    time_s: float
    selected_regime: str
    orchestrator_predicate: str
    remaining_budget: float
    min_clearance_m: float
    max_risk_est: float
    social_violation_step: bool
    hard_violations_count: int
    safety_override: bool
    r4_api_used: bool
    r4_status: str
    r4_tokens_used: int
    r4_rationale_note: str
    decision_latency_ms: float
    command_vel: Tuple[float, float]
    trace_consistent: bool


class NavigationAdapter(ABC):
    adapter_name: str = "base"

    @abstractmethod
    def reset(self, scenario: str, seed: int, dt_s: float = 0.25) -> WorldState:
        raise NotImplementedError

    @abstractmethod
    def step(self, command_vel: Vec2) -> Tuple[WorldState, bool, bool]:
        raise NotImplementedError


class UnverifiedSimulatorAdapter(NavigationAdapter):
    """Guard for external simulators until installed and smoke-tested in this runtime."""

    def __init__(self, target_name: str) -> None:
        self.adapter_name = target_name

    def reset(self, scenario: str, seed: int, dt_s: float = 0.25) -> WorldState:
        raise RuntimeError(f"Simulator '{self.adapter_name}' is not verified in this environment.")

    def step(self, command_vel: Vec2) -> Tuple[WorldState, bool, bool]:
        raise RuntimeError(f"Simulator '{self.adapter_name}' is not verified in this environment.")

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from .arbiter import ArbiterDecision, MultiRegimeArbiter
from .state import WorldState

BASELINE_POLICIES: Tuple[str, ...] = (
    "B0_reactive",
    "B1_fixed_pipeline",
    "B2_act_think_budget",
    "adaptive_multi_regime",
)


@dataclass(frozen=True, slots=True)
class PolicySpec:
    name: str
    description: str
    uses_r4: bool


POLICY_SPECS = {
    "B0_reactive": PolicySpec("B0_reactive", "Fast reactive motion + R1 shield", False),
    "B1_fixed_pipeline": PolicySpec("B1_fixed_pipeline", "Fixed R2 context + R3 candidate planning + R1 shield", False),
    "B2_act_think_budget": PolicySpec("B2_act_think_budget", "Budgeted R4 thinking on ambiguity, fast R0 otherwise", True),
    "adaptive_multi_regime": PolicySpec("adaptive_multi_regime", "Dynamic R0/R3/R4 switching by context & budget", True),
}


def step_baseline_policy(
    arbiter: MultiRegimeArbiter,
    policy: str,
    world: WorldState,
    remaining_budget: float,
    resource_shock: bool = False,
) -> ArbiterDecision:
    if policy not in POLICY_SPECS:
        raise ValueError(f"Unsupported policy '{policy}'")
    return arbiter.decide(world, policy=policy, remaining_budget=remaining_budget, resource_shock=resource_shock)

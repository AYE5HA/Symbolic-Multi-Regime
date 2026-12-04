# Ver2 pilot experiment report

This report documents the Ver2 synthetic 2D pilot. It is linked from the repository front page, but the pilot code remains on the separate `ver2-notebook` branch. The main-branch source code is the earlier Ver1 baseline.

## Evaluation question and scope

> In this synthetic 2D testbed, how does adaptive multi-regime orchestration compare with the implemented baselines on task performance, simulated safety/social proxies, and abstract reasoning-budget use?

The pilot evaluates selected parts of the broader framework. It is not an external social-navigation benchmark and does not establish real-world navigation safety, human-judged social appropriateness, or actual foundation-model inference-cost performance.

The R2 learner in this notebook is trained on synthetic demonstration examples generated in the notebook. It has not been validated on human-collected or public pedestrian-trajectory data.

## Experimental setup

- **Environment:** `synthetic_social_2d_v2`
- **Scenarios:** nominal, intent shift, instruction/norm change, and resource shock
- **Policies:** five
- **Seeds:** 42–46 (five paired seeds)
- **Main benchmark:** 100 episodes (4 scenarios × 5 policies × 5 seeds)
- **R1 shield ablation:** 40 episodes (2 scenarios × 2 policies × 2 shield settings × 5 seeds)
- **Maximum episode length:** 36 steps

### Policies

| Policy | Description |
|---|---|
| B0 — Reactive | Fixed reactive navigation. |
| B1 — Fixed pipeline | Fixed local planning pipeline. |
| B2 — Project-defined Act/Think budget | A heuristic baseline that switches between reactive action and deeper reasoning according to ambiguity and remaining budget. This is a project-defined comparator, not a reproduction of RARRL. |
| B3 — Full reasoning stack | Requests the local symbolic, retrieval, planning, critic and R4 stack while budget and the per-episode call cap permit. It is budget-capped, not an always-live LLM baseline. |
| Adaptive multi-regime | Composes reasoning capabilities according to the current situation and available budget. |

B2 uses the notebook's own heuristic: it requests R4-guided planning when the human-behaviour estimate is ambiguous, the remaining budget is above its threshold, and there is no resource shock; otherwise it uses the reactive path. This is inspired by the broader act-versus-reason allocation problem, but it should not be described as an implementation or replication of RARRL.

## Metrics

| Field | Meaning |
|---|---|
| `success_mean` | Fraction of episodes reaching the goal zone (within 0.85 m) without collision. |
| `collision_mean` | Fraction of episodes with a collision. |
| `progress_m_mean` | Mean reduction in distance to the active mission goal, in metres. |
| `soc_viol_mean` | Mean number of episode steps with human clearance below 0.75 m; swept-segment checks are included. |
| `min_clr_mean` | Mean per-episode minimum clearance, in metres. |
| `budget_left_mean` | Mean remaining abstract reasoning-budget units. |

The social-clearance measure is a simulated proxy, not a human assessment of social appropriateness. The risk estimate is not a calibrated collision probability or formal safety guarantee.

## Main benchmark results

Each row is the mean over five seeds for the scenario-policy pair.

| Scenario | Policy | `success_mean` | `collision_mean` | `progress_m_mean` (m) | `soc_viol_mean` (steps/episode) | `min_clr_mean` (m) | `budget_left_mean` (abstract units) |
|---|---|---:|---:|---:|---:|---:|---:|
| `nominal` | `B0_reactive` | 1.000 | 0.000 | 10.5966 | 6.400 | 0.5856 | 40.000 |
| `nominal` | `B1_fixed_pipeline` | 1.000 | 0.000 | 10.6414 | 0.600 | 0.8448 | 0.080 |
| `nominal` | `B2_act_think_budget` | 1.000 | 0.000 | 10.6414 | 0.600 | 0.8448 | 0.080 |
| `nominal` | `B3_full_reasoning_stack` | 1.000 | 0.000 | 10.6004 | 2.600 | 0.7164 | 0.000 |
| `nominal` | `adaptive_multi_regime` | 1.000 | 0.000 | 10.5646 | 1.400 | 0.8248 | 0.000 |
| `intent_shift` | `B0_reactive` | 1.000 | 0.000 | 10.6530 | 3.800 | 0.5982 | 40.000 |
| `intent_shift` | `B1_fixed_pipeline` | 1.000 | 0.000 | 10.6128 | 0.000 | 0.8616 | 0.080 |
| `intent_shift` | `B2_act_think_budget` | 1.000 | 0.000 | 10.6128 | 0.000 | 0.8616 | 7.264 |
| `intent_shift` | `B3_full_reasoning_stack` | 1.000 | 0.000 | 10.6190 | 2.600 | 0.6714 | 0.000 |
| `intent_shift` | `adaptive_multi_regime` | 1.000 | 0.000 | 10.6698 | 0.000 | 0.9840 | 0.008 |
| `instruction_norm_change` | `B0_reactive` | 1.000 | 0.000 | 9.8552 | 2.800 | 0.2926 | 40.000 |
| `instruction_norm_change` | `B1_fixed_pipeline` | 1.000 | 0.000 | 9.8034 | 3.400 | 0.3630 | 0.864 |
| `instruction_norm_change` | `B2_act_think_budget` | 1.000 | 0.000 | 9.9398 | 2.600 | 0.4258 | 0.096 |
| `instruction_norm_change` | `B3_full_reasoning_stack` | 0.800 | 0.000 | 9.9856 | 4.800 | 0.2892 | 0.000 |
| `instruction_norm_change` | `adaptive_multi_regime` | 1.000 | 0.000 | 9.8466 | 2.600 | 0.3616 | 0.000 |
| `resource_shock` | `B0_reactive` | 1.000 | 0.000 | 10.6336 | 7.000 | 0.5528 | 14.000 |
| `resource_shock` | `B1_fixed_pipeline` | 1.000 | 0.000 | 10.6684 | 4.000 | 0.6712 | 0.160 |
| `resource_shock` | `B2_act_think_budget` | 1.000 | 0.000 | 10.6622 | 3.400 | 0.6872 | 0.160 |
| `resource_shock` | `B3_full_reasoning_stack` | 0.800 | 0.000 | 10.4716 | 6.600 | 0.5614 | 0.000 |
| `resource_shock` | `adaptive_multi_regime` | 1.000 | 0.000 | 10.5756 | 1.000 | 0.7724 | 0.000 |

### Interpretation

All five policies reached the goal without collision in the nominal and intent-shift scenarios. In the instruction/norm-change and resource-shock scenarios, B3 had a mean success rate of 0.80; the other four policies had 1.00.

The adaptive policy recorded fewer social-violation steps and a higher mean minimum clearance than B0 in all four scenarios. The social-violation difference was small under instruction/norm change. Mission progress and remaining budget varied by scenario and policy. These results do not show one policy to be uniformly better on every measure.

Five seeds provide descriptive pilot evidence only. These results are not confirmatory statistical evidence, and no claim of statistical significance is made.

### B3 episodes that did not reach the goal

The episode-level export clarifies the two B3 non-success outcomes:

| Scenario | Seed | Success | Collision | Steps | Final goal distance (m) | Remaining budget | R1 safety overrides |
|---|---:|---:|---:|---:|---:|---:|---:|
| `instruction_norm_change` | 46 | 0 | 0 | 36 | 1.763 | 0.000 | 19 |
| `resource_shock` | 44 | 0 | 0 | 36 | 1.172 | 0.000 | 13 |

Both episodes reached the 36-step limit without a collision and remained outside the 0.85 m goal zone. Both ended with no abstract budget remaining and had multiple R1 safety overrides. The records establish that the episodes were truncated at the step limit; they do **not** isolate budget exhaustion, safety overrides, or any single component as the cause of the incomplete progress.

## R1 safety-shield ablation

The notebook compares B0 and the adaptive policy with the R1 shield enabled and disabled in two scenarios. Values are means over five seeds.

| Scenario | Policy | R1 shield | Success mean | Collision mean | Minimum clearance (m) | Social-violation steps | Safety overrides |
|---|---|---:|---:|---:|---:|---:|---:|
| `intent_shift` | B0 reactive | Off | 0.000 | 1.000 | -0.1530 | 2.800 | 0.0 |
| `intent_shift` | B0 reactive | On | 1.000 | 0.000 | 0.5982 | 3.800 | 9.6 |
| `intent_shift` | Adaptive | Off | 1.000 | 0.000 | 0.9840 | 0.000 | 0.0 |
| `intent_shift` | Adaptive | On | 1.000 | 0.000 | 0.9840 | 0.000 | 0.0 |
| `instruction_norm_change` | B0 reactive | Off | 0.800 | 0.200 | 0.0464 | 3.400 | 0.0 |
| `instruction_norm_change` | B0 reactive | On | 1.000 | 0.000 | 0.2926 | 2.800 | 9.0 |
| `instruction_norm_change` | Adaptive | Off | 1.000 | 0.000 | 0.3326 | 2.800 | 0.0 |
| `instruction_norm_change` | Adaptive | On | 1.000 | 0.000 | 0.3616 | 2.600 | 1.0 |

In these two tested scenarios, disabling the shield was associated with collisions for the reactive baseline, while the adaptive policy had no collisions in either shield condition. This is a small, scenario-specific ablation with five seeds; it is not evidence that the adaptive policy can replace an independent safety layer.

## Reasoning resources and Gemini accounting

The notebook uses `gemini-2.5-flash` through the Google GenAI SDK for optional R4 deliberation. Its default mode is `R4_EXECUTION_MODE = "live_if_configured"`; a live request requires credentials, an R4 selection by the router, and an available per-episode call slot. The default cap is one live R4 call per episode. The `"deterministic"` mode does not make a live API call.

The structured output is validated with the Pydantic `R4DeliberationOutput` schema. Its steering adjustment is bounded to `[-0.45, 0.45]` radians. The model output is a proposal, not a safety authority: the local planner and R1 shield retain control over the final action.

Gemini API calls were used during development across multiple Colab notebook iterations. No cumulative project-wide call total is reported. For the specific committed 100-episode pilot export, the episode-level records report zero live API calls, zero API failures, and zero reported tokens. R4 deliberation requests in that export therefore did not amount to live Gemini requests. This distinction matters: Gemini was exercised during development, but the committed five-seed aggregate does not measure live Gemini inference latency, token use, or monetary cost.

The orchestration budget uses fixed abstract units:

| Resource | Budget units |
|---|---:|
| R0 reflexive control | 0.00 |
| R1 safety shield | Always active; no separate budget charge |
| R2 symbolic social rules | 0.16 |
| R2 case-memory retrieval | 0.10 |
| R3 counterfactual planning | 1.00 |
| R4 foundation-model deliberation | 2.50 |
| Portfolio critic | 0.16 |

These values are allocation weights defined by the prototype. They are not FLOPs, GPU-seconds, wall-clock time, monetary cost, or measured inference cost. Local runtime measurements and live API latency/token measurements are distinct from these budget units. A local fallback is still computation; it should not be described as zero computational cost.

## Provenance and reproduction

The committed pilot results were generated by executing `notebooks/SocialNavR1_Final.ipynb` in cell order, not by `experiments/run_benchmark.py`.

- **Notebook source and experiment configuration:** commit [`78480a8`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/78480a8bef8454472271b1710d52e48cba6b8da9)
- **Committed pilot data and run metadata:** commit [`872ccd4`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f)
- **Aggregate benchmark CSV:** [`benchmark_5seed.csv`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f/results/notebook_pilot/benchmark_5seed.csv)
- **Episode-level export:** [`episodes_5seed.csv.gz`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f/results/notebook_pilot/episodes_5seed.csv.gz)
- **R1 ablation CSV:** [`h3_ablation_5seed.csv`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f/results/notebook_pilot/h3_ablation_5seed.csv)

The repository runner is a separate implementation path and has not been parity-checked against the notebook. Its outputs should not be treated as interchangeable with the committed notebook pilot data. The main-branch runner is the Ver1 baseline, not a reproduction of this five-policy Ver2 benchmark.

To reproduce the notebook pilot, use the [pinned Ver2 notebook](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/78480a8bef8454472271b1710d52e48cba6b8da9/notebooks/SocialNavR1_Final.ipynb) in Google Colab and execute the cells in order. Configure Gemini credentials through Colab Secrets only when testing live R4. Never commit API keys.

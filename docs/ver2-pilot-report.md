# Ver2 pilot experiment report

This report documents the Ver2 synthetic 2D pilot. The canonical notebook and committed pilot exports are included on `main`; the original `ver2-notebook` branch remains as the historical source snapshot. The earlier modular implementation is preserved under `ver1/`.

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

### Scenario construction and validity limits

The synthetic adapter is a controlled software testbed, but its scenarios are simpler than the research requirements:

- The robot starts at `(0, 0)`. Its default goal is `(8, 8)`; in the instruction/norm-change scenario the goal changes to `(8.5, 6.5)`. At 36 steps of 0.25 seconds, an episode lasts at most 9 simulated seconds.
- The environment contains one scripted human in nominal, intent-shift and resource-shock episodes, and two in instruction/norm-change episodes. Human paths are functions of simulation time, not of the robot's actions or position. The intent-shift path changes its scripted velocity at 2.2 seconds, but the human does not react to the robot.
- Seeds perturb the scripted scene: human position offsets use a standard deviation of 0.12 m per axis, human velocity offsets 0.04 m/s per axis, and obstacle offsets 0.08 m per axis. The adapter does not add fresh measurement noise to each observed human position or velocity. The uncertainty fields instead feed the R1 evaluator's Gaussian prediction sampling.
- At 2.0 seconds in instruction/norm change, the adapter directly updates the goal, urgency, instruction revision and restricted-zone fields in `MissionState`. Every policy, including B0, receives that updated state. The restricted zone is also treated as a collision constraint by the adapter; this scenario therefore does not isolate R4's ability to infer a hidden instruction or norm change.
- The resource-shock flag is true from the start of the episode and the initial budget is set to 14 rather than 40. There is no mid-episode budget change, increase in reasoning cost, or simulated latency shock. The adaptive router's R4-selection condition also explicitly excludes resource-shock episodes, so the adaptive policy does not select R4 at any point in this scenario.
- R4 is called synchronously inside the decision step. The notebook measures wall-clock duration around the call, but does not add that duration to simulation time or model the robot waiting/moving during inference. R4 contributes a bounded heading proposal and regime hint; this pilot does not test latency-aware physical control.

These choices make the pilot useful for checking software integration and comparing policies inside one repeatable toy environment. They do not yet test closed-loop human-robot interaction or the full scenario suite in the research reference.

### R2 learner: what the validation score means

The notebook creates 40 synthetic feature-label records by sampling each behaviour class from manually specified, class-specific uniform feature ranges. The records are grouped into 10 generated episode IDs, with four records per ID. Eight generated IDs (32 records) are used for training; two IDs (8 records) are held out for validation. The reported 1.00 validation label accuracy is computed across the eight held-out synthetic windows and their four binary behaviour labels. This split avoids placing records with the same generated episode ID on both sides, but it remains a check that the learner can separate patterns from the same hand-designed generator. It is not validation on observed human demonstrations, real trajectories, or independently labelled behaviour.

At runtime, the confidence for each available behaviour is a 50/50 blend of the learned score and a hand-coded, temporally smoothed heuristic score (`use_learned_weight=0.5`). The R2 component therefore combines a small synthetic classifier with hand-written signals; its pilot output should not be described as a validated learned estimate of human intent.

### Policies

| Policy | Description |
|---|---|
| B0 — Reactive | Fixed reactive navigation. |
| B1 — Fixed pipeline | Fixed local planning pipeline. |
| B2 — Project-defined Act/Think budget | A role-and-budget heuristic that selects among fast action, symbolic reasoning, local planning, and R4-guided planning using mission recency, human proximity, ambiguity, risk, remaining budget and the resource-shock flag. It is inspired by resource-aware orchestration, not a reproduction of RARRL. |
| B3 — Full reasoning stack | Requests the local symbolic, retrieval, planning, critic and R4 stack while budget and the per-episode call cap permit. It is budget-capped, not an always-live LLM baseline. |
| Adaptive multi-regime | Composes reasoning capabilities according to the current situation and available budget. |

**Important implementation detail:** the notebook first defines a simpler B2 branch that requests R4 for an ambiguous estimate when more than 25 budget units remain and there is no resource shock. However, the later portfolio cell replaces that `step_policy` method before the benchmark runs. The committed benchmark therefore uses the portfolio version, not the earlier branch described in the original report. In the active benchmark policy, B2 selects R4 + R3 + the critic when a mission change is recent, at least 4 budget units remain, and no resource shock is flagged. Otherwise, it selects symbolic reasoning + R3 + the critic when a human is nearby, the estimate is ambiguous, or base risk exceeds the configured threshold (with at least 1 budget unit); symbolic reasoning alone when a human is nearby and at least 0.15 units remain; or the fast action/conservation path. This is a project-defined role-and-budget comparator, not a faithful RARRL implementation. In the exported aggregate table, B2 and B1 have identical reported means in the nominal and intent-shift scenarios.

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

In these two tested scenarios, disabling the shield was associated with collisions for the reactive baseline. For the adaptive policy, success remained 1.000 and collision mean remained 0.000 with the shield both off and on. Its mean override count was 0.0 in intent shift and 0.0 with the shield off / 1.0 with it on in instruction/norm change. Thus, the shield rarely intervened for the adaptive policy in this ablation, and the on/off comparison did not expose a difference in its success or collision outcomes. It is inaccurate to say the adaptive shield never activated, but the evidence that the adaptive policy depended on the shield is weak. This is a two-scenario, five-seed ablation, not evidence that the adaptive policy can replace an independent safety layer.

## Reasoning resources and Gemini use

The notebook uses `gemini-2.5-flash` through the Google GenAI SDK for R4 deliberation. Its default mode is `R4_EXECUTION_MODE = "live_if_configured"`; a live request requires credentials, an R4 selection by the router, and an available per-episode call slot. The default cap is one live R4 call per episode. The `"deterministic"` mode does not make a live API call.

The structured output is validated with the Pydantic `R4DeliberationOutput` schema. Its steering adjustment is bounded to `[-0.45, 0.45]` radians. The model output is a proposal, not a safety authority: the local planner and R1 shield retain control over the final action.

A separate earlier executed notebook, `SocialNavR1.ipynb`, used Gemini 2.5 Flash through the Google Gen AI SDK. Its saved runtime metadata reports `api_key_present=True` and `genai_status=ready`. The pre-benchmark R4 probe returned `api_used=True`, `status=ok_live_json`, `hint=R3`, 264 reported tokens and 754.5 ms. In the earlier four-policy, five-seed main benchmark (80 episodes), the saved aggregate output records **185 API request attempts, 36 successful structured responses and 9,176 reported tokens**. The executed source notebook and its saved outputs are preserved at [`notebooks/archive/SocialNavR1_live_gemini_exploratory.ipynb`](../notebooks/archive/SocialNavR1_live_gemini_exploratory.ipynb); per-scenario counters are preserved in [`benchmark_api_usage_5seed.csv`](../results/live_gemini_exploratory/benchmark_api_usage_5seed.csv), with the distinction documented in [the earlier live-Gemini experiment record](live-gemini-development-test.md).

These are real Gemini interactions from an earlier implementation and experiment, not counters from the canonical five-policy benchmark in this report. The earlier notebook's separate 40-episode R1 ablation does not preserve R4 counters, so 185 / 36 / 9,176 is not a project-wide cumulative total. The 264-token probe is also separate from, and not included in, the 80-episode benchmark totals.



The notebook's call wrapper records wall-clock duration around R4 invocations and API attempts where available. That duration is not fed back into the environment's fixed 0.25-second simulation clock, and the robot is not simulated as waiting or taking a safe action during inference. Consequently, the pilot does not establish how live inference delays would affect the robot's movement or safety during execution, nor does it provide a controlled comparison of navigation outcomes under matched live-inference latency and cost conditions.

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

## Hypothesis-level status and additional audit limits

- **H1 — Adaptation: preliminary signal only.** The adaptive policy improves selected simulated social-clearance proxies relative to B0 in the reported table, but success is at ceiling in most conditions, human paths do not react to the robot, and the instruction change is directly exposed to every policy. Mission-goal-distance reduction is reported, but time-to-goal and recovery time after a disruption are not. The present pilot does not provide a strong test of adaptation to interactive human behavior or establish an overall mission-performance improvement.
- **H2 — Resource trade-off: partial experimental evidence; hypothesis not established.** An earlier four-policy exploratory benchmark used live Gemini and recorded 185 API attempts, 36 successful structured responses and 9,176 reported tokens. The earlier run therefore provides real measurements of selective live-R4 use, reported token consumption and task runtime. However, it did not include the genuinely always-deliberative live-R4 baseline specified by H2 under matched inference conditions. The canonical five-policy export documented here is fallback-only; B3 is budget- and call-capped. Neither experiment establishes the effect of live inference delay on navigation safety. The resource-shock scenario only lowers the initial abstract budget; it does not introduce a mid-episode cost or latency shock. Pre-defined acceptable success and safety bounds for a resource-performance comparison are also absent.
- **H3 — Safety layer: partial, narrow evidence.** The ablation is limited to two scenarios and five seeds. It shows a marked shield-on/off difference for B0, but the adaptive policy had no collision or success difference between shield settings and only rare overrides. This does not establish the shield's effect across the scenario suite or prove a general safety guarantee.
- **Decision-trace audit:** `trace_consistent` checks whether the commanded speed exceeds the configured limit when the shield is enabled and whether an override is logged when the shield is disabled. It does not re-evaluate the recorded orchestration predicates against the state, replay the selected policy, or establish that the rationale faithfully explains the action. Treat the traces as diagnostic logs, not a validated causal audit.
- **Statistical scope:** five seeds are descriptive. The committed aggregate report gives means, not confidence intervals; it is insufficient for confirmatory statistical claims.
- **External validation:** no external social-navigation simulator is implemented or evaluated in this pilot.

## Provenance and reproduction

The committed pilot results were generated by executing `notebooks/SocialNavR1_Final.ipynb` in cell order, not by `experiments/run_benchmark.py`.

- **Notebook source and experiment configuration:** commit [`78480a8`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/78480a8bef8454472271b1710d52e48cba6b8da9)
- **Committed pilot data and run metadata:** commit [`872ccd4`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f)
- **Aggregate benchmark CSV:** [`benchmark_5seed.csv`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f/results/notebook_pilot/benchmark_5seed.csv)
- **Episode-level export:** [`episodes_5seed.csv`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/main/results/notebook_pilot/episodes_5seed.csv)
- **R1 ablation CSV:** [`h3_ablation_5seed.csv`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f/results/notebook_pilot/h3_ablation_5seed.csv)

The legacy modular runner is preserved under `ver1/` and is a separate implementation path; it has not been parity-checked against the notebook. Its outputs should not be treated as interchangeable with the committed notebook pilot data, and it does not reproduce this five-policy Ver2 benchmark.

To reproduce the notebook pilot, use the [pinned Ver2 notebook](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/78480a8bef8454472271b1710d52e48cba6b8da9/notebooks/SocialNavR1_Final.ipynb) in Google Colab and execute the cells in order. Configure Gemini credentials through Colab Secrets when testing live R4. Never commit API keys.

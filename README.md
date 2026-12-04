# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

This project explores how a mobile robot can allocate different reasoning and control capabilities as human behaviour, social context, mission requirements, and available resources change.

> **Umbrella research question:** Under changing human behavior and mission demands, how does allocating reasoning effort affect safety, social compliance, mission progress, and inference cost in mobile-robot navigation?

The umbrella question describes the broader research direction. The current Ver2 implementation tests only a limited part of that question in a seeded synthetic 2D environment.

> **Ver2 evaluation question:** In this synthetic 2D testbed, how does adaptive multi-regime orchestration compare with the implemented baselines on task performance, simulated safety/social proxies, and abstract reasoning-budget use?

This narrower question defines what the current pilot can address. Ver2 does not establish real-world navigation safety, human-judged social appropriateness, or actual foundation-model inference cost.

## Version control

Versions are maintained as Git branches rather than duplicated version folders:

- `ver1`: original modular implementation.
- `ver2-notebook`: notebook-led Ver2 prototype, extracted repository implementation, and pilot artifacts.
- `main`: integration/default branch.

**Result-producing code snapshot:** commit [`78480a8bef8454472271b1710d52e48cba6b8da9`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/78480a8bef8454472271b1710d52e48cba6b8da9) contains the notebook source and experiment configuration used for the pilot. **Committed results snapshot:** commit [`872ccd4e5665d4b1cd8fb16953a608d93a1bd81f`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f) contains the exported result files and run metadata. These hashes pin both the code and the data; they do not depend on a branch name.

## Conceptual framework

The broader proposal is a resource-aware neuro-symbolic multi-regime architecture. R0–R4 are capabilities that can be composed at different rates and with different decision authority; they are not mutually exclusive sequential states.

| Capability | Intended role |
|---|---|
| R0 | Fast reflexive navigation and control |
| R1 | Explicit symbolic safety and social constraints |
| R2 | Social-context and human-intent estimation |
| R3 | Local multi-waypoint planning and counterfactual evaluation |
| R4 | Higher-level deliberation for semantic ambiguity and complex interaction |

The intended orchestrator considers mission urgency, social context, uncertainty, and resource availability while retaining explicit safety constraints. Learning from demonstrations and observed behaviour remains part of the broader research direction.

## Ver2 implementation

The canonical empirical record is [`notebooks/SocialNavR1_Final.ipynb`](notebooks/SocialNavR1_Final.ipynb). It uses an included synthetic social-navigation adapter and contains the benchmark, trace logging, and evaluation code. The environment is a seeded 2D testbed; it is not an external social-navigation simulator.

The prototype includes reflexive R0 control, an R1 predictive constraint shield, R2 social-context estimation, symbolic social reasoning, within-episode case retrieval, R3 multi-waypoint candidate planning, a proposal critic, an adaptive reasoning portfolio, and optional Gemini-backed R4 deliberation. The notebook includes software contract checks for selected components. These checks do not establish real-world performance or safety.

### R4 inference and resource accounting

R4 uses `gemini-2.5-flash` through the Google GenAI SDK when `R4_EXECUTION_MODE = "live_if_configured"`, the router selects R4, a key is available, and the per-episode call cap permits a request. The default cap in the benchmark is one live call per episode. Set the mode to `"deterministic"` for an API-free run.

The structured response is validated with the Pydantic `R4DeliberationOutput` schema. Its steering adjustment is bounded to `[-0.45, 0.45]` radians. API attempts, successful responses, failures, reported tokens, and available latency measurements are tracked separately. A failed or capped request uses the local rule-based fallback; fallback is local computation, not a claim of zero computational cost.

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

These units are design choices for comparing allocation policies. They are not FLOPs, GPU-seconds, wall-clock time, monetary cost, or measured model-inference cost. The code also records local step and episode timings; these timings do not represent Gemini inference latency when no live call is made.

## Pilot benchmark

The committed pilot outputs were generated by executing the notebook in cell order. The aggregate table below is taken from [`benchmark_5seed.csv`](results/notebook_pilot/benchmark_5seed.csv); the episode-level records are in [`episodes_5seed.csv.gz`](results/notebook_pilot/episodes_5seed.csv.gz). The repository also includes the [reasoning-resource counts](results/notebook_pilot/reasoning_resource_usage_5seed.csv), [paired adaptive-versus-reactive results](results/notebook_pilot/paired_adaptive_vs_reactive_5seed.csv), and [R1 shield ablation](results/notebook_pilot/h3_ablation_5seed.csv).

- **Environment:** `synthetic_social_2d_v2`
- **Scenarios:** 4 — nominal, intent shift, instruction/norm change, and resource shock
- **Policies:** 5 — B0 reactive, B1 fixed pipeline, B2 act-think-budget, B3 full reasoning stack, and adaptive multi-regime
- **Seeds:** 5 paired seeds — 42–46
- **Main benchmark:** 100 episodes (4 scenarios × 5 policies × 5 seeds)
- **R1 shield ablation:** 40 episodes (2 scenarios × 2 policies × 2 shield settings × 5 seeds)

The table reports the aggregate fields exported by the notebook for each scenario-policy pair. `success_mean` and `collision_mean` are episode fractions; `progress_m_mean` is mean mission-goal-distance reduction in metres; `soc_viol_mean` is the mean count of social-violation steps per episode; `min_clr_mean` is mean per-episode minimum clearance in metres; and `budget_left_mean` is mean remaining abstract reasoning-budget units. A social-violation step is recorded when human clearance falls below 0.75 m; swept-segment checks are included. These are simulated measures, not human evaluations.

| Scenario | Policy | `success_mean` | `collision_mean` | `progress_m_mean` (m) | `soc_viol_mean` (steps/episode) | `min_clr_mean` (m) | `budget_left_mean` (abstract units) |
|---|---|---:|---:|---:|---:|---:|---:|
| `nominal` | `B0_reactive` | 1.000 | 0.000 | 10.597 | 6.400 | 0.586 | 40.000 |
| `nominal` | `B1_fixed_pipeline` | 1.000 | 0.000 | 10.641 | 0.600 | 0.845 | 0.080 |
| `nominal` | `B2_act_think_budget` | 1.000 | 0.000 | 10.641 | 0.600 | 0.845 | 0.080 |
| `nominal` | `B3_full_reasoning_stack` | 1.000 | 0.000 | 10.600 | 2.600 | 0.716 | 0.000 |
| `nominal` | `adaptive_multi_regime` | 1.000 | 0.000 | 10.565 | 1.400 | 0.825 | 0.000 |
| `intent_shift` | `B0_reactive` | 1.000 | 0.000 | 10.653 | 3.800 | 0.598 | 40.000 |
| `intent_shift` | `B1_fixed_pipeline` | 1.000 | 0.000 | 10.613 | 0.000 | 0.862 | 0.080 |
| `intent_shift` | `B2_act_think_budget` | 1.000 | 0.000 | 10.613 | 0.000 | 0.862 | 7.264 |
| `intent_shift` | `B3_full_reasoning_stack` | 1.000 | 0.000 | 10.619 | 2.600 | 0.671 | 0.000 |
| `intent_shift` | `adaptive_multi_regime` | 1.000 | 0.000 | 10.670 | 0.000 | 0.984 | 0.008 |
| `instruction_norm_change` | `B0_reactive` | 1.000 | 0.000 | 9.855 | 2.800 | 0.293 | 40.000 |
| `instruction_norm_change` | `B1_fixed_pipeline` | 1.000 | 0.000 | 9.803 | 3.400 | 0.363 | 0.864 |
| `instruction_norm_change` | `B2_act_think_budget` | 1.000 | 0.000 | 9.940 | 2.600 | 0.426 | 0.096 |
| `instruction_norm_change` | `B3_full_reasoning_stack` | 0.800 | 0.000 | 9.986 | 4.800 | 0.289 | 0.000 |
| `instruction_norm_change` | `adaptive_multi_regime` | 1.000 | 0.000 | 9.847 | 2.600 | 0.362 | 0.000 |
| `resource_shock` | `B0_reactive` | 1.000 | 0.000 | 10.634 | 7.000 | 0.553 | 14.000 |
| `resource_shock` | `B1_fixed_pipeline` | 1.000 | 0.000 | 10.668 | 4.000 | 0.671 | 0.160 |
| `resource_shock` | `B2_act_think_budget` | 1.000 | 0.000 | 10.662 | 3.400 | 0.687 | 0.160 |
| `resource_shock` | `B3_full_reasoning_stack` | 0.800 | 0.000 | 10.472 | 6.600 | 0.561 | 0.000 |
| `resource_shock` | `adaptive_multi_regime` | 1.000 | 0.000 | 10.576 | 1.000 | 0.772 | 0.000 |

### Reading the pilot results

All five policies completed the goal without collision in the five-seed pilot for the nominal and intent-shift scenarios. Under instruction/norm change and resource shock, `B3_full_reasoning_stack` had a mean success rate of 0.80; the other four policies had 1.00. The adaptive policy recorded fewer social-violation steps than B0 in the nominal, intent-shift, and resource-shock scenarios, while the difference was small under instruction/norm change. Minimum clearance and budget use vary by scenario and policy; the table should be read as a descriptive comparison, not as evidence that one policy is uniformly better.

Five seeds provide descriptive pilot evidence only. The results are not confirmatory statistical evidence, and no claim of statistical significance is made. The social-clearance measure is a simulated proxy, not a human assessment of social appropriateness. The risk estimate depends on the prototype's motion and uncertainty assumptions and is not a calibrated collision probability or formal safety guarantee.

### Which code produced these results?

The committed pilot CSVs in `results/notebook_pilot/` were exported by executing the notebook cells in order from the code snapshot pinned at [`78480a8bef8454472271b1710d52e48cba6b8da9`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/78480a8bef8454472271b1710d52e48cba6b8da9). The exported data and run metadata are pinned at [`872ccd4e5665d4b1cd8fb16953a608d93a1bd81f`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f). They were **not** generated by `experiments/run_benchmark.py`. The repository runner is a separate implementation path that writes to `results/metrics/`; notebook/runner parity has not been established, so those output sets should not be treated as interchangeable.

The recorded notebook run had no API key available and made no live Gemini API calls. R4 requests therefore used the local fallback path; the pilot table does not measure actual Gemini inference latency, token use, or cost. A separate Colab run, not included in the committed pilot results, encountered a Gemini `ClientError` and then used the local fallback.

## Evaluation measures

The notebook records the following measures:

- **Task performance:** success means reaching the goal within 0.85 m without collision. The benchmark also records mission-goal-distance reduction, path efficiency, and episode length.
- **Simulated safety/social proxies:** collision status, minimum clearance, social-violation steps when human clearance is below 0.75 m, swept-segment collision/social checks, R1 safety overrides, and the implemented trace-consistency checks. These are testbed measures, not real-world safety guarantees or human judgments.
- **Reasoning resources:** abstract budget spent/remaining and activation counts for optional reasoning components. Budget units are allocation weights; they are not measured compute or inference cost.
- **Runtime and inference diagnostics:** local step p50/p95 and episode runtime are recorded separately from R4 API-attempt latency, successful-call latency, request/failure counts, and reported tokens. The committed pilot had no API key and made no live Gemini calls, so it provides no live model-inference latency or token measurements.

## Reproduce

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the repository implementation:

```bash
python experiments/run_benchmark.py
python experiments/plot_results.py
```

This runs the extracted repository implementation and writes its outputs under `results/metrics/`, `results/ablations/`, `results/traces/`, and `results/trajectories/`. It does not recreate the notebook pilot files under `results/notebook_pilot/` by definition; use the notebook to rerun that benchmark source. Configure Gemini credentials through an environment variable or Colab Secret when testing live R4. Never commit API keys.

## Future work

1. **Test in an established social-navigation benchmark.** First check whether the simulator supports the scenarios and interfaces needed for this project, then evaluate the system in that environment.
2. **Test in situations the system has not seen before.** Study how it performs in new layouts, with different human behaviours, and when mission instructions change.
3. **Measure the actual cost of reasoning.** Compare the costs estimated by the system with the time and token usage of real reasoning calls.
4. **Test when reasoning is delayed or unavailable.** Check how the system responds when a reasoning module is slow or cannot be reached, and whether its safety checks continue to work as expected.
5. **Evaluate with people and, later, a physical robot.** Study whether people consider the robot's navigation socially appropriate before moving towards real-world testing.

## Repository structure

```text
configs/default_experiment.yaml
experiments/run_benchmark.py
experiments/plot_results.py
notebooks/SocialNavR1_Final.ipynb
results/notebook_pilot/       # committed notebook-generated pilot data
results/metrics/              # output location for the repository runner
results/ablations/
results/traces/
results/trajectories/
results/plots/
src/{state,environment,regimes,arbiter,baselines,socialnav_v2}.py
README.md
requirements.txt
```
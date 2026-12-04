# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

This project explores how a socially aware robot should decide **how much reasoning to use, which capabilities to involve, and when to involve them** while navigating around people.

The work began as a conceptual framework: a way to think about the relationship between social navigation, reasoning, control, and limited computational resources. A small simulation study was then developed to examine some of the framework's ideas empirically.

## 1. The problem

Human behaviour, social context, and mission requirements can change while a robot is navigating. More reasoning may improve a decision, but it also has latency and resource costs.

A robot therefore needs to do more than choose between moving reactively and calling a large reasoning model. It needs to decide how control and reasoning capabilities should be allocated as the situation changes, while respecting safety constraints and the mission.

**Research question**

> Under changing human behavior and mission demands, how does allocating reasoning effort affect safety, social compliance, mission progress, and inference cost in mobile-robot navigation?

The umbrella question describes the broader research direction. Ver2 evaluates a narrower part of it:

> **Ver2 evaluation question:** In this synthetic 2D testbed, how does adaptive multi-regime orchestration compare with the implemented baselines on task performance, simulated safety/social proxies, and abstract reasoning-budget use?

**Project versions:** `main` preserves the original modular implementation as the Ver1 baseline. The `ver1` branch preserves that baseline as a named version. The `ver2-notebook` branch contains the notebook-led Ver2 prototype, its repository implementation, and the committed pilot artifacts. The detailed Ver2 README is [here](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/ver2-notebook/README.md). The Ver2 question is deliberately narrower: its budget measure is abstract and does not establish actual foundation-model inference cost.


## 2. How the research idea developed

The framework grew from reading work across resource-aware reasoning, socially aware navigation, and embodied spatial reasoning. The aim was to understand what each line of work contributes, where their assumptions differ, and what becomes important when they are considered together.

- **Resource-aware reasoning and orchestration (RARRL):** This work makes reasoning roles and computational budgets part of an embodied agent's decision process. It motivated the question of how reasoning effort should be allocated. The project investigates this question in social navigation, where the robot must also account for human behaviour, social context, and safety.
- **Socially aware navigation and interaction (PAD):** This work connects perception, social awareness, mission objectives, safety, and interaction. It helped establish that navigation around people is not simply geometric obstacle avoidance: the robot's response depends on social signals and the situation.
- **SocialNav (CVPR 2026):** This work brings high-level social-norm reasoning together with low-level trajectory generation. It is an important related approach when considering how social reasoning and physical navigation can be coordinated.
- **Embodied-R1:** This work explores spatial reasoning and grounding for embodied tasks, particularly robotic manipulation. It informed the broader interest in embodied reasoning, while remaining distinct from the social-navigation problem studied here.

Reading these works together led to the central design question: **how should a robot allocate reasoning and control capabilities when social situations, human behaviour, mission demands, and available resources change?**

The project does not claim that social navigation, multi-module architectures, or resource-aware reasoning are individually new. Its intended contribution is to formulate and investigate their combination as a resource-aware, safety-constrained, multi-regime reasoning and control framework for social navigation. The scope and novelty of that combination require continued comparison with related work.

## 3. Proposed framework

The proposed approach is a **hybrid neuro-symbolic, multi-regime architecture** that coordinates control, social-context estimation, planning, and deliberation. It is intended to learn from demonstrations and observed behaviour, while symbolic constraints govern safety and resource limits.

The regimes below describe different capabilities. They are not mutually exclusive states in a rigid sequence. Low-level control and safety monitoring can remain active while other capabilities are invoked when needed.

| Capability | Role in the proposed framework |
|---|---|
| **R0 — Reflexive navigation and control** | Maintains goal-directed movement through a fast navigation controller. |
| **R1 — Symbolic safety and social constraints** | Checks candidate actions against explicit physical-safety and social constraints. It remains an always-on safety layer rather than an optional reasoning mode. |
| **R2 — Social-context and intent estimation** | Uses observed trajectories and social cues to estimate human behaviour and context under uncertainty. These estimates are evidence, not certainty about a person's intentions. |
| **R3 — Local planning and counterfactual evaluation** | Evaluates candidate trajectories, detours, or subgoals when reactive control is insufficient. |
| **R4 — Deliberative reasoning** | Handles situations that call for higher-level reasoning, such as semantic ambiguity, complex instruction changes, or multi-party interaction. |

### The multi-regime orchestrator

The orchestrator is the coordinating part of the framework. It uses information such as mission state, human behaviour and social context, safety conditions, uncertainty, history, and remaining reasoning resources to decide which capabilities should contribute to the current decision.

This is not simply an `ACT` versus `THINK` switch, nor does it require selecting exactly one regime at every timestep. The design allows capabilities to be combined, invoked at different rates, and given different levels of decision authority. The intention is to use the reasoning effort warranted by the situation without allowing mission urgency or computational pressure to bypass the safety constraints.

A decision trace records the conditions considered, the capabilities selected, the reasons for escalation or fallback, and any safety intervention. Explanations should be grounded in the actual decision predicates and actions; a generated explanation alone is not evidence that it faithfully describes the decision process.

## 4. Ver2 implementation and evaluation scope

The broader framework above remains the research direction. Ver2 is a limited empirical prototype that tests selected parts of that idea in a seeded synthetic 2D environment. It is not an external social-navigation benchmark and does not implement or validate every part of the proposed framework.

> **Ver2 evaluation question:** In this synthetic 2D testbed, how does adaptive multi-regime orchestration compare with the implemented baselines on task performance, simulated safety/social proxies, and abstract reasoning-budget use?

This question is narrower than the umbrella research question. In particular, Ver2 measures abstract reasoning-budget use; it does not establish actual foundation-model inference cost, real-world navigation safety, or human-judged social appropriateness.

### Policies and scenarios

Five policies are compared:

- **B0 — Reactive:** fixed reactive navigation.
- **B1 — Fixed pipeline:** a fixed reasoning pipeline.
- **B2 — Act/Think budget:** a baseline that allocates between acting and deeper reasoning under a budget.
- **B3 — Full reasoning stack:** a policy that invokes the broader local reasoning stack.
- **Adaptive multi-regime:** the policy that allocates reasoning capabilities based on the current situation and available budget.

They are evaluated in four scenarios: nominal conditions, a human intent shift, an instruction or social-norm change, and a resource shock.

### Pilot benchmark results

The committed pilot was generated by executing the notebook in cell order.

- **Environment:** `synthetic_social_2d_v2`
- **Scenarios:** 4
- **Policies:** 5
- **Seeds:** 5 paired seeds (42–46)
- **Main benchmark:** 100 episodes (4 scenarios × 5 policies × 5 seeds)
- **R1 shield ablation:** 40 episodes (2 scenarios × 2 policies × 2 shield settings × 5 seeds)

The table reports the aggregate fields exported by the notebook for each scenario-policy pair. Each row is averaged over five seeds.

| Scenario | Policy | `success_mean` | `collision_mean` | `progress_m_mean` (m) | `soc_viol_mean` (steps/episode) | `min_clr_mean` (m) | `budget_left_mean` (abstract units) |
|---|---|---:|---:|---:|---:|---:|---:|
| `nominal` | `B0_reactive` | 1.0000 | 0.0000 | 10.5966 | 6.4000 | 0.5856 | 40.000 |
| `nominal` | `B1_fixed_pipeline` | 1.0000 | 0.0000 | 10.6414 | 0.6000 | 0.8448 | 0.080 |
| `nominal` | `B2_act_think_budget` | 1.0000 | 0.0000 | 10.6414 | 0.6000 | 0.8448 | 0.080 |
| `nominal` | `B3_full_reasoning_stack` | 1.0000 | 0.0000 | 10.6004 | 2.6000 | 0.7164 | 0.000 |
| `nominal` | `adaptive_multi_regime` | 1.0000 | 0.0000 | 10.5646 | 1.4000 | 0.8248 | 0.000 |
| `intent_shift` | `B0_reactive` | 1.0000 | 0.0000 | 10.6530 | 3.8000 | 0.5982 | 40.000 |
| `intent_shift` | `B1_fixed_pipeline` | 1.0000 | 0.0000 | 10.6128 | 0.0000 | 0.8616 | 0.080 |
| `intent_shift` | `B2_act_think_budget` | 1.0000 | 0.0000 | 10.6128 | 0.0000 | 0.8616 | 7.264 |
| `intent_shift` | `B3_full_reasoning_stack` | 1.0000 | 0.0000 | 10.6190 | 2.6000 | 0.6714 | 0.000 |
| `intent_shift` | `adaptive_multi_regime` | 1.0000 | 0.0000 | 10.6698 | 0.0000 | 0.9840 | 0.008 |
| `instruction_norm_change` | `B0_reactive` | 1.0000 | 0.0000 | 9.8552 | 2.8000 | 0.2926 | 40.000 |
| `instruction_norm_change` | `B1_fixed_pipeline` | 1.0000 | 0.0000 | 9.8034 | 3.4000 | 0.3630 | 0.864 |
| `instruction_norm_change` | `B2_act_think_budget` | 1.0000 | 0.0000 | 9.9398 | 2.6000 | 0.4258 | 0.096 |
| `instruction_norm_change` | `B3_full_reasoning_stack` | 0.8000 | 0.0000 | 9.9856 | 4.8000 | 0.2892 | 0.000 |
| `instruction_norm_change` | `adaptive_multi_regime` | 1.0000 | 0.0000 | 9.8466 | 2.6000 | 0.3616 | 0.000 |
| `resource_shock` | `B0_reactive` | 1.0000 | 0.0000 | 10.6336 | 7.0000 | 0.5528 | 14.000 |
| `resource_shock` | `B1_fixed_pipeline` | 1.0000 | 0.0000 | 10.6684 | 4.0000 | 0.6712 | 0.160 |
| `resource_shock` | `B2_act_think_budget` | 1.0000 | 0.0000 | 10.6622 | 3.4000 | 0.6872 | 0.160 |
| `resource_shock` | `B3_full_reasoning_stack` | 0.8000 | 0.0000 | 10.4716 | 6.6000 | 0.5614 | 0.000 |
| `resource_shock` | `adaptive_multi_regime` | 1.0000 | 0.0000 | 10.5756 | 1.0000 | 0.7724 | 0.000 |

`success_mean` and `collision_mean` are episode fractions. `progress_m_mean` is mean mission-goal-distance reduction in metres. `soc_viol_mean` is the mean number of steps per episode in which human clearance is below 0.75 m; the notebook includes swept-segment checks. `min_clr_mean` is mean per-episode minimum clearance in metres. `budget_left_mean` is mean remaining abstract reasoning-budget units.

### What the pilot shows

All five policies reached the goal without collision in the nominal and intent-shift scenarios. In the instruction/norm-change and resource-shock scenarios, B3 had a mean success rate of 0.80; the other four policies had 1.00. The adaptive policy recorded fewer social-violation steps than the reactive baseline in all four scenarios, although the difference was small under instruction/norm change. Clearance and remaining budget varied by scenario and policy; the results do not show one policy to be uniformly better on every measure.

Five seeds provide descriptive pilot evidence only. These results are not confirmatory statistical evidence, and no claim of statistical significance is made. Social-clearance measures are simulated proxies, not human evaluations of social appropriateness. The testbed and its risk estimates do not establish real-world safety or calibrated collision probabilities.

### Reasoning and inference accounting

Ver2 uses `gemini-2.5-flash` through the Google GenAI SDK for optional R4 deliberation when `R4_EXECUTION_MODE = "live_if_configured"`, a key is available, the router selects R4, and the per-episode cap permits a request. The default cap is one live call per episode. The structured response is validated with the Pydantic `R4DeliberationOutput` schema, with steering adjustment bounded to `[-0.45, 0.45]` radians. The `"deterministic"` mode runs without a live API call.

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

These values are allocation weights defined by the prototype. They are not FLOPs, GPU-seconds, wall-clock time, monetary cost, or measured model-inference cost. Local runtime measurements and live API latency/token measurements are tracked separately.

### Result provenance and reproducibility

The committed pilot outputs were generated by executing `notebooks/SocialNavR1_Final.ipynb` in cell order, **not** by `experiments/run_benchmark.py`. The source notebook and experiment configuration are pinned at commit [`78480a8`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/78480a8bef8454472271b1710d52e48cba6b8da9). The exported results and run metadata are pinned at commit [`872ccd4`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f). This identifies both the code snapshot and the data snapshot independently of branch movement.

The repository runner is a separate implementation path that writes to `results/metrics/`. Notebook/runner parity has not been established, so the outputs should not be treated as interchangeable. The committed notebook run had no API key available and made no live Gemini calls; it therefore does not report live Gemini latency, token consumption, or inference cost. A separate Colab run, not included in the committed pilot results, encountered a Gemini `ClientError` and then used the local fallback.

The full notebook, exported CSVs, and detailed run notes are available on the [`ver2-notebook` branch](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/ver2-notebook). Its [README](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/ver2-notebook/README.md) documents the implementation and pilot outputs.

## 5. Future work

1. **Test in an established social-navigation benchmark.** First check whether the simulator supports the scenarios and interfaces needed for this project, then evaluate the system in that environment.
2. **Test in situations the system has not seen before.** Study how it performs in new layouts, with different human behaviours, and when mission instructions change.
3. **Measure the actual cost of reasoning.** Compare the costs estimated by the system with the time and token usage of real reasoning calls.
4. **Test when reasoning is delayed or unavailable.** Check how the system responds when a reasoning module is slow or cannot be reached, and whether its safety checks continue to work as expected.
5. **Evaluate with people and, later, a physical robot.** Study whether people consider the robot's navigation socially appropriate before moving towards real-world testing.

## 6. Repository structure

```text
.
├── configs/
│   └── default_experiment.yaml
├── experiments/
│   ├── plot_results.py
│   └── run_benchmark.py
├── results/
│   └── metrics/
├── src/
│   ├── __init__.py
│   ├── arbiter.py
│   ├── baselines.py
│   ├── environment.py
│   ├── regimes.py
│   └── state.py
├── README.md
└── requirements.txt
```

- `configs/default_experiment.yaml` contains the experiment configuration.
- `src/state.py` defines the state representations shared by the system.
- `src/environment.py` contains the simulation environment and scenario dynamics.
- `src/regimes.py` contains the navigation and reasoning capabilities.
- `src/arbiter.py` coordinates capability selection and decision-making.
- `src/baselines.py` contains the comparison policies.
- `experiments/run_benchmark.py` runs the experiments.
- `experiments/plot_results.py` generates result visualisations.
- `results/metrics/` stores experiment metrics.

## 7. References

The related-work discussion is informed by the following papers and research directions. They are starting points for the comparison, not evidence that the proposed combination is novel by itself.

- **RARRL:** [arXiv paper](https://arxiv.org/html/2603.16673v5)
- **PAD — Perception–Awareness–Decision: Socially-Aware Robot Navigation and Interaction:** [paper](http://www.iri.upc.edu/files/scidoc/3125-Perception%E2%80%93Awareness%E2%80%93Decision:-Socially-Aware-Robot-Navigation-and-Interaction.pdf)
- **SocialNav (CVPR 2026):** [CVF paper](https://openaccess.thecvf.com/content/CVPR2026/papers/Chen_SocialNav_Training_Human-Inspired_Foundation_Model_for_Socially-Aware_Embodied_Navigation_CVPR_2026_paper.pdf)
- **Embodied-R1:** [ICLR paper](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0f7ad318868d228b980b13cf827e85f4-Abstract-Conference.html)
- **SocialGym 2.0:** [AAAI paper](https://dl.acm.org/doi/10.1609/aaai.v38i21.30562)
- **SocNavBench:** [paper](https://dl.acm.org/doi/10.1145/3476413)

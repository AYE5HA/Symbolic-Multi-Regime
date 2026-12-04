# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

This project explores how a socially aware robot should decide **how much reasoning to use, which capabilities to involve, and when to involve them** while navigating around people.

The work began as a conceptual framework: a way to think about the relationship between social navigation, reasoning, control, and limited computational resources. A small simulation study was then developed to examine some of the framework's ideas empirically.

## 1. The problem

Human behaviour, social context, and mission requirements can change while a robot is navigating. More reasoning may improve a decision, but it also has latency and resource costs.

A robot therefore needs to do more than choose between moving reactively and calling a large reasoning model. It needs to decide how control and reasoning capabilities should be allocated as the situation changes, while respecting safety constraints and the mission.

**Research question**

> Under changing human behavior and mission demands, how does allocating reasoning effort affect safety, social compliance, mission progress, and inference cost in mobile-robot navigation?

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

## 4. Initial empirical study

A lightweight synthetic social-navigation environment was used to examine the behaviour of several navigation and reasoning policies under changing conditions. This is a small empirical investigation of selected framework ideas, not a complete implementation or evaluation of every part of the proposed framework.

### Policies compared

- **B0 — Reactive:** fixed reactive navigation.
- **B1 — Fixed pipeline:** a fixed reasoning pipeline.
- **B2 — Act/Think budget baseline:** a resource-aware baseline that allocates between acting and deeper reasoning under a budget.
- **B3 — Full reasoning stack:** a policy that invokes the broader local reasoning stack.
- **Adaptive multi-regime:** the adaptive policy that composes reasoning capabilities based on the current situation and available budget.

### Scenarios

1. **Nominal:** cooperative or ordinary navigation conditions.
2. **Intent shift:** human behaviour changes during an episode.
3. **Instruction/norm change:** mission instructions or social requirements change mid-task.
4. **Resource shock:** the available reasoning budget or resource conditions change.

### Metrics

The experiments record task success, collisions, social-constraint violations, mission progress, minimum clearance, episode runtime, reasoning-resource use, and decision traces. Social-constraint violations are simulation measures; they should not be treated as a substitute for human evaluation of social appropriateness.

## 5. Preliminary results

The current comparison contains **five paired seeds per scenario**. The table reports the mean difference between the adaptive multi-regime policy and the reactive baseline (`adaptive − reactive`).

| Scenario | Social violations (mean difference) | Minimum clearance (mean difference) | Episode runtime (mean difference) |
|---|---:|---:|---:|
| Nominal | −5.0 | +0.239 m | +572 ms |
| Intent shift | −3.8 | +0.386 m | +317 ms |
| Instruction/norm change | −0.2 | +0.069 m | +342 ms |
| Resource shock | −6.0 | +0.220 m | −44 ms |

Across these five-seed comparisons, the adaptive policy had fewer social violations and greater minimum clearance on average in all four scenarios. The size of the difference varied substantially: the reduction in social violations was especially visible in the nominal and resource-shock scenarios, while the difference was small under instruction/norm change.

The runtime results show a trade-off. The adaptive policy took longer on average in three scenarios and was slightly faster in the resource-shock scenario. The current table also shows no paired mean difference in success or collision outcomes between the adaptive and reactive policies. This does **not** establish that either policy has a high absolute success rate or a low absolute collision rate; those raw rates must be reported alongside the differences.

The intent-shift trajectory example provides a visual illustration of the clearance difference for one seed. It is an example, not a substitute for the multi-seed aggregate results.

These findings are preliminary. Five seeds are not enough to establish robust performance or statistical significance, and the synthetic environment does not establish performance in a physical robot or a standard external social-navigation benchmark. The results are useful as an initial check of the design and as a guide to what should be tested next.

## 6. Current research questions and next steps

The empirical study raises several questions that guide the next iteration:

1. **When does adaptive delegation help?** Expand the scenario and seed coverage to understand why the gains differ between nominal, intent-shift, instruction-change, and resource-shock conditions.
2. **What is the resource trade-off?** Measure reasoning invocations, cumulative and percentile latency, and compute or token use where applicable. Compare policies under matched budgets and examine performance across different budget levels.
3. **Which capabilities contribute?** Run ablations that remove or disable individual reasoning capabilities and the adaptive orchestration mechanism.
4. **Are the safety measures consistent?** Audit the relationship between minimum-clearance measurements, estimated risk, and constraint violations. Keep heuristic risk scores distinct from calibrated collision probabilities.
5. **How should the orchestrator adapt?** Investigate learning from demonstrations and observed behaviour, alongside symbolic rules and interpretable concept-based arbitration.
6. **How well does the framework transfer?** Evaluate suitable existing social-navigation environments through adapters before making claims about multi-simulator support. Human assessment will be needed for claims about perceived social appropriateness.

The longer-term direction is to study the framework as a systems and decision-architecture question: how to coordinate fast control, symbolic constraints, social-context estimation, counterfactual planning, and deliberative reasoning under changing mission and resource conditions.

## 7. Repository structure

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

## References

The related-work discussion is informed by the following papers and research directions. They are starting points for the comparison, not evidence that the proposed combination is novel by itself.

- **RARRL:** [arXiv paper](https://arxiv.org/html/2603.16673v5)
- **PAD — Perception–Awareness–Decision: Socially-Aware Robot Navigation and Interaction:** [paper](http://www.iri.upc.edu/files/scidoc/3125-Perception%E2%80%93Awareness%E2%80%93Decision:-Socially-Aware-Robot-Navigation-and-Interaction.pdf)
- **SocialNav (CVPR 2026):** [CVF paper](https://openaccess.thecvf.com/content/CVPR2026/papers/Chen_SocialNav_Training_Human-Inspired_Foundation_Model_for_Socially-Aware_Embodied_Navigation_CVPR_2026_paper.pdf)
- **Embodied-R1:** [ICLR paper](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0f7ad318868d228b980b13cf827e85f4-Abstract-Conference.html)
- **SocialGym 2.0:** [AAAI paper](https://dl.acm.org/doi/10.1609/aaai.v38i21.30562)
- **SocNavBench:** [paper](https://dl.acm.org/doi/10.1145/3476413)

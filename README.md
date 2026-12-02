# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

A **conceptual framework with a small empirical proof-of-concept** exploring how a socially aware robot should decide when to use fast control, lightweight reasoning, planning, or deeper deliberation while navigating around people.

> **Status:** Early-stage research. The main goal is to develop and explain a framework for dynamic reasoning and control delegation. The accompanying notebook is a preliminary synthetic simulation study—not a validation of the complete framework or a real-world safety claim.

## The research idea

A robot navigating around people must decide more than where to move. It must also decide **what kind of response the situation requires, and how much reasoning is worth spending on it**.

A fast controller may be enough when people behave predictably. A sudden change in human movement, an ambiguous encounter, a blocked route, or a new instruction may call for adaptation, planning, or deeper deliberation. More reasoning may help, but it also costs time and computational resources.

**Research question**

*Under changing human behaviour and mission demands, how should a robot allocate its control and reasoning capabilities to balance safety, social behaviour, mission progress, and inference cost?*

The proposed answer is an **explainable, resource-aware meta-orchestrator**. It uses the robot's mission state, safety conditions, social context, uncertainty about human behaviour, interaction history, and remaining reasoning budget to select or combine the capabilities needed at that moment.

The principle is simple:

> Use the least costly combination of reasoning and control that is appropriate for the situation, while keeping safety constraints in force.

This goes beyond a binary *ACT versus THINK* choice. Capabilities may work at different rates and can be combined; fast control and safety checks do not need to stop whenever deeper reasoning is invoked.

## Proposed framework

The framework considers a spectrum of capabilities:

| Capability | Purpose |
|---|---|
| **Reactive control** | Fast, continuous navigation in ordinary situations. |
| **Symbolic / heuristic reasoning** | Explicit safety, feasibility, social-norm, and resource checks. |
| **Social-context estimation** | Interprets observed human movement and context while retaining uncertainty. |
| **Counterfactual planning** | Compares possible actions, paths, or subgoals when reactive control is insufficient. |
| **Deliberative reasoning** | Handles difficult ambiguity, complex instruction changes, or social interaction; may use a foundation model. |

The orchestrator considers four broad groups of signals:

- **Mission:** goal progress, urgency, and instruction changes.
- **Safety:** proximity, predicted encounters, time-to-collision, and available safety margin.
- **Social context:** human movement, possible intent, ambiguity, and interaction history.
- **Resources:** remaining reasoning budget and expected inference cost or latency.

A further part of the framework is **traceable, on-demand explanation**: record why a capability was activated or a safety override occurred, especially for difficult transitions. Explanations should be grounded in the actual decision conditions; a post-hoc generated explanation alone is not proof of causality.

The final mathematical formulation and policy-learning method remain open research work. The framework can first be studied with interpretable symbolic arbitration and later extended to learned or hybrid selection policies.

## What is implemented

`SocialNavR1_Final.ipynb` is a self-contained Google Colab prototype. It tests a small part of the broader framework in a seeded synthetic 2D navigation environment.

The notebook includes:

- Reactive navigation and a constraint-based safety layer.
- Social-context estimation and a behaviour learner trained on included demonstration data.
- Multi-waypoint planning and counterfactual trajectory evaluation.
- Local reasoning resources for symbolic social reasoning, case retrieval, and proposal critique.
- An orchestrator that selects and combines capabilities using the current situation and an abstract reasoning budget.
- An optional Gemini deliberation interface and structured decision traces.

**The notebook is not the whole framework.** It does not yet implement a trained end-to-end meta-policy, validated real-world intent inference, physical robot control, or evaluation across external simulators. It is a first empirical slice intended to make parts of the conceptual design inspectable and testable.

## Preliminary results

The pilot compares five policies across four synthetic scenarios, using **five paired seeds (42–46)**:

- **Nominal:** ordinary or cooperative pedestrian movement.
- **Intent shift:** human movement changes during an episode.
- **Instruction / norm change:** a mission instruction or social constraint changes mid-task.
- **Resource shock:** the available reasoning budget changes during an episode.

The adaptive policy is compared below with the reactive baseline (B0). Values are mean paired differences: **adaptive minus B0**. Fewer social violations (negative) and greater minimum clearance (positive) are preferable.

| Scenario | Social violations | Minimum clearance |
|---|---:|---:|
| Nominal | **−5.00** | **+0.239 m** |
| Intent shift | **−3.80** | **+0.386 m** |
| Instruction / norm change | −0.20 | +0.069 m |
| Resource shock | **−6.00** | **+0.220 m** |

Across these five runs, B0 and the adaptive policy both had a mean success rate of 1.0 and a mean collision rate of 0.0 in all four scenarios. The pilot therefore shows no success-rate or collision-rate advantage for the adaptive policy in these conditions. Mission progress and wall-clock timing also did not improve consistently in every scenario.

The early pattern is that the adaptive policy recorded fewer social-space violations and greater minimum clearance than B0 in all four scenarios. The difference was largest in nominal flow, intent shift, and resource shock, and small for instruction / norm change.

These findings are **descriptive only**. Five seeds cannot establish statistical significance or general performance. Social-space violations are simulation proxies, not human judgments of social appropriateness.

### Gemini status

The notebook can access Gemini through Colab Secrets when deliberative reasoning is selected and the call budget permits it. However, the saved five-seed benchmark contains **no successful live Gemini calls**. A development trace showed a provider error and subsequent call-cap fallbacks. The current results therefore reflect the local reasoning portfolio and orchestration logic—not a demonstrated benefit from live LLM reasoning.

## Run the notebook

1. Open `SocialNavR1_Final.ipynb` in Google Colab and run the cells from top to bottom.
2. To enable Gemini, add a Colab Secret named `GEMINI_API_KEY` and enable Notebook access. `GOOGLE_API_KEY` is also accepted.
3. `R4_EXECUTION_MODE = "live_if_configured"` enables calls only when the orchestrator selects R4 and the per-episode cap permits them. Set it to `"deterministic"` for an API-free run.
4. Benchmark tables, episode results, ablations, resource summaries, and plots are saved under `bench_research_final_outputs/`.

Keep API keys in Colab Secrets; do not put them in the notebook or repository.

## Limitations and next steps

- **Synthetic environment:** test one external social-navigation simulator or pedestrian-trajectory dataset before claiming external validation.
- **Small pilot:** run a variance/runtime pilot, then increase the number of paired seeds and report per-seed results, effect sizes, and confidence intervals.
- **Ablations:** isolate the contribution of adaptive selection, intermediate reasoning resources, retrieval, the critic, and the safety layer.
- **Risk and behaviour validation:** calibrate risk estimates against observed outcomes and evaluate the behaviour learner on properly held-out trajectory data.
- **Resource comparison:** verify successful live Gemini calls and compare adaptive reasoning with matched resource-aware and always-deliberative conditions using actual calls, tokens, failures, and latency.
- **Framework paper:** formalize the orchestrator's inputs, capability choices, decision authority, cost model, safety/resource constraints, and explanation mechanism. Keep the framework's intended scope separate from the smaller notebook implementation.

## Related work

These works help position the problem. The project does not claim that resource-aware orchestration, multi-module navigation, or socially aware navigation is new by itself. Any novelty claim requires a broader literature review and direct comparisons.

- [RARRL — Resource-Aware Reasoning for Embodied Tasks](https://arxiv.org/html/2603.16673v5)
- [PAD — Perception–Awareness–Decision: Socially-Aware Robot Navigation and Interaction](http://www.iri.upc.edu/files/scidoc/3125/Perception%E2%80%93Awareness%E2%80%93Decision:-Socially-Aware-Robot-Navigation-and-Interaction.pdf)
- [SocialNav — Training Human-Inspired Foundation Model for Socially-Aware Embodied Navigation (CVPR 2026)](https://openaccess.thecvf.com/content/CVPR2026/papers/Chen_SocialNav_Training_Human-Inspired_Foundation_Model_for_Socially-Aware_Embodied_Navigation_CVPR_2026_paper.pdf)
- [Embodied-R1](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0f7ad318868d228b980b13cf827e85f4-Abstract-Conference.html)

---

**In one sentence:** This project proposes an explainable framework for deciding *when, how, and how much to reason* as people, missions, safety conditions, and computational resources change, supported by a small initial simulation study.

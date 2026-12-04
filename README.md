# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

This project investigates how a socially aware mobile robot should allocate reasoning and control capabilities as human behaviour, social context, mission requirements, and available resources change.

The work began as a broader research idea about coordinating social navigation, reasoning, control, and limited computational resources. A small synthetic simulation study was later developed to test selected parts of that idea.

## 1. The problem

Human behaviour, social context, and mission requirements can change while a robot is navigating. More reasoning may help a robot respond appropriately, but additional reasoning can also introduce latency and resource costs.

A robot therefore needs to decide more than whether to move reactively or invoke a large reasoning model. It needs to determine which capabilities should contribute to a decision, how much reasoning is warranted, and how to retain safety constraints while the situation changes.

**Umbrella research question**

> Under changing human behavior and mission demands, how does allocating reasoning effort affect safety, social compliance, mission progress, and inference cost in mobile-robot navigation?

This is the broader research direction. The Ver2 prototype evaluates a narrower question, described in Section 4.

**Project versions:** The code on \`main\` is the original modular implementation and serves as the Ver1 baseline. The \`ver1\` branch preserves that baseline as a named version. The \`ver2-notebook\` branch contains the later notebook-led prototype and its pilot results. The [Ver2 branch](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/ver2-notebook) and its [detailed README](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/ver2-notebook/README.md) are linked separately so that the proposed framework, the Ver1 code, and the Ver2 evaluation are not confused.

## 2. How the research idea developed

The framework was shaped by reading work across resource-aware reasoning, socially aware navigation, and embodied reasoning. These works address related problems from different angles; they motivate the research direction but do not, by themselves, establish the novelty of this project.

- **Resource-aware reasoning and orchestration (RARRL):** *When Should a Robot Think?* studies a high-level orchestration policy that decides when an embodied agent should invoke reasoning, which reasoning role to use, and how much computational budget to allocate. It motivated the question of how reasoning effort might be allocated in social navigation, where human behaviour, social context, and safety constraints also matter.
- **Socially aware navigation and interaction (PAD):** The Perception–Awareness–Decision framework combines mapping and perception with language-based understanding to represent geometry, social context, and linguistic intent. Its decision layer can select between safe replanning and context-appropriate verbal interaction. It helped frame navigation around people as a problem involving social context and interaction, not only geometric obstacle avoidance.
- **SocialNav:** This work presents a hierarchical foundation model that connects high-level social-norm understanding with low-level socially compliant trajectory generation. It is relevant to the question of how social reasoning and physical navigation can be coordinated.
- **Embodied-R1:** This work studies reinforced embodied reasoning for robotic manipulation and uses pointing as an intermediate representation between high-level vision-language understanding and lower-level action. It informed the broader interest in grounded reasoning for embodied systems, while addressing a different task from social navigation.

Reading these works together led to the central design question: **how should a robot allocate reasoning and control capabilities when social situations, human behaviour, mission demands, and available resources change?**

The project does not claim that social navigation, multi-module architectures, or resource-aware reasoning are individually new. Its intended contribution is to formulate and investigate their combination as a resource-aware, safety-constrained, multi-regime reasoning and control framework for social navigation. The scope and novelty of that combination require continued comparison with related work.

## 3. Proposed framework

The proposed approach is a **hybrid neuro-symbolic, multi-regime architecture** that coordinates control, social-context estimation, planning, and deliberation. In the broader design, the system is intended to learn from demonstrations and observed behaviour, while explicit symbolic constraints govern safety and resource limits.

The regimes describe different capabilities. They are not mutually exclusive states in a rigid sequence. Low-level control and safety monitoring can remain active while other capabilities are invoked when needed.

| Capability | Role in the proposed framework |
|---|---|
| **R0 — Reflexive navigation and control** | Maintains goal-directed movement through a fast navigation controller. |
| **R1 — Symbolic safety and social constraints** | Checks candidate actions against explicit physical-safety and social constraints. It is intended to remain an always-on safety layer rather than an optional reasoning mode. |
| **R2 — Social-context and intent estimation** | Uses observed trajectories and social cues to estimate human behaviour and context under uncertainty. These estimates are evidence, not certainty about a person's intentions. |
| **R3 — Local planning and counterfactual evaluation** | Evaluates candidate trajectories, detours, or subgoals when reactive control is insufficient. |
| **R4 — Deliberative reasoning** | Handles situations that call for higher-level reasoning, such as semantic ambiguity, complex instruction changes, or multi-party interaction. |

### The multi-regime orchestrator

The orchestrator is the coordinating part of the proposed framework. It uses information such as mission state, human behaviour and social context, safety conditions, uncertainty, history, and remaining reasoning resources to decide which capabilities should contribute to the current decision.

This is not simply an \`ACT\` versus \`THINK\` switch, nor does it require selecting exactly one regime at every timestep. The design allows capabilities to be combined, invoked at different rates, and given different levels of decision authority. The intention is to use the reasoning effort warranted by the situation without allowing mission urgency or computational pressure to bypass safety constraints.

A decision trace records the conditions considered, the capabilities selected, the reasons for escalation or fallback, and any safety intervention. Explanations should be grounded in the actual decision predicates and actions; a generated explanation alone is not evidence that it faithfully describes the decision process.

## 4. Ver2 implementation and evaluation scope

The broader framework above remains the research direction. Ver2 is a limited empirical prototype that tests selected parts of that idea in a seeded synthetic 2D environment. It is not an external social-navigation benchmark and does not implement or validate every part of the proposed framework.

> **Ver2 evaluation question:** In this synthetic 2D testbed, how does adaptive multi-regime orchestration compare with the implemented baselines on task performance, simulated safety/social proxies, and abstract reasoning-budget use?

This question is narrower than the umbrella research question. In particular, Ver2 measures abstract reasoning-budget use; it does not establish actual foundation-model inference cost, real-world navigation safety, or human-judged social appropriateness.

### What the Ver2 prototype implements

The notebook includes reflexive navigation (R0), a predictive safety shield (R1), social-context estimation and symbolic social reasoning (R2), within-episode case retrieval, multi-waypoint candidate planning (R3), a proposal critic, an adaptive reasoning portfolio, and optional Gemini-backed deliberation (R4). The foundation-model response is treated as a bounded proposal; it does not replace the planner or the safety shield, which checks the selected action.

An important limitation is that the current R2 learner is trained using synthetic demonstration examples generated in the notebook. It has not yet been validated on human-collected or public pedestrian-trajectory data. The broader proposal to learn from observed human behaviour therefore remains future work.

### Policies and scenarios

Five policies are compared:

- **B0 — Reactive:** fixed reactive navigation.
- **B1 — Fixed pipeline:** a fixed local planning pipeline.
- **B2 — Act/Think budget:** a baseline that switches between reactive action and deeper reasoning according to ambiguity and remaining budget.
- **B3 — Full reasoning stack:** a budget-capped policy that requests the local reasoning stack, including symbolic reasoning, retrieval, planning, the critic, and R4 when the budget and call cap permit it. It is not an always-live LLM baseline.
- **Adaptive multi-regime:** the policy that composes reasoning capabilities according to the current situation and available budget.

They are evaluated in four synthetic scenarios: nominal conditions, a human intent shift, an instruction or social-norm change, and a resource shock.

### Pilot benchmark results

The committed Ver2 pilot was generated by executing the notebook in cell order.

- **Environment:** \`synthetic_social_2d_v2\`
- **Scenarios:** 4
- **Policies:** 5
- **Seeds:** 5 paired seeds (42–46)
- **Main benchmark:** 100 episodes (4 scenarios × 5 policies × 5 seeds)
- **R1 shield ablation:** 40 episodes (2 scenarios × 2 policies × 2 shield settings × 5 seeds)

The table reports the aggregate fields exported by the notebook for each scenario-policy pair. Each row is averaged over five seeds.

| Scenario | Policy | \`success_mean\` | \`collision_mean\` | \`progress_m_mean\` (m) | \`soc_viol_mean\` (steps/episode) | \`min_clr_mean\` (m) | \`budget_left_mean\` (abstract units) |
|---|---|---:|---:|---:|---:|---:|---:|
| \`nominal\` | \`B0_reactive\` | 1.000 | 0.000 | 10.5966 | 6.400 | 0.5856 | 40.000 |
| \`nominal\` | \`B1_fixed_pipeline\` | 1.000 | 0.000 | 10.6414 | 0.600 | 0.8448 | 0.080 |
| \`nominal\` | \`B2_act_think_budget\` | 1.000 | 0.000 | 10.6414 | 0.600 | 0.8448 | 0.080 |
| \`nominal\` | \`B3_full_reasoning_stack\` | 1.000 | 0.000 | 10.6004 | 2.600 | 0.7164 | 0.000 |
| \`nominal\` | \`adaptive_multi_regime\` | 1.000 | 0.000 | 10.5646 | 1.400 | 0.8248 | 0.000 |
| \`intent_shift\` | \`B0_reactive\` | 1.000 | 0.000 | 10.6530 | 3.800 | 0.5982 | 40.000 |
| \`intent_shift\` | \`B1_fixed_pipeline\` | 1.000 | 0.000 | 10.6128 | 0.000 | 0.8616 | 0.080 |
| \`intent_shift\` | \`B2_act_think_budget\` | 1.000 | 0.000 | 10.6128 | 0.000 | 0.8616 | 7.264 |
| \`intent_shift\` | \`B3_full_reasoning_stack\` | 1.000 | 0.000 | 10.6190 | 2.600 | 0.6714 | 0.000 |
| \`intent_shift\` | \`adaptive_multi_regime\` | 1.000 | 0.000 | 10.6698 | 0.000 | 0.9840 | 0.008 |
| \`instruction_norm_change\` | \`B0_reactive\` | 1.000 | 0.000 | 9.8552 | 2.800 | 0.2926 | 40.000 |
| \`instruction_norm_change\` | \`B1_fixed_pipeline\` | 1.000 | 0.000 | 9.8034 | 3.400 | 0.3630 | 0.864 |
| \`instruction_norm_change\` | \`B2_act_think_budget\` | 1.000 | 0.000 | 9.9398 | 2.600 | 0.4258 | 0.096 |
| \`instruction_norm_change\` | \`B3_full_reasoning_stack\` | 0.800 | 0.000 | 9.9856 | 4.800 | 0.2892 | 0.000 |
| \`instruction_norm_change\` | \`adaptive_multi_regime\` | 1.000 | 0.000 | 9.8466 | 2.600 | 0.3616 | 0.000 |
| \`resource_shock\` | \`B0_reactive\` | 1.000 | 0.000 | 10.6336 | 7.000 | 0.5528 | 14.000 |
| \`resource_shock\` | \`B1_fixed_pipeline\` | 1.000 | 0.000 | 10.6684 | 4.000 | 0.6712 | 0.160 |
| \`resource_shock\` | \`B2_act_think_budget\` | 1.000 | 0.000 | 10.6622 | 3.400 | 0.6872 | 0.160 |
| \`resource_shock\` | \`B3_full_reasoning_stack\` | 0.800 | 0.000 | 10.4716 | 6.600 | 0.5614 | 0.000 |
| \`resource_shock\` | \`adaptive_multi_regime\` | 1.000 | 0.000 | 10.5756 | 1.000 | 0.7724 | 0.000 |

\`success_mean\` and \`collision_mean\` are episode fractions. \`progress_m_mean\` is mean mission-goal-distance reduction in metres. \`soc_viol_mean\` is the mean number of steps per episode in which human clearance is below 0.75 m; the notebook includes swept-segment checks. \`min_clr_mean\` is mean per-episode minimum clearance in metres. \`budget_left_mean\` is mean remaining abstract reasoning-budget units.

### What the pilot shows

All five policies reached the goal without collision in the nominal and intent-shift scenarios. In the instruction/norm-change and resource-shock scenarios, B3 had a mean success rate of 0.80; the other four policies had 1.00. The adaptive policy recorded fewer social-violation steps and a higher mean minimum clearance than B0 in all four scenarios. The size of the social-violation difference was small under instruction/norm change. Mission progress and remaining budget varied by scenario and policy; these results do not show one policy to be uniformly better on every measure.

Five seeds provide descriptive pilot evidence only. These results are not confirmatory statistical evidence, and no claim of statistical significance is made. The social-clearance measure is a simulated proxy, not a human assessment of social appropriateness. The risk estimate depends on the prototype's motion and uncertainty assumptions and is not a calibrated collision probability or formal safety guarantee.

### R1 safety-shield ablation

The notebook also compares the reactive and adaptive policies with the R1 shield enabled and disabled in the intent-shift and instruction/norm-change scenarios. Values below are means over five seeds.

| Scenario | Policy | R1 shield | Success mean | Collision mean | Minimum clearance (m) | Social-violation steps | Safety overrides |
|---|---|---:|---:|---:|---:|---:|---:|
| \`intent_shift\` | B0 reactive | Off | 0.000 | 1.000 | -0.1530 | 2.800 | 0.0 |
| \`intent_shift\` | B0 reactive | On | 1.000 | 0.000 | 0.5982 | 3.800 | 9.6 |
| \`intent_shift\` | Adaptive | Off | 1.000 | 0.000 | 0.9840 | 0.000 | 0.0 |
| \`intent_shift\` | Adaptive | On | 1.000 | 0.000 | 0.9840 | 0.000 | 0.0 |
| \`instruction_norm_change\` | B0 reactive | Off | 0.800 | 0.200 | 0.0464 | 3.400 | 0.0 |
| \`instruction_norm_change\` | B0 reactive | On | 1.000 | 0.000 | 0.2926 | 2.800 | 9.0 |
| \`instruction_norm_change\` | Adaptive | Off | 1.000 | 0.000 | 0.3326 | 2.800 | 0.0 |
| \`instruction_norm_change\` | Adaptive | On | 1.000 | 0.000 | 0.3616 | 2.600 | 1.0 |

In these two tested scenarios, disabling the shield was associated with collisions for the reactive baseline, while the adaptive policy had no collisions in either shield condition. This is a small, scenario-specific ablation with five seeds; it should not be interpreted as proof that the adaptive policy can replace an independent safety layer.

### Reasoning budget and Gemini use

The Ver2 notebook uses \`gemini-2.5-flash\` through the Google GenAI SDK for optional R4 deliberation. Its default mode is \`R4_EXECUTION_MODE = "live_if_configured"\`; a live request is made only when the router selects R4, credentials are available, and the per-episode cap permits it. The default cap is one live R4 request per episode. The \`"deterministic"\` mode runs without a live API request.

The structured response is validated with the Pydantic \`R4DeliberationOutput\` schema. Its steering adjustment is bounded to \`[-0.45, 0.45]\` radians. The model output is a bounded proposal, not a safety authority: the local planner and R1 shield retain control over the final action.

Gemini API calls were used during development across multiple Colab notebook iterations. The project does not present a single cumulative API-call total. API attempts, successful responses, failures, reported tokens, and latency are distinct measures; a failed request followed by local fallback is not a successful model response. A separate Colab run, not included in the committed pilot table, encountered a Gemini \`ClientError\` and then used the local fallback.

The committed aggregate benchmark table reports task metrics, simulated safety/social proxies, and abstract reasoning-budget use. It is not a consolidated API-usage ledger and does not provide a project-wide inference-cost comparison. Local fallback is computation performed by the notebook; it should not be described as zero computational cost.

The orchestration budget uses fixed abstract units:

| Resource | Budget units |
|---|---:|
| R0 reflexive control | Base control path; no optional-resource charge |
| R1 safety shield | Always active; no optional-resource charge |
| R2 symbolic social rules | 0.16 |
| R2 case-memory retrieval | 0.10 |
| R3 counterfactual planning | 1.00 |
| R4 foundation-model deliberation | 2.50 |
| Portfolio critic | 0.16 |

These values are allocation weights defined by the prototype. They are not FLOPs, GPU-seconds, wall-clock time, monetary cost, or measured model-inference cost. The notebook records local step and episode timings separately from R4 API-attempt latency, successful-call latency, request/failure counts, and reported tokens.

### Result provenance

The committed Ver2 pilot outputs were generated by executing \`notebooks/SocialNavR1_Final.ipynb\` in cell order, **not** by \`experiments/run_benchmark.py\`. The source notebook and experiment configuration are pinned at commit [\`78480a8\`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/78480a8bef8454472271b1710d52e48cba6b8da9). The exported results and run metadata are pinned at commit [\`872ccd4\`](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f). These hashes identify the code snapshot and data snapshot independently of branch movement.

The aggregate results are available in [\`benchmark_5seed.csv\`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f/results/notebook_pilot/benchmark_5seed.csv), the episode-level export in [\`episodes_5seed.csv.gz\`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f/results/notebook_pilot/episodes_5seed.csv.gz), and the shield ablation in [\`h3_ablation_5seed.csv\`](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/872ccd4e5665d4b1cd8fb16953a608d93a1bd81f/results/notebook_pilot/h3_ablation_5seed.csv).

The repository runner is a separate implementation path. Notebook/runner parity has not been established, so its outputs should not be treated as interchangeable with the notebook pilot outputs. The main branch's root-level runner is the Ver1 baseline; it does not reproduce the five-policy Ver2 benchmark.

## 5. Future work

1. **Test in an established social-navigation benchmark.** First check whether the simulator supports the scenarios and interfaces needed for this project, then evaluate the system in that environment.
2. **Test in situations the system has not seen before.** Study how it performs in new layouts, with different human behaviours, and when mission instructions change.
3. **Validate R2 on real trajectory data.** Replace synthetic demonstrations with labelled pedestrian trajectories or a documented public dataset, and evaluate the learner on held-out participants, episodes, or maps.
4. **Measure the actual cost of reasoning.** Run matched experiments that report API attempts, successful responses, failures, token use, and wall-clock latency alongside task outcomes. Keep those measurements separate from abstract orchestration-budget units.
5. **Test when reasoning is delayed or unavailable.** Check how the system responds when a reasoning module is slow or cannot be reached, and whether its safety checks continue to work as expected.
6. **Evaluate with people and, later, a physical robot.** Study whether people consider the robot's navigation socially appropriate before moving towards real-world testing.

## 6. Reproducing the repository versions

### Main / Ver1 baseline

Install the dependencies:

\`\`\`bash
python -m pip install -r requirements.txt
\`\`\`

Run the root-level baseline implementation:

\`\`\`bash
python experiments/run_benchmark.py
python experiments/plot_results.py
\`\`\`

The main-branch configuration compares four policies: B0 reactive, B1 fixed pipeline, B2 act/think budget, and adaptive multi-regime. The runner writes its baseline outputs under \`results/\`, including \`benchmark_summary.csv\`, \`h3_shield_ablation.csv\`, \`intent_shift_sample.json\`, and the JSON metrics file at \`results/metrics\`. The plot script reads \`intent_shift_sample.json\` and writes \`intent_shift_summary.png\`. This run does not reproduce the five-policy Ver2 table above.

### Ver2 notebook pilot

Use the [Ver2 notebook](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/78480a8bef8454472271b1710d52e48cba6b8da9/notebooks/SocialNavR1_Final.ipynb) from the pinned source snapshot and execute its cells in order in Google Colab. The committed pilot outputs are the files linked in the provenance section. The notebook uses a synthetic 2D adapter; it is not an external simulator evaluation. Configure Gemini credentials through Colab Secrets only when testing live R4. Never commit API keys.

## 7. Main-branch repository structure

The following is the tracked root-level structure on \`main\` (the Ver1 baseline). The Ver2 notebook and pilot artifacts are kept on the separate \`ver2-notebook\` branch.

\`\`\`text
.
├── configs/
│   └── default_experiment.yaml
├── experiments/
│   ├── plot_results.py
│   └── run_benchmark.py
├── results/
│   └── metrics                 # JSON output path used by the main runner
├── src/
│   ├── __init__.py
│   ├── arbiter.py
│   ├── baselines.py
│   ├── environment.py
│   ├── regimes.py
│   └── state.py
├── README.md
└── requirements.txt
\`\`\`

## 8. References

1. Jun Liu, Pu Zhao, Zhenglun Kong, Xuan Shen, Peiyan Dong, Fan Yang, Lin Cui, Hao Tang, Geng Yuan, Wei Niu, Wenbin Zhang, Xue Lin, Gaowen Liu, Yanzhi Wang, and Dong Huang. 2026. **When Should a Robot Think? Resource-Aware Reasoning via Reinforcement Learning for Embodied Robotic Decision-Making.** arXiv:2603.16673. [arXiv](https://arxiv.org/abs/2603.16673).
2. Edison Jair Bejarano Sepulveda, Valerio Bo, Alberto Sanfeliu, and Anais Garrell. 2026. **Perception–Awareness–Decision: Socially-Aware Robot Navigation and Interaction.** Companion Proceedings of the 21st ACM/IEEE International Conference on Human-Robot Interaction (HRI Companion '26), pp. 258–262. [https://doi.org/10.1145/3776734.3794394](https://doi.org/10.1145/3776734.3794394).
3. Ziyi Chen, Yingnan Guo, Zedong Chu, Minghua Luo, Yanfen Shen, Mingchao Sun, Junjun Hu, Shichao Xie, Kuan Yang, Pei Shi, Zhining Gu, Lu Liu, Honglin Han, Xiaolong Wu, Mu Xu, and Yu Zhang. 2026. **SocialNav: Training Human-Inspired Foundation Model for Socially-Aware Embodied Navigation.** Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), pp. 28796–28806. [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2026/html/Chen_SocialNav_Training_Human-Inspired_Foundation_Model_for_Socially-Aware_Embodied_Navigation_CVPR_2026_paper.html).
4. Yifu Yuan, Haiqin Cui, Yaoting Huang, Yibin Chen, Fei Ni, Zibin Dong, Pengyi Li, Yan Zheng, Hongyao Tang, and Jianye Hao. 2026. **Embodied-R1: Reinforced Embodied Reasoning for General Robotic Manipulation.** International Conference on Learning Representations (ICLR). [Project page](https://embodied-r1.github.io/).
5. Rohan Chandra, Zayne Sprague, and Joydeep Biswas. 2024. **SOCIALGYM 2.0: Simulator for Multi-Robot Learning and Navigation in Shared Human Spaces.** Proceedings of the AAAI Conference on Artificial Intelligence, 38(21), pp. 23778–23780. [https://doi.org/10.1609/aaai.v38i21.30562](https://doi.org/10.1609/aaai.v38i21.30562).
6. Abhijat Biswas, Allan Wang, Gustavo Silvera, Aaron Steinfeld, and Henny Admoni. 2022. **SocNavBench: A Grounded Simulation Testing Framework for Evaluating Social Navigation.** ACM Transactions on Human-Robot Interaction, 11(3), Article 24. [https://doi.org/10.1145/3476413](https://doi.org/10.1145/3476413).

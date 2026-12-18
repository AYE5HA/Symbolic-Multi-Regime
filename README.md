# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

This project investigates how a socially aware mobile robot should allocate reasoning and control capabilities as human behaviour, social context, mission requirements, and available resources change.

The work began as a broader research idea about coordinating social navigation, reasoning, control, and limited computational resources. A small synthetic simulation study was later developed to test selected parts of that idea.

## Research question

> Under changing human behaviour and mission demands, how does allocating reasoning effort affect safety, social compliance, mission progress, and inference cost in mobile-robot navigation?

The Ver2 pilot evaluates a narrower question in a synthetic 2D testbed. It does not establish real-world safety, human-judged social appropriateness, or actual foundation-model inference cost.

For an overview of the implementation, evidence, and research limitations, see the [Evidence Audit and Scope](docs/audit-and-scope.md).

For the experimental methodology, implementation details, complete results, and ablation analysis, see the [Detailed Ver2 Pilot Report](docs/ver2-pilot-report.md).

**Current status:** research prototype; synthetic 2D pilot; descriptive results (five seeds); not validated on human trajectories, an external social-navigation simulator, or a physical robot.

## Research context

The project draws on several related directions:

- **RARRL — resource-aware reasoning:** studies high-level orchestration of reasoning roles and computational budgets in embodied agents. It motivates the broader question of when and how much an agent should reason.
- **PAD — socially aware navigation and interaction:** combines perception, social context and linguistic intent to inform safe replanning or context-appropriate verbal interaction.
- **SocialNav:** connects high-level social-norm reasoning with low-level socially compliant trajectory generation.
- **Embodied-R1:** explores grounded embodied reasoning for robotic manipulation, using pointing as an intermediate representation between vision-language understanding and lower-level action.
- **SocialGym 2.0 and SocNavBench:** provide candidate simulation and evaluation references for social navigation. Neither benchmark has been evaluated in the current pilot.

These works motivate the research direction; they do not establish the novelty of this project by themselves.

## Proposed framework

The proposed approach is a **hybrid neuro-symbolic, multi-regime architecture**. R0–R4 describe capabilities that can be composed at different rates and with different decision authority; they are not mutually exclusive states in a rigid sequence.

| Capability | Intended role |
|---|---|
| **R0 — Reflexive navigation and control** | Fast, goal-directed movement. |
| **R1 — Risk estimation and safety constraints** | Sampling-based risk estimation using Gaussian motion prediction and a Wilson upper bound to assess candidate actions against explicit physical-safety and social constraints; intended as an always-on layer. |
| **R2 — Social-context and intent estimation** | Uses observed trajectories and social cues to estimate human behaviour under uncertainty. |
| **R3 — Local planning and counterfactual evaluation** | Evaluates candidate trajectories, detours and subgoals when reactive control is insufficient. |
| **R4 — Deliberative reasoning** | Handles semantic ambiguity, complex instruction changes and multi-party interaction. |
| **Orchestrator** | Uses mission state, human behaviour and social context, safety conditions, uncertainty, history, and remaining resources to decide which capabilities should contribute. |

The design allows multiple capabilities to remain active together. Learning from demonstrations and observed behaviour remains part of the broader research direction.

## Novelty boundary

The individual components are informed by existing work in resource-aware reasoning, socially aware navigation, embodied reasoning, prediction, and constrained planning. The intended contribution is to investigate their combination as a resource-aware, safety-constrained, multi-regime reasoning and control framework for social navigation.

The current prototype is an integration pilot. It does not establish that the combined architecture is novel, that each capability is independently effective, or that the system is validated for deployment.

## Ver2 pilot and hypotheses

The Ver2 evaluation question is:

> In this synthetic 2D testbed, how does adaptive multi-regime orchestration compare with the implemented baselines on task performance, simulated safety/social proxies, and abstract reasoning-budget use?

The project is organized around three hypothesis areas, referred to as H1–H3 in the pilot report:

- **H1 — Adaptation:** whether adaptive reasoning allocation improves social compliance and mission adaptation under changing human behaviour and mission demands, compared with reactive and fixed-pipeline baselines.
- **H2 — Resource trade-off:** whether selective reasoning allocation reduces reasoning-resource use while keeping task and safety outcomes within pre-specified bounds, compared with an always-deliberative reference.
- **H3 — Safety layer:** whether the R1 risk-estimation layer reduces unsafe outcomes compared with operation without R1.

The pilot compares five policies across four scenarios with five paired seeds (42–46), for 100 main-benchmark episodes. A separate 40-episode R1 ablation was also run.

**Baseline note:** B2 is a project-defined heuristic for act-versus-think allocation. It is inspired by the broader reasoning-allocation problem studied by RARRL, but it is not a reproduction of RARRL's learned orchestration policy.

The current results are preliminary:

- All five policies reached the goal without collision in the nominal and intent-shift scenarios.
- B3, the budget-capped full reasoning-stack comparator, had a mean success rate of 0.80 in instruction/norm-change and resource-shock; the other policies had 1.00.
- Adaptive recorded fewer social-violation steps than the reactive baseline in all four scenarios. However, in the nominal scenario B1 and B2 each recorded 0.6 social-violation steps per episode, compared with 1.4 for adaptive; adaptive was not the best policy on this measure in every scenario.
- In the two-scenario R1 ablation, disabling R1 was associated with collisions for B0. The adaptive policy's success and collision outcomes did not change between R1 settings in either tested scenario.

Five seeds provide descriptive evidence only. Social-clearance measurements are simulated proximity proxies, not human evaluations. The report contains full tables, B3 episode-level failure details, API accounting, metric definitions and pinned provenance.

**Hypothesis status in the current Ver2 pilot:** H1 is inconclusive; H2 has partial experimental evidence, but remains unestablished; H3 has preliminary, narrow evidence only. An earlier, separate four-policy exploratory run did use live Gemini (185 API attempts, 36 successful structured responses and 9,176 reported tokens), but it did not include the matched always-deliberative live-R4 baseline required by H2. These are evidence-status labels, not conclusions about whether the research hypotheses are true.

The earlier live-Gemini experiment is documented separately in [Live Gemini development test](docs/live-gemini-development-test.md). Its [executed notebook with saved Colab outputs](notebooks/archive/SocialNavR1_live_gemini_exploratory.ipynb) and [per-scenario API-usage summary](results/live_gemini_exploratory/benchmark_api_usage_5seed.csv) are retained. The later 100-episode export remains a fallback-only run; its zero live-call counters apply only to that export.

## Reproducing the committed pilot

1. Open the notebook in Google Colab or a compatible Jupyter environment.
2. Install the notebook dependencies and execute cells in order.
3. For an API-free rerun, set `R4_EXECUTION_MODE = "deterministic"`. For live inference, configure the key privately and follow the separate experiment notes in [Live Gemini development test](docs/live-gemini-development-test.md).
4. Compare the regenerated aggregate files with the committed exports in `results/notebook_pilot/`.

The committed five-seed export was executed in a Python 3.13.5 notebook environment with no API key available and therefore recorded no live Gemini calls. This statement applies only to that export: an earlier executed notebook did run Gemini successfully, as documented in [the separate live-Gemini experiment record](docs/live-gemini-development-test.md). This README does not claim a fresh independent Colab reproduction. The earlier modular implementation is preserved under `ver1/`; it is not the source of the Ver2 notebook-pilot figures.

## Repository structure

```text
.
├── docs/
│   ├── audit-and-scope.md
│   ├── live-gemini-development-test.md
│   ├── figures/pilot-outcomes.svg
│   └── ver2-pilot-report.md
├── notebooks/
│   ├── SocialNavR1_Final.ipynb
│   └── archive/
│       └── SocialNavR1_live_gemini_exploratory.ipynb
├── results/
│   └── notebook_pilot/
│       ├── README.md
│       ├── RUN_METADATA.md
│       ├── benchmark_5seed.csv
│       ├── episodes_5seed.csv
│       └── h3_ablation_5seed.csv
├── results/live_gemini_exploratory/
│   └── benchmark_api_usage_5seed.csv
├── ver1/                 # preserved earlier modular implementation
└── README.md
```

## References

1. Jun Liu, Pu Zhao, Zhenglun Kong, Xuan Shen, Peiyan Dong, Fan Yang, Lin Cui, Hao Tang, Geng Yuan, Wei Niu, Wenbin Zhang, Xue Lin, Gaowen Liu, Yanzhi Wang, and Dong Huang. 2026. **When Should a Robot Think? Resource-Aware Reasoning via Reinforcement Learning for Embodied Robotic Decision-Making.** arXiv:2603.16673. [arXiv](https://arxiv.org/abs/2603.16673).
2. Edison Jair Bejarano Sepulveda, Valerio Bo, Alberto Sanfeliu, and Anais Garrell. 2026. **Perception–Awareness–Decision: Socially-Aware Robot Navigation and Interaction.** Companion Proceedings of the 21st ACM/IEEE International Conference on Human-Robot Interaction (HRI Companion '26), pp. 258–262. [DOI](https://doi.org/10.1145/3776734.3794394).
3. Ziyi Chen, Yingnan Guo, Zedong Chu, Minghua Luo, Yanfen Shen, Mingchao Sun, Junjun Hu, Shichao Xie, Kuan Yang, Pei Shi, Zhining Gu, Lu Liu, Honglin Han, Xiaolong Wu, Mu Xu, and Yu Zhang. 2026. **SocialNav: Training Human-Inspired Foundation Model for Socially-Aware Embodied Navigation.** Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), pp. 28796–28806. [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2026/html/Chen_SocialNav_Training_Human-Inspired_Foundation_Model_for_Socially-Aware_Embodied_Navigation_CVPR_2026_paper.html).
4. Yifu Yuan, Haiqin Cui, Yaoting Huang, Yibin Chen, Fei Ni, Zibin Dong, Pengyi Li, Yan Zheng, Hongyao Tang, and Jianye Hao. 2026. **Embodied-R1: Reinforced Embodied Reasoning for General Robotic Manipulation.** International Conference on Learning Representations (ICLR). [Project page](https://embodied-r1.github.io/).
5. Rohan Chandra, Zayne Sprague, and Joydeep Biswas. 2024. **SOCIALGYM 2.0: Simulator for Multi-Robot Learning and Navigation in Shared Human Spaces.** Proceedings of the AAAI Conference on Artificial Intelligence, 38(21), pp. 23778–23780. [DOI](https://doi.org/10.1609/aaai.v38i21.30562).
6. Abhijat Biswas, Allan Wang, Gustavo Silvera, Aaron Steinfeld, and Henny Admoni. 2022. **SocNavBench: A Grounded Simulation Testing Framework for Evaluating Social Navigation.** ACM Transactions on Human-Robot Interaction, 11(3), Article 26, pp. 1–24. [DOI](https://doi.org/10.1145/3476413).

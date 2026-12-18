# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

This project explores how a socially aware mobile robot should decide **how much reasoning to use, which capabilities to involve, and when to involve them** as human behaviour, social context, mission requirements, and available resources change.

## 1. The problem

Human behaviour, social context, and mission requirements can change while a robot is navigating. More reasoning may help with a difficult decision, but it also takes time and computational resources.

A robot therefore needs to do more than choose between moving reactively and calling a large reasoning model. It needs to decide how control and reasoning capabilities should be used as the situation changes, while keeping safety constraints and the mission in view.

**Research question**

> Under changing human behaviour and mission demands, how does allocating reasoning effort affect safety, social compliance, mission progress, and inference cost in mobile-robot navigation?

This is the broader research question. The current Ver2 pilot tests selected parts of it in a synthetic 2D environment. It measures abstract reasoning-budget use in its main benchmark; it does not establish real-world safety, human-judged social appropriateness, or actual inference cost.

For the experiment findings and links to the underlying data, see the [Results overview](results/README.md). The [Evidence Audit and Scope](docs/audit-and-scope.md) explains what is and is not established, and the [Ver2 Pilot Report](docs/ver2-pilot-report.md) gives the full experimental details.

**Current status:** research prototype; synthetic 2D pilot; five paired seeds; no evaluation in an external social-navigation benchmark or on a physical robot.

## 2. How the research idea developed

The project draws on research in resource-aware reasoning, socially aware navigation, and embodied reasoning:

- **RARRL — resource-aware reasoning:** studies how an embodied agent can choose reasoning roles and allocate a computational budget. It motivates the question of when and how much an agent should reason.
- **PAD — socially aware navigation and interaction:** connects perception, social context, mission objectives, safety, and interaction. It shows why navigation around people involves more than geometric obstacle avoidance.
- **SocialNav:** brings high-level social-norm reasoning together with low-level trajectory generation.
- **Embodied-R1:** explores spatial reasoning and grounding for embodied tasks, particularly robotic manipulation. It is related to the broader interest in embodied reasoning, although its task differs from social navigation.
- **SocialGym 2.0 and SocNavBench:** provide established directions to consider for social-navigation evaluation. Neither has been used in the current pilot.

Reading these directions together led to the central question: **how should a robot allocate reasoning and control capabilities when human behaviour, social context, mission demands, and available resources change?**

These works inform the research direction; they do not establish the novelty of the proposed combination.

Across these lines of work, a shared tension stands out: social navigation needs context-sensitive reasoning, but costly reasoning should not be invoked automatically. This led to the question of how a robot can combine fast control, social-context information, planning, and higher-level reasoning as the situation changes.

## 3. Proposed framework

The proposed approach is a **hybrid neuro-symbolic, multi-regime architecture** that coordinates control, social-context estimation, planning, and deliberation. R0–R4 describe capabilities that can be combined and used at different rates. They are not five mutually exclusive states in a fixed sequence.

| Capability | Intended role |
|---|---|
| **R0 — Reflexive navigation and control** | Maintains fast, goal-directed movement. |
| **R1 — Safety and social constraints** | Checks candidate actions against defined physical-safety and social limits. It is intended to remain active as an independent safety layer. |
| **R2 — Social-context and intent estimation** | Uses trajectories and social cues to estimate human behaviour under uncertainty. |
| **R3 — Local planning and counterfactual evaluation** | Compares candidate paths, detours, and subgoals when reactive control is not enough. |
| **R4 — Deliberative reasoning** | Handles situations that need higher-level reasoning, such as ambiguous instructions or complex interactions. |

The orchestrator uses mission state, human behaviour and social context, safety conditions, uncertainty, history, and remaining resources to decide which capabilities should contribute to a decision. More than one capability can be active at a time.

> **Use only as much reasoning as the situation warrants, while keeping safety in control.**

Learning from demonstrations and observed behaviour remains part of the broader research direction. The current prototype implements only selected parts of the proposed framework.

## 4. Ver2 implementation and pilot

Ver2 puts selected parts of the framework into a seeded synthetic 2D navigation environment. The notebook includes reflexive control, risk estimation, social-context estimation, local path planning, symbolic social rules, case retrieval, a proposal critic, an adaptive orchestrator, and an optional Gemini-backed R4 component.

The main pilot compares five policies across four scenarios and five paired seeds (42–46), for **100 episodes**. A separate **40-episode R1 shield ablation** was also run.

The Ver2 evaluation question is:

> In this synthetic 2D testbed, how does adaptive multi-regime orchestration compare with the implemented baselines on task performance, simulated safety/social measures, and abstract reasoning-budget use?

### What the pilot shows

- All five policies reached the goal without collision in the nominal and intent-shift scenarios.
- B3, the budget-capped full-reasoning policy, had a mean success rate of 0.80 in the instruction/norm-change and resource-shock scenarios. The other policies had 1.00.
- Compared with the reactive baseline, the adaptive policy recorded fewer social-violation steps and greater minimum clearance in all four scenarios.
- The adaptive policy was not best on every measure: in the nominal scenario, B1 and B2 each recorded 0.6 social-violation steps per episode, compared with 1.4 for the adaptive policy.
- In the two-scenario R1 ablation, disabling the shield was associated with collisions for the reactive baseline. The adaptive policy's success and collision results did not change between shield settings in those scenarios.

Five seeds provide descriptive evidence only. The human paths are scripted and do not react to the robot. Social-clearance measurements are simulated proxies, not human evaluations. The full results and limitations are in the [Results overview](results/README.md) and [pilot report](docs/ver2-pilot-report.md).

### Hypothesis status

- **H1 — Adaptation:** inconclusive; the social-clearance results are encouraging in this testbed, but the scripted scenarios and ceiling-level success limit what they establish.
- **H2 — Resource trade-off:** partial evidence from an earlier live-Gemini experiment, but not established because that experiment did not include a matched always-deliberative live-R4 baseline.
- **H3 — Safety layer:** preliminary and narrow; the ablation shows a clear effect for the reactive baseline, but little change in the adaptive policy.

The repository keeps the earlier live-Gemini experiment separate from the later five-policy pilot. The [Results overview](results/README.md) presents both without combining their results.

## 5. Further investigation

Further work can test the system in an established social-navigation environment, check the social-context learner on human-collected trajectories, and measure actual inference time and token use under matched conditions. Human assessment would be needed to evaluate whether the robot's behaviour is socially appropriate; physical-robot testing would be a later step.

## 6. Repository structure

- **docs/** — evidence audit, detailed report, and figures.
- **notebooks/** — the later five-policy pilot notebook and the earlier executed live-Gemini notebook.
- **results/** — the results overview, exported benchmark data, and API-use summary.
- **ver1/** — the preserved earlier modular implementation.

## References

1. Jun Liu, Pu Zhao, Zhenglun Kong, Xuan Shen, Peiyan Dong, Fan Yang, Lin Cui, Hao Tang, Geng Yuan, Wei Niu, Wenbin Zhang, Xue Lin, Gaowen Liu, Yanzhi Wang, and Dong Huang. 2026. **When Should a Robot Think? Resource-Aware Reasoning via Reinforcement Learning for Embodied Robotic Decision-Making.** [arXiv](https://arxiv.org/abs/2603.16673).
2. Edison Jair Bejarano Sepulveda, Valerio Bo, Alberto Sanfeliu, and Anais Garrell. 2026. **Perception–Awareness–Decision: Socially-Aware Robot Navigation and Interaction.** [DOI](https://doi.org/10.1145/3776734.3794394).
3. Ziyi Chen, Yingnan Guo, Zedong Chu, Minghua Luo, Yanfen Shen, Mingchao Sun, Junjun Hu, Shichao Xie, Kuan Yang, Pei Shi, Zhining Gu, Lu Liu, Honglin Han, Xiaolong Wu, Mu Xu, and Yu Zhang. 2026. **SocialNav: Training Human-Inspired Foundation Model for Socially-Aware Embodied Navigation.** [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2026/html/Chen_SocialNav_Training_Human-Inspired_Foundation_Model_for_Socially-Aware_Embodied_Navigation_CVPR_2026_paper.html).
4. Yifu Yuan, Haiqin Cui, Yaoting Huang, Yibin Chen, Fei Ni, Zibin Dong, Pengyi Li, Yan Zheng, Hongyao Tang, and Jianye Hao. 2026. **Embodied-R1: Reinforced Embodied Reasoning for General Robotic Manipulation.** [Project page](https://embodied-r1.github.io/).
5. Rohan Chandra, Zayne Sprague, and Joydeep Biswas. 2024. **SOCIALGYM 2.0: Simulator for Multi-Robot Learning and Navigation in Shared Human Spaces.** [DOI](https://doi.org/10.1609/aaai.v38i21.30562).
6. Abhijat Biswas, Allan Wang, Gustavo Silvera, Aaron Steinfeld, and Henny Admoni. 2022. **SocNavBench: A Grounded Simulation Testing Framework for Evaluating Social Navigation.** [DOI](https://doi.org/10.1145/3476413).

# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

This project investigates how a socially aware mobile robot should allocate reasoning and control capabilities as human behaviour, social context, mission requirements, and available resources change.

The work began as a broader research idea about coordinating social navigation, reasoning, control, and limited computational resources. A small synthetic simulation study was later developed to test selected parts of that idea.

> **Reproducing the results shown here:** The headline findings below come from the **Ver2 notebook pilot**, not the default repository quickstart. To reproduce them, start with the [Ver2 pilot report](docs/ver2-pilot-report.md) and its [pinned notebook](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/78480a8bef8454472271b1710d52e48cba6b8da9/notebooks/SocialNavR1_Final.ipynb). The quickstart later in this README runs the **Ver1 baseline** and does not reproduce the Ver2 results.

## Research question

> Under changing human behavior and mission demands, how does allocating reasoning effort affect safety, social compliance, mission progress, and inference cost in mobile-robot navigation?

This is the umbrella research direction. The Ver2 pilot evaluates a narrower question in a synthetic 2D testbed; it does not establish real-world safety, human-judged social appropriateness, or actual foundation-model inference cost.

**Project versions:** `main` contains the original modular implementation and serves as the Ver1 baseline; the `ver1` branch preserves that baseline as a named version. The `ver2-notebook` branch contains the later notebook-led prototype. The detailed [Ver2 pilot report](docs/ver2-pilot-report.md), [Ver2 branch](https://github.com/AYE5HA/Symbolic-Multi-Regime/tree/ver2-notebook), and [pinned notebook](https://github.com/AYE5HA/Symbolic-Multi-Regime/blob/78480a8bef8454472271b1710d52e48cba6b8da9/notebooks/SocialNavR1_Final.ipynb) are linked separately.

## Research context

The project draws on several related directions:

- **RARRL — resource-aware reasoning:** studies high-level orchestration of reasoning roles and computational budgets in embodied agents. It motivates the broader question of when and how much an agent should reason.
- **PAD — socially aware navigation and interaction:** combines perception, social context and linguistic intent to inform safe replanning or context-appropriate verbal interaction.
- **SocialNav:** connects high-level social-norm reasoning with low-level socially compliant trajectory generation.
- **Embodied-R1:** explores grounded embodied reasoning for robotic manipulation, using pointing as an intermediate representation between vision-language understanding and lower-level action.

These works motivate the research direction; they do not establish the novelty of this project by themselves. The intended contribution is to investigate their combination as a resource-aware, safety-constrained, multi-regime reasoning and control framework for social navigation.

## Proposed framework

The proposed approach is a **hybrid neuro-symbolic, multi-regime architecture**. R0–R4 describe capabilities that can be composed at different rates and with different decision authority; they are not mutually exclusive states in a rigid sequence.

| Capability | Intended role |
|---|---|
| **R0 — Reflexive navigation and control** | Fast, goal-directed movement. |
| **R1 — Symbolic safety and social constraints** | Checks candidate actions against explicit physical-safety and social constraints; intended as an always-on layer. |
| **R2 — Social-context and intent estimation** | Uses observed trajectories and social cues to estimate human behaviour under uncertainty. |
| **R3 — Local planning and counterfactual evaluation** | Evaluates candidate trajectories, detours and subgoals when reactive control is insufficient. |
| **R4 — Deliberative reasoning** | Handles semantic ambiguity, complex instruction changes and multi-party interaction. |

The proposed orchestrator uses mission state, human behaviour and social context, safety conditions, uncertainty, history, and remaining resources to decide which capabilities should contribute. The design allows multiple capabilities to remain active together. Learning from demonstrations and observed behaviour remains part of the broader research direction.

## Ver2 pilot: headline findings

The Ver2 evaluation question is:

> In this synthetic 2D testbed, how does adaptive multi-regime orchestration compare with the implemented baselines on task performance, simulated safety/social proxies, and abstract reasoning-budget use?

The pilot compares five policies across four scenarios with five paired seeds (42–46), for 100 main-benchmark episodes. A separate 40-episode R1 shield ablation was also run.

**Baseline note:** B2 is a project-defined heuristic for act-versus-think allocation. It is inspired by the broader reasoning-allocation problem studied by RARRL, but it is not a reproduction of RARRL's learned orchestration policy.

In this pilot:

- All five policies reached the goal without collision in the nominal and intent-shift scenarios.
- B3, the budget-capped full reasoning-stack comparator, had a mean success rate of 0.80 in instruction/norm-change and resource-shock; the other policies had 1.00.
- Adaptive recorded fewer social-violation steps and higher mean minimum clearance than the reactive baseline in all four scenarios.
- The R1 ablation showed collisions for the reactive baseline when the shield was disabled in the two tested scenarios. This small ablation is not a safety guarantee and does not show that the adaptive policy can replace an independent shield.

The pilot uses a synthetic 2D environment and synthetic R2 demonstration examples. Five seeds provide descriptive evidence only. Social-clearance measurements are simulated proxies, not human evaluations. Full tables, B3 episode-level failure details, API accounting, metric definitions and pinned provenance are in the [Ver2 pilot report](docs/ver2-pilot-report.md).

## Limitations and next steps

The current prototype does not yet validate R2 on human-collected pedestrian data, transfer to an established external social-navigation benchmark, or assess social appropriateness with human participants. The committed pilot also does not provide a live Gemini inference-cost comparison. Gemini was used during development across multiple Colab notebook iterations; the specific committed 100-episode export records no live API calls, API failures or reported tokens. These are distinct facts, not a project-wide claim that the API was never used.

The next steps are:
1. Validate R2 on labelled human trajectories, with held-out participants, episodes or maps.
2. Test the system in an established social-navigation benchmark.
3. Run matched experiments that measure live API attempts, successful responses, failures, tokens and wall-clock latency separately from abstract budget units.
4. Stress-test delayed or unavailable reasoning and examine whether safety checks continue to work.
5. Assess social appropriateness with people before moving towards physical-robot testing.

## Quickstart: main / Ver1 baseline

Install dependencies and run the original repository implementation:

```bash
python -m pip install -r requirements.txt
python experiments/run_benchmark.py
python experiments/plot_results.py
```

The main-branch runner compares four policies (B0, B1, B2 and adaptive multi-regime). It is the Ver1 baseline and does not reproduce the five-policy Ver2 notebook pilot. See the [Ver2 pilot report](docs/ver2-pilot-report.md) for the pinned notebook reproduction steps.

## Main-branch repository structure

```text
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
```

## References

1. Jun Liu, Pu Zhao, Zhenglun Kong, Xuan Shen, Peiyan Dong, Fan Yang, Lin Cui, Hao Tang, Geng Yuan, Wei Niu, Wenbin Zhang, Xue Lin, Gaowen Liu, Yanzhi Wang, and Dong Huang. 2026. **When Should a Robot Think? Resource-Aware Reasoning via Reinforcement Learning for Embodied Robotic Decision-Making.** arXiv:2603.16673. [arXiv](https://arxiv.org/abs/2603.16673).
2. Edison Jair Bejarano Sepulveda, Valerio Bo, Alberto Sanfeliu, and Anais Garrell. 2026. **Perception–Awareness–Decision: Socially-Aware Robot Navigation and Interaction.** Companion Proceedings of the 21st ACM/IEEE International Conference on Human-Robot Interaction (HRI Companion '26), pp. 258–262. [DOI](https://doi.org/10.1145/3776734.3794394).
3. Ziyi Chen, Yingnan Guo, Zedong Chu, Minghua Luo, Yanfen Shen, Mingchao Sun, Junjun Hu, Shichao Xie, Kuan Yang, Pei Shi, Zhining Gu, Lu Liu, Honglin Han, Xiaolong Wu, Mu Xu, and Yu Zhang. 2026. **SocialNav: Training Human-Inspired Foundation Model for Socially-Aware Embodied Navigation.** Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), pp. 28796–28806. [CVF Open Access](https://openaccess.thecvf.com/content/CVPR2026/html/Chen_SocialNav_Training_Human-Inspired_Foundation_Model_for_Socially-Aware_Embodied_Navigation_CVPR_2026_paper.html).
4. Yifu Yuan, Haiqin Cui, Yibiin Chen, Yaoting Huang, Fei Ni, Zibin Dong, Pengyi Li, Yan Zheng, Hongyao Tang, and Jianye Hao. 2026. **Embodied-R1: Reinforced Embodied Reasoning for General Robotic Manipulation.** International Conference on Learning Representations (ICLR). [Project page](https://embodied-r1.github.io/).
5. Rohan Chandra, Zayne Sprague, and Joydeep Biswas. 2024. **SOCIALGYM 2.0: Simulator for Multi-Robot Learning and Navigation in Shared Human Spaces.** Proceedings of the AAAI Conference on Artificial Intelligence, 38(21), pp. 23778–23780. [DOI](https://doi.org/10.1609/aaai.v38i21.30562).
6. Abhijat Biswas, Allan Wang, Gustavo Silvera, Aaron Steinfeld, and Henny Admoni. 2022. **SocNavBench: A Grounded Simulation Testing Framework for Evaluating Social Navigation.** ACM Transactions on Human-Robot Interaction, 11(3), Article 26, pp. 1–24. [DOI](https://doi.org/10.1145/3476413).

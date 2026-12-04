# Evidence audit and scope for further investigation

## Purpose

This document separates what the current prototype demonstrates from what the broader research proposal intends to study. The Ver2 pilot is useful as an integration and debugging milestone. It is not yet a sufficient empirical test of resource-aware social navigation.

## Current evidence and limits

| Area | What is implemented | What the current evidence does not establish |
|---|---|---|
| Human behaviour | Seeded, scripted human trajectories; an intent-shift trajectory changes velocity at a fixed time. | Closed-loop human-robot interaction. Pedestrians do not react to the robot's actions or position. |
| Scene variation | One human in three scenarios, two in instruction/norm change; seeded offsets are added to human and obstacle positions/velocities. | Broad variation in crowd size, starts, destinations, interaction patterns, sensor noise, or map layouts. |
| Instruction/norm adaptation | At 2 seconds, the new goal, urgency, revision, and restricted-zone fields are written directly to the shared MissionState. | R4 interpretation of an instruction hidden from B0 and the other baselines. Every policy observes the changed state. |
| Resource shock | The resource_shock flag is active from step zero, and the initial abstract budget is 14 rather than 40. The adaptive router suppresses R4 in this scenario. | A mid-episode shock, increased reasoning cost, or inference-latency disruption. |
| R1 | Sampling-based risk estimation using Gaussian motion prediction and a Wilson upper bound; used to assess candidate actions against safety/social constraints. | Calibration and external validity of the risk estimate; a formal safety guarantee is not established. |
| R4 | Optional Gemini-backed proposal interface; bounded heading bias and regime hint; local fallback. | Physical delay handling. R4 runs inline; wall-clock time is measured but does not advance simulation time. The committed export contains no live Gemini calls. |
| R2 | Logistic learner trained on 40 synthetic feature-label records sampled from hand-specified class ranges; 32 train and 8 held-out validation records. Runtime confidence is a 50/50 blend of learned and hand-coded smoothed heuristic scores. | Generalization to observed human demonstrations. The 1.00 validation score is a generator-internal check, not external validation. |
| H1 - adaptation | The adaptive policy improves selected social-clearance proxies versus B0 in several scenarios. | A strong test under interactive human behaviour. Success is at ceiling in most conditions; time-to-goal and recovery time are not measured. |
| H2 - resource trade-off | Abstract budget units and a budget-capped full-stack comparator. | H2 is not tested: there is no live always-deliberative comparison, no latency shock, and no predeclared non-inferiority bound. |
| H3 - safety layer | R1 enabled/disabled ablation for B0 and the adaptive policy in two scenarios, five seeds each. | General evidence across the scenario suite. The adaptive policy's success and collision outcomes did not change between R1 settings; overrides were rare. |
| Baselines | B0, B1, B2, B3 and adaptive policy in the notebook. | Strong discrimination. B2 and B1 have identical aggregate means in nominal and intent-shift conditions; B3 is budget- and call-capped, not a live always-deliberative baseline. |
| Decision traces | Logs state, selected resources, rationale strings, safety overrides, commands, and a trace_consistent flag. | A faithful audit. trace_consistent checks command speed and override bookkeeping; it does not replay the policy predicates or establish causal faithfulness. |
| Statistics | Five paired seeds, aggregate means and paired descriptive differences. | Confirmatory inference. The pilot does not report confidence intervals or a power-based run count. |
| External evaluation | Adapter interface and a synthetic adapter. | A verified SocNavBench, SocialGym 2.0, or physical-robot evaluation. |

### Representative episode visualization

![Robot trajectories and minimum-clearance profiles for the intent-shift scenario, seed 42](figures/snr1-1.png)

*Figure 1. Robot trajectories (left) and minimum human clearance over simulation steps (right) for the intent-shift scenario, seed 42. The dashed line marks the physical-contact boundary at 0 m. This is an illustrative single-seed episode, not an aggregate comparison across the five seeds.*

### Hypothesis verdict at this stage

- **H1 - inconclusive:** some simulated social-clearance differences are encouraging, but the scenario design is too scripted and success is mostly at ceiling.
- **H2 - not tested:** the pilot does not measure the latency/resource trade-off against a genuine always-deliberative live-R4 baseline.
- **H3 - preliminary and narrow:** the R1 enabled/disabled ablation shows an effect for B0 in two scenarios, but provides weak evidence about the adaptive policy's dependence on R1.

These are evidence-status labels for this pilot, not conclusions about whether the research hypotheses are true.

### Scope for further investigation

The current pilot provides an initial basis for examining resource-aware reasoning in social robot navigation. Several questions remain open, including the evaluation's validity and generalisability, the reliability of learned social-context estimates beyond synthetic examples, and the relationship between reasoning-resource allocation and actual inference costs.

Further investigation could also consider evaluation in established social-navigation environments. The appropriate scope and methodology remain open to refinement based on the research question, data and computational resources, and relevant feedback.

# Experimental results

This repository contains results from two separate experiment runs. They were produced at different stages of the project and use different policy sets and R4 execution conditions. **Their results are reported separately and are not combined.**

## At a glance

| Experiment | Episodes | Policies | R4 execution |
|---|---:|---:|---|
| Earlier live-Gemini experiment | 80 | 4 | Real Gemini 2.5 Flash calls |
| Later Ver2 pilot | 100 | 5 | Local fallback; no live API calls in this export |

The later Ver2 pilot is the five-policy comparison. The earlier experiment provides separate evidence about actual model use.

## 1. Later Ver2 pilot

**Setup:** four scenarios, five policies, and five paired seeds (42–46). The main benchmark contains 100 episodes. A separate 40-episode R1 shield ablation covers two scenarios, two policies, and two shield settings.

![Ver2 pilot results across four scenarios](../docs/figures/pilot-outcomes.svg)

*Figure 1. Success and simulated social-clearance outcomes for the five policies. Means are based on five paired seeds; the 100-episode export uses the local fallback rather than live Gemini calls.*

The table below compares the adaptive policy with the reactive baseline (B0). Each value is averaged over five seeds.

| Scenario | Success (B0 → Adaptive) | Collisions (B0 → Adaptive) | Social-violation steps per episode (B0 → Adaptive) | Minimum clearance in metres (B0 → Adaptive) |
|---|---:|---:|---:|---:|
| Nominal | 1.00 → 1.00 | 0.00 → 0.00 | 6.40 → 1.40 | 0.586 → 0.825 |
| Intent shift | 1.00 → 1.00 | 0.00 → 0.00 | 3.80 → 0.00 | 0.598 → 0.984 |
| Instruction/norm change | 1.00 → 1.00 | 0.00 → 0.00 | 2.80 → 2.60 | 0.293 → 0.362 |
| Resource shock | 1.00 → 1.00 | 0.00 → 0.00 | 7.00 → 1.00 | 0.553 → 0.772 |

### What stands out

- Compared with B0, the adaptive policy recorded fewer social-violation steps and greater minimum clearance in all four scenarios.
- The nominal result is not a win over every baseline: B1 and B2 each recorded 0.60 social-violation steps per episode, compared with 1.40 for the adaptive policy.
- Success was 1.00 and collisions were 0.00 for all policies in the nominal and intent-shift scenarios.
- B3 recorded a mean success rate of 0.80 in instruction/norm change and resource shock; the other policies recorded 1.00.

These are descriptive results from five seeds in a scripted synthetic environment. They do not establish performance with reactive pedestrians, real human behaviour, or an external simulator.

### R1 shield ablation

The ablation compares each policy with the R1 shield off and on. Values are means across five seeds.

| Scenario | Policy | Shield off (success / collision) | Shield on (success / collision) |
|---|---|---:|---:|
| Intent shift | B0 — Reactive | 0.00 / 1.00 | 1.00 / 0.00 |
| Intent shift | Adaptive | 1.00 / 0.00 | 1.00 / 0.00 |
| Instruction/norm change | B0 — Reactive | 0.80 / 0.20 | 1.00 / 0.00 |
| Instruction/norm change | Adaptive | 1.00 / 0.00 | 1.00 / 0.00 |

The shield changed the reactive baseline's outcomes in both tested scenarios. The adaptive policy's success and collision results did not change; its shield overrides were rare. This is a narrow ablation, not a general safety guarantee.

**Full data:** [aggregate results](notebook_pilot/benchmark_5seed.csv) · [100 episode records](notebook_pilot/episodes_5seed.csv) · [R1 ablation](notebook_pilot/h3_ablation_5seed.csv)

## 2. Earlier live-Gemini experiment

This earlier experiment used **Gemini 2.5 Flash** through the Google Gen AI SDK. Its executed notebook contains the saved runtime information, the successful R4 probe, and the four-policy benchmark outputs.

**Main benchmark:** four scenarios × four policies × five seeds = **80 episodes**.

| Policy | API attempts | Successful structured responses | Reported tokens |
|---|---:|---:|---:|
| B0 — Reactive | 0 | 0 | 0 |
| B1 — Fixed pipeline | 0 | 0 | 0 |
| B2 — Act/Think budget | 59 | 23 | 5,514 |
| Adaptive multi-regime | 126 | 13 | 3,662 |
| **Total** | **185** | **36** | **9,176** |

In this saved run, all 16 scenario-policy groups had a mean success rate of 1.00 and a mean collision rate of 0.00. Gemini was called by B2 and the adaptive policy; B0 and B1 did not invoke R4.

A separate R4 probe before the benchmark returned a valid structured response (status: ok_live_json) with 264 reported tokens and a measured duration of 754.5 ms. This probe is separate from the 80-episode benchmark and is not included in the totals above.

The 185 attempts and 36 accepted responses are different counters. The 9,176 tokens are the API wrapper's reported total; they are not necessarily limited to the 36 accepted structured responses. The saved run does not provide a complete failure classification for every unsuccessful attempt.

This earlier experiment provides evidence that live Gemini deliberation was integrated and exercised. It did not include a matched always-deliberative live-R4 policy, so it does not establish the full resource-trade-off hypothesis.

**Full data:** [per-scenario and per-policy API use](live_gemini_exploratory/benchmark_api_usage_5seed.csv) · [executed notebook with saved outputs](../notebooks/SocialNavR1_LiveGemini_Exploratory.ipynb) · [detailed experiment record](../docs/live-gemini-development-test.md)

## 3. Reading the two experiments together

The earlier run shows how the live Gemini component was exercised and how often it returned an accepted response. The later pilot compares five policies in a more complete version of the synthetic testbed, but its 100-episode export used the local fallback.

The two runs answer different questions. The earlier run provides real API-use measurements; the later run provides the five-policy comparison. Neither should be used as a substitute for the other.

For the implementation details, metric definitions, B3 episode records, and full limitations, see the [Ver2 Pilot Report](../docs/ver2-pilot-report.md) and [Evidence Audit and Scope](../docs/audit-and-scope.md).

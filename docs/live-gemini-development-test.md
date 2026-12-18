# Earlier live-Gemini development experiment

This page records a live-model experiment from an earlier notebook iteration. It is separate from the later five-policy benchmark committed as the canonical Ver2 pilot. The two result sets are not combined.

**Executed notebook:** [`SocialNavR1_live_gemini_exploratory.ipynb`](../notebooks/archive/SocialNavR1_live_gemini_exploratory.ipynb), retained with its seven executed cells and saved Colab outputs. The original shared file's SHA-256 was `b3453ea7e8112822de11dd54575f40de751148cf036b1f4c4a7c6b6a78738749`.

## Executed notebook and model

The notebook used **Gemini 2.5 Flash** through the Google Gen AI Python SDK. Its saved runtime metadata reports `api_key_present: True`, `genai_status: ready`, and `r4_model: gemini-2.5-flash` in a Python 3.13.18 Colab Linux runtime.

The R4 provider calls `models.generate_content`, validates the structured response with the `R4DeliberationOutput` Pydantic schema, and returns a bounded steering adjustment and regime hint to the navigation code.

## Saved live-probe result

Before the benchmark, the notebook records this R4 probe:

- `api_used=True`
- `status=ok_live_json`
- `hint=R3`
- `tokens=264`
- `ms=754.5`
- Model-reported confidence: `0.85`

The saved output also contains the returned rationale. This was a successful structured Gemini response, not a mock-provider test. The probe is separate from the benchmark counters below.

## Earlier four-policy benchmark

The executed notebook then reports a main benchmark with four scenarios, four policies and five seeds: **80 episodes**. The saved aggregate output records:

| Measure | Recorded total |
|---|---:|
| Gemini API request attempts | **185** |
| Successful structured Gemini responses | **36** |
| Reported tokens recorded by the API wrapper | **9,176** |

The attempts and successful responses are different counters. The earlier implementation increments its API-call counter before sending a request, while its success counter increments only after the response is parsed and accepted. The token counter is updated as soon as response usage metadata is available, before structured-output validation; therefore, 9,176 is the wrapper-recorded token total and should not be interpreted as tokens from only the 36 accepted responses. The implementation does not preserve a full failure taxonomy, so the 149 attempts that did not become successful structured responses should not all be labelled API failures.

The per-scenario and per-policy counters are transcribed from the saved benchmark output in [`benchmark_api_usage_5seed.csv`](../results/live_gemini_exploratory/benchmark_api_usage_5seed.csv). Live calls occurred in B2 and the adaptive policy; B0 and B1 did not invoke R4 in this run.

The notebook also contains a saved adaptive-policy trace for the instruction/norm-change scenario. It records three `ok_live_json` statuses and nine `capped_per_episode` statuses. Those three successful responses are already included in the benchmark totals; they must not be added again.

A separate 40-episode R1 ablation is present in that notebook, but its exported summary does not retain the R4 attempt/success/token counters. The 185 / 36 / 9,176 figures therefore describe the 80-episode main benchmark only, not a project-wide cumulative total.

## What this says about H2

The earlier benchmark is **partial experimental evidence for H2**: it exercised selective live-R4 use and recorded API attempts, successful structured responses, reported token consumption, step latency and episode runtime across paired scenario/policy cells. It is not a complete test of the H2 hypothesis.

The H2 comparison called for a genuinely always-deliberative live-R4 condition against a matched resource-aware B2 condition. This earlier run did not include that always-live baseline. It therefore cannot establish whether adaptive resource allocation reduces actual model-inference cost while preserving task and safety outcomes relative to always-deliberative live reasoning.

## How this differs from the later canonical pilot

The later five-policy, five-seed Ver2 benchmark committed under `results/notebook_pilot/` is a different run from a later notebook iteration. Its 100-episode export records 316 R4 deliberation invocations but zero live API attempts, zero successful live responses and zero reported tokens. R4 used the local fallback in that run.

That later zero is valid for that specific export. It does **not** mean Gemini was never used in the project. An intermediate `SocialNavR1_ResearchUpgrade.ipynb` also explicitly disables live API calls during its matched batch benchmark; its archived copy has no saved execution outputs.

The earlier live experiment establishes that the Gemini integration was exercised and returned structured responses. It does not establish that live Gemini improved navigation outcomes or provide the full always-deliberative comparison specified by H2. The later canonical pilot's aggregate results remain fallback-only.

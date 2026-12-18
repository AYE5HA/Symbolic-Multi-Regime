# Earlier live-Gemini development experiment

This page records a live-model experiment from an earlier notebook iteration. It is separate from the later five-policy benchmark committed as the canonical Ver2 pilot. The two result sets are not combined.

## Executed notebook and model

The evidence comes from the saved execution outputs in the earlier seven-cell notebook, `SocialNavR1.ipynb` (SHA-256: `b3453ea7e8112822de11dd54575f40de751148cf036b1f4c4a7c6b6a78738749`). It used **Gemini 2.5 Flash** through the Google Gen AI Python SDK.

The notebook's saved runtime metadata reports:

- `api_key_present: True`
- `genai_status: ready`
- `r4_model: gemini-2.5-flash`
- Python 3.13.18 in a Colab Linux runtime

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

The per-scenario and per-policy counters are transcribed from the saved benchmark output in [`benchmark_api_usage_5seed.csv`](../results/live_gemini_exploratory/benchmark_api_usage_5seed.csv). The live calls occurred in B2 and the adaptive policy; B0 and B1 did not invoke R4 in this run.

The notebook also contains a saved adaptive-policy trace for the instruction/norm-change scenario. It records three `ok_live_json` statuses and nine `capped_per_episode` statuses. Those three successful responses are already included in the benchmark totals; they must not be added again.

A separate 40-episode R1 ablation is present in that notebook, but its exported summary does not retain the R4 attempt/success/token counters. The 185 / 36 / 9,176 figures therefore describe the 80-episode main benchmark only, not a project-wide cumulative total.

## How this differs from the later canonical pilot

The later five-policy, five-seed Ver2 benchmark committed under `results/notebook_pilot/` is a different run from a later notebook iteration. Its 100-episode export records 316 R4 deliberation invocations but zero live API attempts, zero successful live responses and zero reported tokens. R4 used the local fallback in that run.

That later zero is valid for that specific export. It does **not** mean Gemini was never used in the project. An intermediate `SocialNavR1_ResearchUpgrade.ipynb` also explicitly disables live API calls during its matched batch benchmark; it has no saved execution outputs in the archived copy examined for this audit.

The earlier live experiment establishes that the Gemini integration was exercised and returned structured responses. It does not establish that live Gemini improved navigation outcomes, nor does it provide a controlled live-versus-fallback comparison under matched scenarios and conditions. The later canonical pilot's aggregate results remain fallback-only.


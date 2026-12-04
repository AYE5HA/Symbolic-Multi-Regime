# Notebook pilot run metadata

- **Code snapshot:** `78480a8bef8454472271b1710d52e48cba6b8da9` (notebook source and experiment configuration)
- **Notebook:** `notebooks/SocialNavR1_Final.ipynb`
- **Execution source:** notebook cells executed in order; repository runner not used for these exports
- **Date:** 2026-12-04
- **Python:** 3.13.5
- **Adapter:** `synthetic_social_2d_v2`
- **Main benchmark:** 100 episodes (4 scenarios × 5 policies × 5 seeds)
- **R1 shield ablation:** 40 episodes (2 scenarios × 2 policies × 2 shield settings × 5 seeds)
- **Seeds:** 42, 43, 44, 45, 46
- **R4 mode:** `live_if_configured`; no API key was available in the recorded run
- **Live Gemini API calls:** 0

The benchmark export contains episode-level records, per-scenario/policy aggregates, reasoning-resource activation counts, and paired adaptive-minus-reactive contrasts. The paired contrasts were calculated from the exported episode-level notebook records using matched seeds.

The notebook contains a default cap of one live R4 call per episode. Since no API key was available in this recorded run, the benchmark did not measure live Gemini response latency, token consumption, or inference cost. Local fallback computation remained active where R4 deliberation was requested.

A separate Colab run, not included in these committed pilot outputs, encountered a Gemini `ClientError` and then used the local fallback. Five seeds are descriptive pilot evidence, not confirmatory statistical evidence.

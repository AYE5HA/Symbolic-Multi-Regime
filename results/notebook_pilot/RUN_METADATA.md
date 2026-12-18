# Notebook pilot run metadata

- **Code snapshot:** `78480a8bef8454472271b1710d52e48cba6b8da9` (notebook source and experiment configuration)
- **Notebook:** `notebooks/SocialNavR1_Final.ipynb`
- **Execution source:** notebook cells executed in order; repository runner not used for these exports
- **Python:** 3.13.5
- **Adapter:** `synthetic_social_2d_v2`
- **Main benchmark:** 100 episodes (4 scenarios × 5 policies × 5 seeds)
- **R1 shield ablation:** 40 episodes (2 scenarios × 2 policies × 2 shield settings × 5 seeds)
- **Seeds:** 42, 43, 44, 45, 46

The benchmark export contains episode-level records, per-scenario/policy aggregates, reasoning-resource activation counts, and paired adaptive-minus-reactive contrasts. The paired contrasts were calculated from the exported episode-level notebook records using matched seeds.




## Separate earlier live-Gemini experiment

The metadata above describes only the canonical five-policy export. A separate earlier executed notebook ([`SocialNavR1_live_gemini_exploratory.ipynb`](../../notebooks/archive/SocialNavR1_live_gemini_exploratory.ipynb), Gemini 2.5 Flash) recorded a live R4 probe (`ok_live_json`, 264 tokens, 754.5 ms) and, in its four-policy, five-seed main benchmark (80 episodes), 185 API attempts, 36 successful structured responses and 9,176 reported tokens. See [the separate experiment record](../../docs/live-gemini-development-test.md) and [per-scenario API-usage summary](../live_gemini_exploratory/benchmark_api_usage_5seed.csv). These earlier counters are not part of the 100-episode exports described above.

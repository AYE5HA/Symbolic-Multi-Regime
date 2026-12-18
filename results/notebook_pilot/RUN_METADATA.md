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





The earlier live-Gemini experiment is a separate run and is not part of these exports. Its saved notebook and API-use results are linked from the [Results overview](../README.md).

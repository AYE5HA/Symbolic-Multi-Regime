# Ver2 — SocialNavR1 Notebook Prototype

Ver2 is the newer notebook-based empirical prototype. Its source of truth is `SocialNavR1_Final.ipynb`.

## Implementation boundary

The notebook implements selected elements of the broader resource-aware multi-regime social-navigation framework. It is a synthetic 2D simulation prototype, not a complete realization of the framework, an external simulator evaluation, or a physical-robot deployment.

The notebook includes R0 reflexive control, R1 symbolic candidate shielding, R2 social-context estimation and associated local reasoning resources, R3 multi-waypoint counterfactual planning, a reasoning portfolio/critic, adaptive orchestration, and an R4 provider interface configured for Gemini with a deterministic fallback. The exact active components, execution mode, and benchmark results must be read from the notebook and its saved run artifacts.

## Experiments

The notebook defines five policies (reactive, fixed pipeline, Act/Think budget-aware, full local reasoning stack, and adaptive multi-regime), four synthetic scenarios, a five-seed primary comparison, and a separate R1 shield ablation.

Do not assume a live Gemini call occurred merely because the provider interface exists. Distinguish deterministic fallback runs, mocked provider tests, and successful live API calls. Abstract reasoning-cost units are not measured compute.

## Files

- `SocialNavR1_Final.ipynb` — notebook source of truth.
- `configs/default_experiment.yaml` — Ver2 experiment manifest.
- `results/` — generated results from the notebook; only commit outputs actually exported by a run.
- `requirements.txt` — Ver2 notebook/runtime dependencies.

## Future work

External simulator integration, human-trajectory evaluation, calibration of risk estimates, larger paired experiments, human evaluation, learned orchestration, and a tested migration into modular source files remain future work unless separately completed and documented.

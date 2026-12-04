# Ver1 — Original Modular Implementation

This directory preserves the original modular repository implementation as Version 1.

## Contents

- `src/` — original modular source code.
- `experiments/run_benchmark.py` — original modular benchmark runner.
- `experiments/plot_results.py` — original modular plotting script.
- `configs/default_experiment.yaml` — Ver1 experiment configuration.
- `results/` — Ver1 result area.
- `requirements.txt` — Ver1 dependencies.

## Status and boundaries

Ver1 is retained as the original implementation snapshot. Its code is not represented as a port of the later SocialNavR1 notebook. In particular, notebook-specific R2 case retrieval, multi-waypoint R3 planning, reasoning portfolio/critic, adaptive routing details, and Gemini provider integration must not be attributed to Ver1 unless those features are independently present in its source.

The experiment runner and plotting script in this directory belong to Ver1. They do not generate Ver2 notebook results.

## Future work

- Add tests and document the exact behavior of the original modular implementation.
- Port selected Ver2 components only through deliberate, reviewable changes.
- Add parity tests before describing any port as equivalent to Ver2.

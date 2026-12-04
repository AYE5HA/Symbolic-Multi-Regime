# Resource-Aware Multi-Regime Reasoning for Social Robot Navigation

This repository preserves two implementation generations of the same research project.

## Versions

- **[Ver1 — Original modular prototype](ver1/README.md):** the original repository implementation, retained as its own version. Its `src/` and `experiments/` files are not overwritten by notebook code.
- **[Ver2 — Notebook prototype](ver2/README.md):** the newer self-contained `SocialNavR1_Final.ipynb` implementation and its experiment configuration/results. It is the current empirical prototype.

The versions are related, but they are not claimed to be behaviorally equivalent. Ver2 does not silently redefine Ver1, and Ver1 is not described as containing features that were only developed in the notebook.

## Research question

> Under changing human behavior and mission demands, how does allocating reasoning effort affect safety, social compliance, mission progress, and inference cost in mobile-robot navigation?

## Broader research approach

The proposed research direction is a hybrid neuro-symbolic, multi-regime architecture coordinating reflexive control, symbolic safety and social constraints, social-context estimation, local planning, and deliberative reasoning. The orchestrator allocates capabilities under changing mission conditions and resource constraints. The framework envisages learning from demonstrations and observed behavior while symbolic constraints govern safety and resource limits.

The R0–R4 labels describe capabilities, not mutually exclusive stages in a rigid sequence. This broader framework remains the research vision; neither implementation version should be treated as proof that every proposed capability or research hypothesis is complete.

## Versioning policy

1. Keep Ver1's source, experiment scripts, configuration, and dependencies inside `ver1/`.
2. Keep Ver2's notebook, notebook-specific configuration, dependencies, and generated empirical outputs inside `ver2/`.
3. Do not copy notebook features into Ver1 unless they are deliberately ported and tested.
4. Do not claim Ver1 and Ver2 produce equivalent results until matched tests demonstrate parity.
5. Mark planned work as future work rather than representing it as implemented.

See each version's README for implementation boundaries and experiment status.

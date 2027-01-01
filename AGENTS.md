# Agent instructions

- Work in English. Follow [scientific notebook standard](docs/NOTEBOOK_STANDARD.md), [development plan](DEV_PLAN.md) and [backlog](TODO.md).
- Read the relevant upstream public documentation and check current APIs before editing notebooks.
- One focused branch/PR per task; no worktrees or force pushes. Keep changes and issue links traceable. Strict linting and execution checks; no SRS.
- Do not implement production physics in notebook cells. Use public versioned Rust/C++/Python APIs with explicit backend selection.
- Distinguish mathematical model, simulated time series, empirical spectral estimators and uncertainty. Never fabricate data, plots, benchmarks or bibliography.
- Preserve private boundaries: no private classical inference, unpublished results, credentials, personal data or large raw datasets.
- Execute notebooks from a clean kernel and inspect every figure and numerical assertion before presenting results. Mark scientific qualification honestly.

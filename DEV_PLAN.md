# Development plan

## Phase 0 - Infrastructure and scientific contracts

- Establish executable notebook template and a clean Linux environment with exact dependency revisions, locks and native build profiles.
- Define qualification levels, parameter and run manifests, issue-to-result traceability and CI smoke execution.
- Implement spectral estimation notebook first: compare measured periodograms and Welch CSD from reproducibly generated time series with theoretical one-sided spectral models. Verify normalization and uncertainty.
- Plan full-scale profile; avoid training on unqualified input data.

## Phase 1 - Priority science

- Prioritise EMRI population/waveform qualification, unresolved SGWB and LISA projected separation.
- LISA: directional secondary noise, moving-arm TDI-1 and TDI-2, orbital response, null leakage, complex CSD and qualified component mixtures.
- ET: finite-arm response, calibrated instrument and environmental noise, triangular network/null diagnostics, independent stochastic realizations and separation.
- Public ML/DL experiments: baseline comparisons, independently grouped datasets, full CSD versus auto-only, held-out domain shifts, uncertainty calibration.

## Phase 2 - Extend and integrate

- DWD foregrounds and weighted Galactic/extragalactic catalogues; detector-independent models; phase-transition spectrum; public source injections.
- CATpyLISA recovery/fusion demonstration; native runtime, memory and reproducibility benchmarks; distributed jobs; desktop result interoperability.
- Cross-detector workflow comparison conditioned on compatible physical units and distinct observation models.
- Machine-readable result catalogue and publication-ready figure export with no unapproved publication material.

## Execution order and acceptance

See [TODO.md](TODO.md). Within each phase, dependencies are blockers only where implementation or qualification is genuinely absent. Reuse existing implemented APIs and documented validation evidence. One focused change per PR, no force push or worktrees. Never mark a notebook done until clean execution, assertions, output review and provenance complete.

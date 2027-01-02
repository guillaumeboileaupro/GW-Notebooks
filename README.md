# GW-Notebooks

Reproducible scientific notebooks for the Gravitational Waves ecosystem: LISA, Einstein Telescope, detector-independent physics, EMRIs, DWDs and machine learning.

**Status:** the pinned environment is available. The notebooks listed as *numerical fixture* in the [catalogue](TODO.md) run in CI; the others are planned. Nothing is physically qualified yet.

## Purpose

This is the public scientific demonstration and reproducibility layer, not a new physics library or a replacement for the independent Rust, C++ and Python interfaces. Each notebook should explain a scientific question in depth and run the actual packages at pinned versions, from inputs to interpretable, quantitatively verified results.

- [Notebooks](notebooks): GitHub shows them with their figures and outputs
- [Installation and execution](docs/EXECUTION.md)
- [Notebook catalogue and open work](TODO.md)
- [Architecture and data boundaries](ARCHITECTURE.md)
- [Development plan](DEV_PLAN.md)
- [Scientific notebook and evidence standard](docs/NOTEBOOK_STANDARD.md)
- [Notebook authoring instructions](skills/scientific-notebooks/SKILL.md)
- [Programme tracking issue](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/1)

## Scientific tracks

| Track | Planned coverage |
| --- | --- |
| Common foundations | Data contracts, spectral matrices, constants, numerical parity, profiling and HPC |
| EMRIs | Waveform and population qualification, unresolved SGWB, subtraction residuals and public ML/DL separation |
| DWDs | Galactic/extragalactic populations, weighted catalogues, foreground and orbital modulation |
| LISA | Directional TM/OMS noise, moving-arm TDI-1/TDI-2, sky response, injections, SGWB, A/E/T and learning |
| ET | Finite-arm interferometer response, null stream, calibrated noise, correlations, source injection and SGWB |
| ML/DL | Baselines, group splits, full covariance features, shift robustness, coverage and held-out evaluation |
| Catalogue and integration | CATpyLISA, end-to-end LISA/ET observations, result exports and desktop integration |

## Reproducibility

Linux is the supported execution platform. Python/Jupyter orchestrates and explains the experiments, while Rust is the preferred production kernel and C++ provides independent validated scientific/accelerator backends. PyO3 and pybind11 expose explicit versioned interfaces. No silent native-to-reference fallback. Full results must come from an observed execution, with exact code revisions, parameters, input data hashes, random seeds, backend and artifact manifest. A notebook without verified output is work in progress.

The public repository contains only public scientific software calls and authorized data/results. Private classical methods, private outputs and unpublished manuscript evidence remain private. Synthetic numerical fixtures are explicitly labelled and must not be presented as physical qualification.

License: GPL-3.0-only.

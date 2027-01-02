# Notebook implementation backlog

Parent: [programme issue #1](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/1).

This is an implementation backlog, not a statement of completed results. Each item must be executed and reviewed under the [scientific evidence standard](docs/NOTEBOOK_STANDARD.md).

## Infrastructure

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P0 | Reproducible notebook environment and CI | [#3](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/3) | Numerical fixture: [notebook](notebooks/core/environment_qualification.ipynb) |
| P0 | Scientific notebook authoring and evidence standard | [#4](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/4) | Numerical fixture: [notebook](notebooks/core/check_sensitivity.ipynb) |

## Core

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P0 | Spectral estimation and complex covariance from time series | [#5](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/5) | Numerical fixture: [notebook](notebooks/core/spectral_estimation.ipynb) |
| P1 | Physical constants, units and conventions across languages | [#6](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/6) | Numerical fixture: [notebook](notebooks/core/constants_and_units.ipynb) |
| P1 | Rust and C++ kernel accuracy and performance | [#2](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/2) | Numerical fixture: [notebook](notebooks/core/native_kernels.ipynb) |
| P1 | Distributed reproducibility and artifact portability | [#9](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/9) | Numerical fixture: [notebook](notebooks/core/distributed_reproducibility.ipynb) |
| P1 | Detector-independent astrophysical waveform and population models | [#11](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/11) | Numerical fixture: [notebook](notebooks/core/circular_binaries.ipynb) |
| P1 | Cosmological stochastic backgrounds and phase transitions | [#7](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/7) | Numerical fixture: [notebook](notebooks/core/phase_transition_spectrum.ipynb) |

## EMRI

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P0 | EMRI waveform and population validation | [#8](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/8) | Numerical fixture: [notebook](notebooks/emri/population_and_validity.ipynb) |
| P0 | Unresolved EMRI SGWB: populations, realization and residuals | [#10](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/10) | Numerical fixture: [notebook](notebooks/emri/unresolved_background.ipynb) |
| P0 | EMRI foreground recovery and separation in LISA | [#13](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/13) | Planned |

## DWD

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P1 | Galactic and extragalactic DWD population diagnostics | [#16](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/16) | Numerical fixture: [notebook](notebooks/dwd/population_diagnostics.ipynb) |
| P1 | DWD foreground and orbital modulation | [#12](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/12) | Numerical fixture: [notebook](notebooks/dwd/foreground_modulation.ipynb) |

## LISA

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P0 | Directional secondary noise and six-link observations | [#15](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/15) | Numerical fixture: [notebook](notebooks/lisa/directional_secondary_noise.ipynb) |
| P0 | Moving-arm TDI-1/TDI-2 and laser noise suppression | [#14](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/14) | Numerical fixture: [notebook](notebooks/lisa/moving_arm_tdi.ipynb) |
| P0 | Directional and broadband response over the LISA orbit | [#19](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/19) | Numerical fixture: [notebook](notebooks/lisa/sky_response.ipynb) |
| P1 | Astrophysical injections into LISA channels | [#18](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/18) | Numerical fixture: [notebook](notebooks/lisa/binary_injections.ipynb) |
| P0 | Cosmological SGWB observations and mixed component covariance | [#20](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/20) | Numerical fixture: [notebook](notebooks/lisa/background_mixture.ipynb) |
| P0 | Public ML/DL noise and background separation benchmark | [#21](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/21) | Numerical fixture: [notebook](notebooks/ml/lisa_separation.ipynb) |
| P1 | Masked spectra and missing-data robustness | [#17](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/17) | Numerical fixture: [notebook](notebooks/ml/masked_spectra.ipynb) |

## ET

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P0 | ET instrument finite-arm response and triangular null stream | [#24](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/24) | Numerical fixture: [notebook](notebooks/et/finite_arm_response.ipynb) |
| P0 | ET constituent noise and complex environmental correlations | [#26](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/26) | Numerical fixture: [notebook](notebooks/et/correlated_noise.ipynb) |
| P1 | ET astrophysical source injections into the detector network | [#25](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/25) | Numerical fixture: [notebook](notebooks/et/network_injections.ipynb) |
| P0 | ET stochastic backgrounds and correlated observation mixtures | [#23](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/23) | Numerical fixture: [notebook](notebooks/et/stochastic_mixture.ipynb) |
| P0 | Public ET ML/DL SGWB separation and transfer robustness | [#22](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/22) | Numerical fixture: [notebook](notebooks/ml/et_separation.ipynb) |

## ML-DL

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P1 | Framework-neutral learning evaluation and uncertainty calibration | [#31](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/31) | Numerical fixture: [notebook](notebooks/ml/learning_evaluation.ipynb) |

## Catalogue

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P1 | CATpyLISA catalog recovery and evaluation | [#28](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/28) | Numerical fixture: [notebook](notebooks/catalogue/catalogue_recovery.ipynb) |

## Desktop

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P2 | Notebook results in the local GW workbench | [#27](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/27) | Numerical fixture: [notebook](notebooks/integration/desktop_exchange.ipynb) |

## Integration

| Priority | Notebook or deliverable | Issue | Status |
| --- | --- | --- | --- |
| P1 | LISA and ET end-to-end scientific observation comparison | [#30](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/30) | Numerical fixture: [notebook](notebooks/integration/lisa_et_comparison.ipynb) |
| P1 | Public results catalogue and figure export | [#29](https://github.com/guillaumeboileaupro/GW-Notebooks/issues/29) | Numerical fixture: [notebook](notebooks/integration/results_catalogue.ipynb) |

## Upstream issues

| Repository | Upstream evidence issue |
| --- | --- |
| [GW-Constants](https://github.com/guillaumeboileaupro/GW-Constants) | [#5](https://github.com/guillaumeboileaupro/GW-Constants/issues/5) |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | [#26](https://github.com/guillaumeboileaupro/GW-Core/issues/26) |
| [GW-Rust](https://github.com/guillaumeboileaupro/GW-Rust) | [#18](https://github.com/guillaumeboileaupro/GW-Rust/issues/18) |
| [GW-CPP](https://github.com/guillaumeboileaupro/GW-CPP) | [#6](https://github.com/guillaumeboileaupro/GW-CPP/issues/6) |
| [GW-Compute](https://github.com/guillaumeboileaupro/GW-Compute) | [#6](https://github.com/guillaumeboileaupro/GW-Compute/issues/6) |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | [#7](https://github.com/guillaumeboileaupro/GW-Sources/issues/7) |
| [GW-Cosmology](https://github.com/guillaumeboileaupro/GW-Cosmology) | [#7](https://github.com/guillaumeboileaupro/GW-Cosmology/issues/7) |
| [GW-ML-DL](https://github.com/guillaumeboileaupro/GW-ML-DL) | [#7](https://github.com/guillaumeboileaupro/GW-ML-DL/issues/7) |
| [GW-Desktop](https://github.com/guillaumeboileaupro/GW-Desktop) | [#6](https://github.com/guillaumeboileaupro/GW-Desktop/issues/6) |
| [LISA-Noise](https://github.com/guillaumeboileaupro/LISA-Noise) | [#15](https://github.com/guillaumeboileaupro/LISA-Noise/issues/15) |
| [LISA-TDI](https://github.com/guillaumeboileaupro/LISA-TDI) | [#57](https://github.com/guillaumeboileaupro/LISA-TDI/issues/57) |
| [LISA-Source](https://github.com/guillaumeboileaupro/LISA-Source) | [#6](https://github.com/guillaumeboileaupro/LISA-Source/issues/6) |
| [LISA-Cosmology](https://github.com/guillaumeboileaupro/LISA-Cosmology) | [#7](https://github.com/guillaumeboileaupro/LISA-Cosmology/issues/7) |
| [LISA-ML-DL](https://github.com/guillaumeboileaupro/LISA-ML-DL) | [#6](https://github.com/guillaumeboileaupro/LISA-ML-DL/issues/6) |
| [ET-Instrument](https://github.com/guillaumeboileaupro/ET-Instrument) | [#15](https://github.com/guillaumeboileaupro/ET-Instrument/issues/15) |
| [ET-Source](https://github.com/guillaumeboileaupro/ET-Source) | [#6](https://github.com/guillaumeboileaupro/ET-Source/issues/6) |
| [ET-Cosmology](https://github.com/guillaumeboileaupro/ET-Cosmology) | [#13](https://github.com/guillaumeboileaupro/ET-Cosmology/issues/13) |
| [ET-ML-DL](https://github.com/guillaumeboileaupro/ET-ML-DL) | [#6](https://github.com/guillaumeboileaupro/ET-ML-DL/issues/6) |
| [DWDs](https://github.com/guillaumeboileaupro/DWDs) | [#6](https://github.com/guillaumeboileaupro/DWDs/issues/6) |
| [EMRIs](https://github.com/guillaumeboileaupro/EMRIs) | [#6](https://github.com/guillaumeboileaupro/EMRIs/issues/6) |
| [CATpyLISA](https://github.com/guillaumeboileaupro/CATpyLISA) | [#3](https://github.com/guillaumeboileaupro/CATpyLISA/issues/3) |

Private research workflows retain their own private evidence tracking and are intentionally excluded from this public register.

## Completion

A task is complete only when a clean execution produces the documented figures, metrics, assertions and provenance manifest, limitations are explicit, and the corresponding source/API revision is pinned. Missing functionality opens an upstream dependency issue rather than being fabricated in a notebook.

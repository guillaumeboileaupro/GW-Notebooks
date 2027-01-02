# Scientific notebook standard

## Automatic checks

```bash
python -m gw_notebooks.standard --runs DIRECTORY
```

CI runs this command and refuses a notebook that breaks one of these rules:

| Rule | Checked content |
| --- | --- |
| Declaration | The notebook metadata contains `"gw_notebooks": {"evidence_level": ..., "issue": ...}`. The first cell has the title and the same level, as `**Evidence level: numerical fixture.**` |
| Sections, in this order | Objective and scope; Theory and conventions; Environment; Input data; Acceptance; Interpretation and limitations; Reproduction. Other sections can be added between them |
| Theory | At least one displayed equation and one linked source, before the first code cell |
| Code | Verifies the pinned environment, writes `metrics.json` and exports a figure |
| Stored outputs | The notebook contains the outputs of a complete run of its present text and code, with a figure, without an error or private text |
| Run | Valid manifest, same notebook version and cells, every cell executed once and in order, same evidence level |
| Catalogue | The status in [TODO.md](../TODO.md) equals the level of the notebook. An issue without a notebook is *Planned* |
| Level above numerical fixture | A review record exists for exactly this version of the notebook |

The review record is `reviews/<notebook name>.json` with `evidence_level`, `reviewer`, `date`, `sources`, `justification` and `notebook_sha256`. Any change to the notebook makes it invalid. The program checks that the record exists and matches; it cannot judge the science.

Outputs are stored with `python -m gw_notebooks.publish`, see [Store the outputs](EXECUTION.md#store-the-outputs). CI also executes every notebook again. It does not compare the new outputs with the stored ones, because run times and rounding differ between machines.

These rules do not show that an equation is correct, that a source supports a statement, that a tolerance is justified or that a figure is readable. The reviewer must check these points. [check_sensitivity.ipynb](../notebooks/core/check_sensitivity.ipynb) is the worked example to copy from.

## A notebook is a scientific demonstration

Each notebook is an English, executable, self-contained computational narrative. It is not a minimal API example. Prefer enough cells and figures to answer the scientific question, without arbitrary cell or figure counts.

### Required narrative and computations

1. **Scientific objective and scope:** explain the question and relevant model, what will and will not be demonstrated, current qualification status and expected physical checks. Include verified source references; distinguish original analysis from reproduction.
2. **Theory:** write the relevant equations, symbols and assumptions; state units, frame, time scale, channel order, Fourier sign, spectral normalization and calibration. Explain valid parameter domains and approximations.
3. **Executable environment:** display package and native build versions, Git revisions, constants catalogue digest, exact parameters, random seeds, runtime/backend and data hashes. Fail on missing declared dependency rather than silently fall back.
4. **Inputs:** document source/license, provenance, independent random streams, data schema, dimensions, sampling and support. Validate finite values, physical parameter bounds and selection rules.
5. **Methods:** use public library APIs. Separate model predictions from observed estimates and include analytic limits or independent oracle where applicable. Explain each important computational step before it runs.
6. **Results:** use physically useful plots, parameter sweeps, time-domain observations and frequency-domain estimates, complex cross-channel structure, and figures with labelled axes, units, legends, meaningful scales and uncertainty. Provide numerical tables and residuals.
7. **Qualification:** check invariants and applicable convergence, sensitivity to model mismatch, repeated independently seeded simulations, native/reference differences and resource bounds. State tolerances before checking, justify them physically or numerically.
8. **Interpretation:** explain measured differences, uncertainty, numerical versus physical limitations and unqualified assumptions. Do not make claims unsupported by observed output.
9. **Reproduction and export:** produce machine-readable metrics and artifact manifest; export figures in vector or suitable raster format. Give exact execution command and resource profile.

### Spectral data

Theoretical PSD, periodogram, averaged periodogram/Welch CSD and detector response have different meanings. Generate or load actual time series and show the estimator when discussing realizations. Match sampling/frequency grids, window and one-sided weights; show statistical variability and reference comparisons where appropriate. For multichannel data retain complex cross spectra, label S_ij = E[X_i X_j*], plot phase/coherence where informative, and check Hermiticity and positive semidefiniteness under numerical tolerances. State amplitude vs power spectral units and avoid treating idealized nulls as exact across unqualified regimes.

### ML/DL

Require qualified independent data groups for scientific training, split by physical realization/population and nuisance scenario, not arbitrary bins of one realization. Include simple and physics-informed baselines where available, quantitative errors, uncertainty calibration, held-out shifts, leakage checks and cost. Distinguish estimation of a latent spectrum from reconstruction of a random unobserved signal. Numerical fixture training is explicitly labelled.

### Evidence levels

| Level | Meaning |
| --- | --- |
| Planned | Notebook not yet executed/validated; no result claim |
| Numerical fixture | Executed deterministic or synthetic regression; verifies software/numerics only |
| Physically qualified | Executed on a physically justified model/data with explicit qualification and uncertainties |
| Publication reproduction | Verified published reference, exact applicable assumptions and reproducibility evidence |

Promotions require actually reviewed outputs and provenance. Do not fabricate results, invent references, copy private implementation or expose unpublished material.

### Definition of done

Clean kernel execution from a pinned environment; clear narrative and equations; informative figures and metrics; assertions with justified tolerances; data and code provenance; resource information; explicit limitations; successful smoke CI and documented full-run instructions if expensive. If the underlying library is not ready, create/cross-link an upstream issue and wait instead of inventing a scientific result.

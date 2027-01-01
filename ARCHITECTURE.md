# Architecture

## Dependency boundary

```mermaid
flowchart TD
  A[GW-Notebooks: Jupyter scientific analysis] --> B[Public Python APIs and explicit native bindings]
  B --> C[GW-Core / GW-Constants]
  B --> D[GW-Rust / GW-CPP]
  B --> E[GW-Sources / GW-Cosmology / GW-ML-DL]
  B --> F[EMRIs / DWDs / CATpyLISA]
  B --> G[LISA and ET public observation adapters]
  A --> H[GW-Compute execution manifests]
  A --> I[Verified metrics, figures and artifact manifest]
  I --> J[Local desktop result viewer when available]
```

Dependency direction is consumer to producer. Do not copy physics algorithms from upstream libraries or introduce a reverse runtime dependency. Python notebook cells configure, invoke, visualize and independently verify scientific operations; native kernels remain in Rust/C++ packages. Document explicit reference mode if provided, never an implicit fallback.

## Planned layout

```text
notebooks/
  core/
  emri/
  dwd/
  lisa/
  et/
  ml_dl/
  catalogue/
  integration/
configs/                 # Small versioned experiment configurations
environments/            # Exact locks, native build profiles and package revisions
fixtures/                # Tiny authorized or generated synthetic fixtures
tests/                   # Tests of the runner and of run validation
src/gw_notebooks/        # Environment build, execution and run validation
docs/                    # Scientific standard and result index
artifacts/               # Ignored local generated output; CI/release outputs, not large Git blobs
```

Each notebook has an associated parameter config, dependency lock, run manifest and exported metrics. Data identity includes source/license, content digest, shape/units, sampling/frequency grid and calibration convention. Explicit seed partitions distinguish signal, noise, foreground, training, calibration and evaluation realizations.

## Execution

- Local Linux CPU: bounded smoke and standard profiles; deterministic seeded data.
- Native: opt-in explicitly pinned accelerator backend only where qualified; report hardware, thread count, runtime and memory.
- HPC: immutable GW-Compute job manifests and Slurm/HTCondor adapters, only once implemented and qualified.
- Notebook tests: restart kernel and execute all cells, validate scientific assertions and provenance, export figures/metrics to CI artifacts. Full runs may be explicit external jobs with documented resources.
- Public data policy: external data only with rights and checksum; no secrets, massive raw data, private code or unreleased results. Public notebook execution cannot require private repositories.

No placeholder output is scientific evidence.

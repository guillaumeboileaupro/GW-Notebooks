---
name: scientific-notebooks
description: Develop and qualify a complete reproducible gravitational-wave science notebook using existing public libraries.
---

1. Locate a notebook issue in TODO.md and inspect linked upstream issues and API documentation.
2. Write the scientific question, verified references, equations, assumptions, units and conventions before implementation.
3. Configure exact dependencies, backend, input checksums, parameters and seeds. Use authorized tiny fixtures for smoke runs.
4. Run the existing public scientific APIs; independently check analytic or numerical limits without duplicating production kernels.
5. Generate informative time series, measured spectral estimators, model predictions, figures, uncertainty and residual metrics where relevant.
6. Test convergence, invariants, uncertainty and limitations. Keep synthetic fixtures, physical validation and publication reproduction separate.
7. Execute with `python -m gw_notebooks.run`, store the outputs with `python -m gw_notebooks.publish`, check with `python -m gw_notebooks.standard`, inspect outputs and export figure/metric/run manifests. Update the notebook index and issue only when the evidence is verified.

Do not expose private code/results, invent data or references, silently substitute backends or claim qualification from an unexecuted notebook.

# Installation and execution

Linux, CPython 3.12, Git, a Rust toolchain, CMake 3.20 and a C++20 compiler are required.

GW-Desktop needs Node.js 22.6 or later. It installs no package.

CATpyLISA 0.2.0 needs Python 3.11 and NumPy 1. It is built in a virtual environment of its own, inside its checkout, and notebooks call it as a separate program. This needs `python3.11` on the path and the development files of GSL and FFTW (`libgsl-dev` and `libfftw3-dev` on Debian or Ubuntu).

## Install

These are the only steps that use the network:

```bash
git clone https://github.com/guillaumeboileaupro/GW-Notebooks.git && cd GW-Notebooks
python3.12 -m venv .venv && . .venv/bin/activate
python -m pip install --require-hashes -r environments/requirements.lock
python -m pip install --no-deps --no-build-isolation -e .
python -m gw_notebooks.environment build
```

The last command fetches every gravitational-wave package at the commits in [upstream.json](../environments/upstream.json), builds them in `.upstream/`, downloads the small data files listed there and writes `.upstream/build.json` with the tool versions and the digests of the compiled programs. Set `GW_UPSTREAM` to use another directory.

| File | Content |
| --- | --- |
| `environments/requirements.in` | Direct Python dependencies |
| `environments/requirements.lock` | Exact Python versions with hashes |
| `environments/upstream.json` | Full commit SHA and build commands of each package; source, licence, attribution and SHA-256 of each data file |
| `environments/locks/` | Cargo lock files for native packages that do not publish one |
| `environments/profiles.json` | Execution profiles and their limits |

The Rust and C++ compilers come from the system. Their versions are recorded, not pinned, so compiled programs can differ between machines.

## Run a notebook

```bash
python -m gw_notebooks.run notebooks/core/environment_qualification.ipynb NEW_DIRECTORY --seed 20270101
```

The runner compares the environment with the pins, starts a new kernel and runs every cell in order. The exit status is 0 for a valid run, 1 if a cell or a check fails, and 2 if the run cannot start. An existing directory is never modified.

| Output | Content |
| --- | --- |
| `executed.ipynb` | Notebook with its outputs |
| `metrics.json` | Evidence level, parameters, and each check with value, limit and outcome |
| `figures/` | Exported figures |
| `manifest.json` | Commit, seed, profile, environment, time, memory and SHA-256 of every file |

Validate a run that you received or stored:

```bash
python -m gw_notebooks.evidence DIRECTORY
```

This recomputes the digests and the outcome of each check from its value and limit. It detects damaged or incomplete runs. It does not authenticate the author, because anyone who changes a file can also rewrite the manifest.

## Store the outputs

GitHub shows the outputs and figures that a notebook contains. After a change to a notebook, or to a package that it uses, commit the change, run the notebook and store its outputs:

```bash
python -m gw_notebooks.run notebooks/core/check_sensitivity.ipynb RUNS/check_sensitivity
python -m gw_notebooks.publish RUNS
```

`RUNS` holds one run directory for each notebook name. The `notebook-runs` artifact of a CI run on `main` has the same form and can be used as long as the notebooks have not changed since. If any run is refused, no notebook is modified.

The command records the commit, seed and profile of the run in the notebook metadata. It does not change text or code. Look at every figure before you commit, then run `python -m gw_notebooks.standard`. The runner ignores stored outputs.

## Collect the results

```bash
python -m gw_notebooks.results RUNS NEW_DIRECTORY
```

`RUNS` holds one run directory for each notebook name. The command validates every run against the present notebooks, then writes one directory. If any run is refused, nothing is written.

| Output | Content |
| --- | --- |
| `README.md` | Table of the notebooks with evidence level, checks, figures, commit and seed |
| `index.json` | The same facts for programs, with package commits and the SHA-256 of every file |
| `checks.csv` | Value and limit of every check |
| `runs/` | Executed notebooks, figures, metrics and manifests |
| `SHA256SUMS` | For `sha256sum --check`, without this program |

The command refuses personal directories, e-mail addresses, access tokens, files above 10 MiB and runs above 50 MiB. It searches for known patterns only, so review the content before you publish it.

## Profiles

| Profile | State | Limits |
| --- | --- | --- |
| `cpu-smoke` (default) | Available | 300 s, 8 GiB address space for each process, 1 numerical thread, no network |
| `cuda`, `rocm` | Not available | The pinned packages have no accelerator kernel |
| `hpc` | Not available | GW-Compute has only its local adapter |

A profile must be named to be used. An unavailable profile gives an error and never falls back to the CPU.

**Time.** The limit covers the sum of all cells. The kernel is stopped when it is exceeded.

**Memory.** The limit applies to the address space of each process, not to the total of all processes. `largest_process_peak_bytes` in the manifest is the resident peak of the largest process.

**Network.** The run takes place in a Linux network namespace without interfaces, which also applies to the programs started by a notebook. If the system forbids such namespaces, the run stops with an error. On Ubuntu 24.04 an administrator can allow them with `sysctl kernel.apparmor_restrict_unprivileged_userns=0`, or start the command in an isolated container.

## Adding a dependency

Pin Python packages in `requirements.in` and regenerate the lock with the command given in that file. Pin a gravitational-wave package by its full commit in `upstream.json`. Then run `environment build` again; the runner refuses a build made with other pins.

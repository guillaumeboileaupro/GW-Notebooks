# SPDX-License-Identifier: GPL-3.0-only
"""Metrics written by a notebook and validation of a finished run.

    python -m gw_notebooks.evidence RUN_DIRECTORY
"""
import argparse
import hashlib
import json
from math import isfinite
import os
from pathlib import Path
import re

METRICS_SCHEMA = "gw-notebooks/metrics/1"
RUN_SCHEMA = "gw-notebooks/run/1"
LEVELS = ("planned", "numerical fixture", "physically qualified", "publication reproduction")
MANIFEST = "manifest.json"
REQUIRED = {"executed.ipynb", "metrics.json"}
# Text that must not be published.
PRIVATE = {
    "personal directory": re.compile(r"/(?:home|Users)/(?!runner/)[A-Za-z0-9._-]+"),
    "e-mail address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"),
    "access token or key": re.compile(
        r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY"),
}


def output_directory():
    """Directory given by the runner; there is no default location."""
    try:
        return Path(os.environ["GW_RUN_DIRECTORY"])
    except KeyError:
        raise RuntimeError("run this notebook with `python -m gw_notebooks.run`") from None


def check(value, limit):
    """One acceptance check: it passes when value <= limit."""
    value, limit = float(value), float(limit)
    if not isfinite(limit):
        raise ValueError("finite limit required")
    return {"value": value, "limit": limit, "passed": isfinite(value) and value <= limit}


def write_metrics(directory, *, level, parameters, checks, results=None):
    """Write metrics.json. `checks` maps a name to (value, limit)."""
    if level not in LEVELS[1:]:
        raise ValueError("an executed notebook needs an evidence level")
    if not checks:
        raise ValueError("at least one quantitative check required")
    metrics = {"schema": METRICS_SCHEMA, "evidence_level": level, "parameters": parameters,
               "checks": {name: check(*pair) for name, pair in checks.items()},
               "results": results or {}}
    with open(Path(directory)/"metrics.json", "x", encoding="ascii") as stream:
        stream.write(json.dumps(metrics, indent=2, sort_keys=True, allow_nan=False)+"\n")
    return metrics


def digests(directory):
    """SHA-256 of every file below the directory except the manifest."""
    directory = Path(directory)
    return {p.relative_to(directory).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(directory.rglob("*"))
            if p.is_file() and p != directory/MANIFEST}


def metrics_problems(directory):
    try:
        metrics = json.loads((Path(directory)/"metrics.json").read_text(encoding="ascii"))
        problems = []
        if metrics["schema"] != METRICS_SCHEMA:
            problems.append("unknown metrics schema")
        if metrics["evidence_level"] not in LEVELS[1:]:
            problems.append("invalid evidence level")
        if not metrics["checks"]:
            problems.append("no quantitative check")
        for name, item in metrics["checks"].items():
            if item != check(item["value"], item["limit"]):
                problems.append(name+": recorded outcome does not follow from value and limit")
            elif not item["passed"]:
                problems.append(f"{name}: {item['value']:.3g} exceeds {item['limit']:.3g}")
        return problems
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        return [f"unreadable metrics.json: {type(error).__name__}: {error}"]


def problems(directory):
    """Every reason why a run directory is not valid evidence."""
    directory = Path(directory)
    try:
        manifest = json.loads((directory/MANIFEST).read_text(encoding="ascii"))
        if manifest["schema"] != RUN_SCHEMA:
            return ["unknown run schema"]
        found = []
        if manifest["status"] != "completed":
            found.append("run status is "+str(manifest["status"]))
        if manifest["network"] != "isolated":
            found.append("run was not isolated from the network")
        recorded = manifest["files_sha256"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [f"unreadable manifest: {type(error).__name__}: {error}"]
    actual = digests(directory)
    found += ["missing file: "+name for name in sorted((REQUIRED | set(recorded))-set(actual))]
    found += ["unrecorded file: "+name for name in sorted(set(actual)-set(recorded))]
    found += ["changed file: "+name for name in sorted(set(actual) & set(recorded))
              if actual[name] != recorded[name]]
    if not any(name.startswith("figures/") for name in actual):
        found.append("no exported figure")
    return found+metrics_problems(directory)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate a notebook run.")
    parser.add_argument("directory", type=Path)
    found = problems(parser.parse_args(argv).directory)
    print("\n".join(found) if found else "valid run")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())

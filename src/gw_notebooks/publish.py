# SPDX-License-Identifier: GPL-3.0-only
"""Store the outputs of validated runs in the notebooks, for reading on GitHub.

    python -m gw_notebooks.publish RUNS

RUNS holds one directory for each notebook, as written by gw_notebooks.run.
Every run must be valid, belong to the present version of its notebook and come
from a commit without local changes. Otherwise no notebook is modified.
"""
import argparse
import json
from pathlib import Path

from . import environment, evidence, results, standard


def with_outputs(source, executed, manifest):
    """The source notebook with the outputs of its run. Text and code are not changed."""
    document = json.loads(json.dumps(source))
    for cell, done in zip(document["cells"], executed["cells"], strict=True):
        if cell["cell_type"] == "code":
            cell.update(execution_count=done["execution_count"], outputs=done["outputs"])
    document["metadata"]["gw_notebooks"]["outputs"] = {
        "cells_sha256": standard.cells_digest(source), "commit": manifest["source"]["commit"],
        "profile": manifest["profile"]["name"], "seed": manifest["seed"]}
    return document


def publish(runs, root=environment.ROOT):
    """Validate every run, then update the notebooks. Returns their paths."""
    runs, root = Path(runs), Path(root)
    notebooks = {p.stem: p for p in sorted((root/"notebooks").rglob("*.ipynb"))
                 if ".ipynb_checkpoints" not in p.parts}
    present = sorted(p.name for p in runs.iterdir() if p.is_dir())
    if not present:
        raise ValueError("no run to publish")
    found, updated = [], {}
    for name in present:
        if name not in notebooks:
            found.append(name+": no notebook has this name")
            continue
        path, run = notebooks[name], runs/name
        problems = standard.run_problems(path, run)+results.content_problems(run)
        if not problems:
            manifest = json.loads((run/evidence.MANIFEST).read_text(encoding="ascii"))
            if manifest["source"]["modified"]:
                problems = ["run: made with uncommitted changes"]
            else:
                document = with_outputs(json.loads(path.read_text(encoding="utf-8")),
                                        json.loads((run/"executed.ipynb").read_text(encoding="utf-8")),
                                        manifest)
                problems = standard.output_problems(document)
                updated[path] = json.dumps(document, indent=1)+"\n"
        found += [f"{name}: {item}" for item in problems]
    if found:
        raise ValueError("\n".join(found))
    for path, text in updated.items():
        path.write_text(text, encoding="ascii")
    return list(updated)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("runs", type=Path)
    try:
        updated = publish(parser.parse_args(argv).runs)
    except (ValueError, OSError) as error:
        print(error)
        return 1
    print(f"outputs stored in {len(updated)} notebooks; inspect every figure before you commit")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

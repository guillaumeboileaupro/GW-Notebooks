# SPDX-License-Identifier: GPL-3.0-only
"""Enforce the parts of docs/NOTEBOOK_STANDARD.md that a program can check.

    python -m gw_notebooks.standard [--runs DIRECTORY]

Checks every notebook below notebooks/ and the status table in TODO.md. With
--runs, DIRECTORY/<notebook name> must also hold a valid run of each notebook.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

from . import environment, evidence

SECTIONS = ("Objective and scope", "Theory and conventions", "Environment", "Input data",
            "Acceptance", "Interpretation and limitations", "Reproduction")
REVIEWED = evidence.LEVELS[2:]
REVIEW_FIELDS = ("reviewer", "date", "sources", "justification")


def notebook_problems(path, reviews):
    """Every violation found in one source notebook."""
    path = Path(path)
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
        declared = document["metadata"]["gw_notebooks"]
        level, issue = declared["evidence_level"], declared["issue"]
        cells = [(c["cell_type"], "".join(c["source"])) for c in document["cells"]]
    except (ValueError, KeyError, TypeError) as error:
        return [f"unreadable notebook or missing gw_notebooks metadata: {error!r}"]
    found = []
    if level not in evidence.LEVELS:
        found.append(f"unknown evidence level {level!r}")
    if type(issue) is not int:
        found.append("issue number missing")
    if level != "planned":
        found += output_problems(document)

    text = "\n".join(source for kind, source in cells if kind == "markdown")
    code = "\n".join(source for kind, source in cells if kind == "code")
    if not cells or cells[0][0] != "markdown" or not cells[0][1].startswith("# "):
        found.append("the first cell must start with the title")
    shown = re.findall(r"\*\*Evidence level: ([^.*]+)\.\*\*", cells[0][1] if cells else "")
    if shown != [level]:
        found.append("the first cell must state the evidence level of the metadata")

    headings = re.findall(r"^## (.+?)\s*$", text, re.MULTILINE)
    present = [h for h in headings if h in SECTIONS]
    if present != list(SECTIONS):
        missing = [s for s in SECTIONS if s not in present]
        found.append("sections missing: "+", ".join(missing) if missing
                     else "sections repeated or out of order")
    else:
        theory = text.split("## Theory and conventions", 1)[1].split("\n## ", 1)[0]
        if "$$" not in theory:
            found.append("the theory section has no displayed equation")
        if not re.search(r"\]\(https?://", theory):
            found.append("the theory section links no source")
        before = []
        for kind, source in cells:
            if kind == "code":
                break
            before.append(source)
        if "## Environment" not in "\n".join(before):
            found.append("code runs before the objective, theory and environment sections")
    for call, purpose in (("environment.verify(", "check the environment"),
                          ("evidence.write_metrics(", "write its metrics"),
                          ("savefig(", "export a figure")):
        if level != "planned" and call not in code:
            found.append(f"the notebook does not {purpose} ({call}...)")

    if level in REVIEWED:
        found += _review_problems(path, level, Path(reviews)/(path.stem+".json"))
    return found


def cells_digest(document):
    """SHA-256 of the text and code of a notebook, without its outputs."""
    content = [[c["cell_type"], "".join(c["source"])] for c in document["cells"]]
    return hashlib.sha256(json.dumps(content).encode("ascii")).hexdigest()


def output_problems(document):
    """Stored outputs must be complete and belong to the present text and code."""
    record = document["metadata"]["gw_notebooks"].get("outputs")
    if not isinstance(record, dict):
        return ["stored outputs missing: run the notebook, then gw_notebooks.publish"]
    found = []
    if record.get("cells_sha256") != cells_digest(document):
        found.append("stored outputs: the notebook changed after they were made")
    found += ["stored outputs: "+item for item in _execution_problems(document)]
    outputs = [o for c in document["cells"] for o in c.get("outputs", [])]
    if any(o["output_type"] == "error" for o in outputs):
        found.append("stored outputs: a cell failed")
    text = json.dumps(outputs, ensure_ascii=False)
    return found+[f"stored outputs: private text ({kind})"
                  for kind, pattern in evidence.PRIVATE.items() if pattern.search(text)]


def _execution_problems(document):
    found = []
    order = [c["execution_count"] for c in document["cells"] if c["cell_type"] == "code" and c["source"]]
    if order != list(range(1, len(order)+1)):
        found.append("cells were not executed once and in order")
    outputs = [o for c in document["cells"] for o in c.get("outputs", [])]
    if not any("image/png" in o.get("data", {}) for o in outputs):
        found.append("the executed notebook shows no figure")
    return found


def _review_problems(path, level, review):
    """A level above numerical fixture needs a review of this exact notebook."""
    try:
        record = json.loads(review.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return [f"{level} requires the review record reviews/{review.name}"]
    found = [f"review: {name} missing" for name in REVIEW_FIELDS if not record.get(name)]
    if record.get("evidence_level") != level:
        found.append("review: different evidence level")
    if record.get("notebook_sha256") != environment.sha256(path):
        found.append("review: the notebook changed after the review")
    return found


def run_problems(path, run):
    """Differences between a source notebook and the run presented as its result."""
    path, run = Path(path), Path(run)
    found = evidence.problems(run)
    if found:
        return ["run: "+item for item in found]
    manifest = json.loads((run/evidence.MANIFEST).read_text())
    metrics = json.loads((run/"metrics.json").read_text())
    source, executed = json.loads(path.read_text()), json.loads((run/"executed.ipynb").read_text())
    if manifest["notebook_sha256"] != environment.sha256(path):
        found.append("run: made with another version of the notebook")
    if metrics["evidence_level"] != source["metadata"]["gw_notebooks"]["evidence_level"]:
        found.append("run: evidence level differs from the notebook")
    content = [[(c["cell_type"], "".join(c["source"])) for c in d["cells"]] for d in (source, executed)]
    if content[0] != content[1]:
        found.append("run: executed cells differ from the notebook")
    return found+["run: "+item for item in _execution_problems(executed)]


def status_problems(todo, notebooks):
    """Compare the status column of TODO.md with the levels of the notebooks.

    `notebooks` maps an issue number to (path relative to the root, level).
    """
    found, seen = [], set()
    row = re.compile(r"^\| P\d \|.*\[#(\d+)\]\([^)]*\) \| (.+?) \|$", re.MULTILINE)
    for number, status in row.findall(todo):
        number = int(number)
        seen.add(number)
        if number not in notebooks:
            if status != "Planned":
                found.append(f"TODO.md #{number}: no notebook supports the status {status!r}")
            continue
        path, level = notebooks[number]
        expected = f"{level.capitalize()}: [notebook]({path})"
        if status != expected:
            found.append(f"TODO.md #{number}: status must be {expected!r}")
    return found+[f"TODO.md: no row for issue #{n}" for n in sorted(set(notebooks)-seen)]


def check_repository(root=environment.ROOT, runs=None):
    root = Path(root)
    found, notebooks = [], {}
    paths = sorted(p for p in (root/"notebooks").rglob("*.ipynb")
                   if ".ipynb_checkpoints" not in p.parts)
    names = [p.stem for p in paths]
    if len(set(names)) != len(names):
        found.append("notebook names must be unique")
    for path in paths:
        relative = path.relative_to(root).as_posix()
        issues = notebook_problems(path, root/"reviews")
        if runs is not None and not issues:
            issues = run_problems(path, Path(runs)/path.stem)
        found += [f"{relative}: {item}" for item in issues]
        if not issues:
            declared = json.loads(path.read_text())["metadata"]["gw_notebooks"]
            if declared["issue"] in notebooks:
                found.append(f"{relative}: issue #{declared['issue']} already has a notebook")
            notebooks[declared["issue"]] = (relative, declared["evidence_level"])
    return found+status_problems((root/"TODO.md").read_text(encoding="utf-8"), notebooks)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=Path)
    found = check_repository(runs=parser.parse_args(argv).runs)
    print("\n".join(found) if found else "the notebooks follow the checked rules")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())

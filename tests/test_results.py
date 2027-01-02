# SPDX-License-Identifier: GPL-3.0-only
"""Tests of the results directory. No notebook is executed here."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from gw_notebooks import environment, evidence, publish, results, standard

SECTIONS = {
    "Objective and scope": "Text.", "Theory and conventions": "$$x$$ [source](https://example.org)",
}


FIGURE = {"output_type": "display_data", "metadata": {}, "data": {"image/png": "AAAA"}}


def notebook(level="numerical fixture"):
    """A notebook with stored outputs."""
    def cell(source, count=None):
        kind = "markdown" if count is None else "code"
        extra = {} if count is None else {"execution_count": 1, "outputs": [FIGURE]}
        return {"cell_type": kind, "id": f"c{len(source)}", "metadata": {}, "source": source, **extra}
    titles = ("Input data", "Acceptance", "Interpretation and limitations", "Reproduction")
    first = "\n\n".join(f"## {k}\n\n{v}" for k, v in SECTIONS.items())+"\n\n## Environment"
    document = {"nbformat": 4, "nbformat_minor": 5,
                "metadata": {"gw_notebooks": {"evidence_level": level, "issue": 7}},
                "cells": [cell(f"# A title\n\n**Evidence level: {level}.**\n\n"+first),
                          cell("environment.verify()\nevidence.write_metrics()\nsavefig()", 1),
                          cell("\n\n".join("## "+t for t in titles))]}
    document["metadata"]["gw_notebooks"]["outputs"] = {"cells_sha256": standard.cells_digest(document)}
    return document


class ResultsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root/"notebooks/core").mkdir(parents=True)
        for name in ("one", "two"):
            (self.root/f"notebooks/core/{name}.ipynb").write_text(json.dumps(notebook()))
        self.run_directory = self.root/"runs/one"
        (self.run_directory/"figures").mkdir(parents=True)
        (self.run_directory/"figures/a.svg").write_text("<svg/>")
        executed = notebook()
        (self.run_directory/"executed.ipynb").write_text(json.dumps(executed))
        evidence.write_metrics(self.run_directory, level="numerical fixture", parameters={},
                               checks={"x": (.5, 1), "exact": (0, 0)})
        self.seal()

    def seal(self, **changes):
        manifest = {
            "schema": evidence.RUN_SCHEMA, "status": "completed", "network": "isolated", "seed": 1,
            "notebook_sha256": environment.sha256(self.root/"notebooks/core/one.ipynb"),
            "source": {"commit": "a"*40, "modified": False}, "profile": {"name": "cpu-smoke"},
            "environment": {"build": {"lock_sha256": "b"*64, "repositories": {"P": {"commit": "c"*40}}}},
            "resources": {"wall_time_seconds": 1.},
            "files_sha256": evidence.digests(self.run_directory), **changes}
        (self.run_directory/evidence.MANIFEST).write_text(json.dumps(manifest))

    def collect(self):
        return results.collect(self.root/"runs", self.root/"out", self.root)

    def refused(self, text):
        with self.assertRaisesRegex(ValueError, text):
            self.collect()
        self.assertFalse((self.root/"out").exists())

    def test_publish(self):
        path = self.root/"notebooks/core/one.ipynb"
        source = notebook()
        del source["metadata"]["gw_notebooks"]["outputs"]
        source["cells"][1].update(execution_count=None, outputs=[])
        path.write_text(json.dumps(source))
        self.assertIn("outputs missing", standard.notebook_problems(path, self.root)[0])

        self.seal(source={"commit": "a"*40, "modified": True})
        before = path.read_bytes()
        with self.assertRaisesRegex(ValueError, "uncommitted changes"):
            publish.publish(self.root/"runs", self.root)
        self.assertEqual(path.read_bytes(), before)

        self.seal()
        self.assertEqual(publish.publish(self.root/"runs", self.root), [path])
        self.assertEqual(standard.notebook_problems(path, self.root), [])
        stored = json.loads(path.read_text())
        self.assertEqual(stored["cells"][1]["outputs"], [FIGURE])
        self.assertEqual(stored["metadata"]["gw_notebooks"]["outputs"]["commit"], "a"*40)
        self.assertEqual(standard.cells_digest(stored), standard.cells_digest(source))

        with self.assertRaisesRegex(ValueError, "another version"):
            publish.publish(self.root/"runs", self.root)

    def test_index_table_and_digests(self):
        index = self.collect()
        self.assertEqual(index, json.loads((self.root/"out/index.json").read_text()))
        one, two = index["notebooks"]
        self.assertEqual(one["run"]["checks"]["x"]["value"], .5)
        self.assertIsNone(two["run"])
        self.assertIn("| x: 0.5 of the limit |", (self.root/"out/README.md").read_text())
        self.assertEqual(len((self.root/"out/checks.csv").read_text().splitlines()), 3)
        command = ["sha256sum", "--check", "--strict", "--quiet", "SHA256SUMS"]
        subprocess.run(command, cwd=self.root/"out", check=True)
        (self.root/"out/runs/one/figures/a.svg").write_text("<svg></svg>")
        changed = subprocess.run(command, cwd=self.root/"out", capture_output=True)
        self.assertNotEqual(changed.returncode, 0)
        with self.assertRaises(FileExistsError):
            self.collect()

    def test_invalid_and_outdated_runs_are_refused(self):
        (self.run_directory/"figures/a.svg").write_text("<svg></svg>")
        self.refused("changed file: figures/a.svg")
        self.seal(notebook_sha256="0"*64)
        self.refused("another version of the notebook")
        self.seal()
        self.run_directory.rename(self.root/"runs/unknown")
        self.refused("unknown: no notebook has this name")

    def test_private_or_large_content_is_refused(self):
        for text, reason in (("/home/"+"someone/file", "personal directory"),
                             ("name"+"@example.org", "e-mail address"),
                             ("ghp_"+"A"*36, "access token"),
                             ("x"*(results.FILE_LIMIT+1), "larger than")):
            (self.run_directory/"figures/a.svg").write_text(text)
            self.seal()
            self.refused(reason)


if __name__ == "__main__":
    unittest.main()

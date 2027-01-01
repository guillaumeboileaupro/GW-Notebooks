# SPDX-License-Identifier: GPL-3.0-only
"""Each rule of the standard must reject a notebook that breaks it."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from gw_notebooks import environment, evidence, standard

EXAMPLE = environment.ROOT/"notebooks/core/check_sensitivity.ipynb"


class Fixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.path = self.root/"example.ipynb"
        self.document = json.loads(EXAMPLE.read_text())


class StandardTest(Fixture):
    def problems(self, document):
        self.path.write_text(json.dumps(document))
        return "\n".join(standard.notebook_problems(self.path, self.root))

    def replaced(self, old, new):
        document = copy.deepcopy(self.document)
        for cell in document["cells"]:
            cell["source"] = "".join(cell["source"]).replace(old, new)
        self.assertNotEqual(json.dumps(document), json.dumps(self.document))
        return document

    def test_repository_follows_the_standard(self):
        self.assertEqual(standard.check_repository(), [])

    def test_text_rules(self):
        self.assertEqual(self.problems(self.document), "")
        for old, new, message in (
                ("## Input data", "## Data", "sections missing: Input data"),
                ("## Acceptance", "## Input data", "sections missing: Acceptance"),
                ("Evidence level: numerical fixture", "Evidence level: physically qualified",
                 "must state the evidence level"),
                ("$$", "$", "no displayed equation"),
                ("](http", "](file", "links no source"),
                ("environment.verify(", "print(", "does not check the environment"),
                ("evidence.write_metrics(", "print(", "does not write its metrics"),
                ("savefig(", "draw(", "does not export a figure")):
            with self.subTest(message):
                self.assertIn(message, self.problems(self.replaced(old, new)))

    def test_structure_rules(self):
        document = copy.deepcopy(self.document)
        code = next(c for c in document["cells"] if c["cell_type"] == "code")
        code["execution_count"] = 1
        self.assertIn("stored outputs", self.problems(document))
        document = copy.deepcopy(self.document)
        document["cells"].insert(1, code)
        self.assertIn("code runs before", self.problems(document))
        del document["metadata"]["gw_notebooks"]
        self.assertIn("missing gw_notebooks metadata", self.problems(document))

    def test_higher_levels_need_a_review_of_this_version(self):
        for level in standard.REVIEWED:
            document = self.replaced("Evidence level: numerical fixture", "Evidence level: "+level)
            document["metadata"]["gw_notebooks"]["evidence_level"] = level
            review = self.root/"example.json"
            review.unlink(missing_ok=True)
            self.assertIn("requires the review record", self.problems(document))
            record = {"evidence_level": level, "reviewer": "r", "date": "2027-01-01", "sources": ["s"],
                      "justification": "j", "notebook_sha256": environment.sha256(self.path)}
            review.write_text(json.dumps(record))
            self.assertEqual(self.problems(document), "")
            document["cells"][0]["source"] += " changed"
            self.assertIn("changed after the review", self.problems(document))
            review.write_text(json.dumps({**record, "reviewer": ""}))
            self.assertIn("reviewer missing", self.problems(document))

    def test_status_table(self):
        row = "| P0 | Title | [#4](https://example.org/4) | {} |\n"
        good = "Numerical fixture: [notebook](notebooks/a.ipynb)"
        notebooks = {4: ("notebooks/a.ipynb", "numerical fixture")}
        self.assertEqual(standard.status_problems(row.format(good), notebooks), [])
        self.assertEqual(standard.status_problems(row.format("Planned"), {}), [])
        for status, known in (("Planned", notebooks), (good, {}), ("Done", {}),
                              (good.replace("Numerical fixture", "Physically qualified"), notebooks)):
            self.assertEqual(len(standard.status_problems(row.format(status), known)), 1)
        self.assertEqual(len(standard.status_problems("", notebooks)), 1)


class RunTest(Fixture):
    """A run is compared with the notebook that it claims to show."""

    def setUp(self):
        super().setUp()
        self.path.write_text(json.dumps(self.document))
        self.run_directory = self.root/"run"
        (self.run_directory/"figures").mkdir(parents=True)
        (self.run_directory/"figures/a.svg").write_text("<svg/>")
        self.executed = copy.deepcopy(self.document)
        code = [c for c in self.executed["cells"] if c["cell_type"] == "code"]
        for number, cell in enumerate(code, 1):
            cell["execution_count"] = number
        code[-1]["outputs"] = [{"output_type": "display_data",
                                "data": {"image/png": ""}, "metadata": {}}]

    def seal(self, level="numerical fixture"):
        (self.run_directory/"metrics.json").unlink(missing_ok=True)
        evidence.write_metrics(self.run_directory, level=level, parameters={}, checks={"x": (0, 1)})
        (self.run_directory/"executed.ipynb").write_text(json.dumps(self.executed))
        manifest = {"schema": evidence.RUN_SCHEMA, "status": "completed", "network": "isolated",
                    "notebook_sha256": environment.sha256(self.path),
                    "files_sha256": evidence.digests(self.run_directory)}
        (self.run_directory/evidence.MANIFEST).write_text(json.dumps(manifest))

    def expect(self, text):
        self.assertIn(text, "\n".join(standard.run_problems(self.path, self.run_directory)))

    def test_matching_run(self):
        self.seal()
        self.assertEqual(standard.run_problems(self.path, self.run_directory), [])
        self.path.write_text(self.path.read_text()+"\n")
        self.expect("another version")

    def test_other_level(self):
        self.seal("physically qualified")
        self.expect("evidence level differs")

    def test_execution_order_and_content(self):
        code = [c for c in self.executed["cells"] if c["cell_type"] == "code"]
        code[0]["execution_count"] = 7
        code[-1]["outputs"] = []
        self.seal()
        self.expect("not executed once and in order")
        self.expect("shows no figure")
        code[0]["source"] = ["pass"]
        self.seal()
        self.expect("executed cells differ")


if __name__ == "__main__":
    unittest.main()

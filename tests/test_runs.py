# SPDX-License-Identifier: GPL-3.0-only
"""Tests of the runner. They need the built environment (docs/EXECUTION.md)."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import nbformat

from gw_notebooks import environment, evidence, run

GOOD = """
from gw_notebooks import evidence
d = evidence.output_directory()
(d/"figures/a.svg").write_text("<svg/>")
evidence.write_metrics(d, level="numerical fixture", parameters={}, checks={"x": (VALUE, 1)})
"""


class TemporaryDirectory(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def notebook(self, *sources):
        path = self.root/"test.ipynb"
        cells = [nbformat.v4.new_code_cell(s) for s in sources]
        nbformat.write(nbformat.v4.new_notebook(cells=cells), path)
        return path

    def call(self, *sources, name="run"):
        command = [sys.executable, "-m", "gw_notebooks.run", str(self.notebook(*sources)),
                   str(self.root/name)]
        return subprocess.run(command, capture_output=True, text=True)

    def manifest(self, name="run"):
        return json.loads((self.root/name/evidence.MANIFEST).read_text())


class EvidenceTest(TemporaryDirectory):
    def setUp(self):
        super().setUp()
        self.run = self.root/"run"
        (self.run/"figures").mkdir(parents=True)
        (self.run/"figures/a.svg").write_text("<svg/>")
        (self.run/"executed.ipynb").write_text("{}")
        evidence.write_metrics(self.run, level="numerical fixture", parameters={}, checks={"x": (0, 1)})
        self.seal()

    def seal(self, **changes):
        manifest = {"schema": evidence.RUN_SCHEMA, "status": "completed", "network": "isolated",
                    "files_sha256": evidence.digests(self.run), **changes}
        (self.run/evidence.MANIFEST).write_text(json.dumps(manifest))

    def expect(self, text):
        self.assertIn(text, "\n".join(evidence.problems(self.run)))

    def test_valid_run(self):
        self.assertEqual(evidence.problems(self.run), [])

    def test_damaged_files(self):
        (self.run/"figures/a.svg").write_text("other")
        self.expect("changed file: figures/a.svg")
        (self.run/"figures/b.svg").write_text("new")
        self.expect("unrecorded file: figures/b.svg")
        (self.run/"executed.ipynb").unlink()
        self.expect("missing file: executed.ipynb")

    def test_recorded_outcome_is_recomputed(self):
        path = self.run/"metrics.json"
        path.write_text(path.read_text().replace('"value": 0.0', '"value": 2.0'))
        self.seal()
        self.expect("does not follow from value and limit")

    def test_status_network_and_figures(self):
        self.seal(status="failed", network="reachable")
        self.expect("run status is failed")
        self.expect("not isolated")
        (self.run/"figures/a.svg").unlink()
        self.seal()
        self.expect("no exported figure")

    def test_metrics_need_checks_and_a_level(self):
        for level, checks in (("planned", {"x": (0, 1)}), ("validated", {"x": (0, 1)}),
                              ("numerical fixture", {})):
            with self.assertRaises(ValueError):
                evidence.write_metrics(self.root, level=level, parameters={}, checks=checks)
        self.assertFalse(evidence.check(float("nan"), 1)["passed"])


class RunnerTest(TemporaryDirectory):
    def test_valid_run_and_existing_directory(self):
        done = self.call(GOOD.replace("VALUE", "0"))
        self.assertEqual(done.returncode, 0, done.stdout+done.stderr)
        before = evidence.digests(self.root/"run")
        self.assertEqual(self.call(GOOD.replace("VALUE", "0")).returncode, 2)
        self.assertEqual(evidence.digests(self.root/"run"), before)

    def test_stored_outputs_are_not_reused(self):
        path = self.notebook("raise ValueError", "print(1)")
        document = nbformat.read(path, as_version=4)
        stale = nbformat.v4.new_output("stream", name="stdout", text="stale")
        document.cells[1].update(execution_count=2, outputs=[stale])
        nbformat.write(document, path)
        command = [sys.executable, "-m", "gw_notebooks.run", str(path), str(self.root/"run")]
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 1)
        self.assertNotIn("stale", (self.root/"run/executed.ipynb").read_text())

    def test_failed_check_fails_the_run(self):
        self.assertEqual(self.call(GOOD.replace("VALUE", "2")).returncode, 1)
        self.assertEqual(self.manifest()["status"], "failed")

    def test_cell_error_is_recorded(self):
        self.assertEqual(self.call("raise ValueError('broken cell')").returncode, 1)
        self.assertIn("broken cell", self.manifest()["error"])

    def test_no_network_in_kernel_or_subprocess(self):
        probe = "import socket; socket.create_connection(('1.1.1.1', 53), 5)"
        self.assertEqual(self.call(probe).returncode, 1)
        self.assertIn("unreachable", self.manifest()["error"])
        child = f"import subprocess, sys; subprocess.run([sys.executable, '-c', {probe!r}], check=True)"
        self.assertEqual(self.call(child, name="child").returncode, 1)
        self.assertIn("CalledProcessError", self.manifest("child")["error"])

    def limited(self, source, **limits):
        """Run with other limits, in a process of its own because they are permanent."""
        code = ("import sys; from gw_notebooks import run; p = run.load_profile('cpu-smoke');"
                f"p.update({limits!r}); run.load_profile = lambda name: p;"
                "run.execute(sys.argv[1], sys.argv[2], 'cpu-smoke', 1)")
        subprocess.run([sys.executable, "-c", code, str(self.notebook(source)), str(self.root/"run")],
                       check=True, capture_output=True, timeout=100)
        return self.manifest()

    def test_time_limit(self):
        manifest = self.limited("import time; time.sleep(60)", wall_time_seconds=5)
        self.assertIn("Timeout", manifest["error"])
        self.assertLess(manifest["resources"]["wall_time_seconds"], 30)

    def test_memory_limit(self):
        manifest = self.limited("x = bytearray(2*1024**3)", address_space_bytes=2*1024**3)
        self.assertIn("MemoryError", manifest["error"])

    def test_profiles_have_no_fallback(self):
        for name in ("cuda", "rocm", "hpc", "unknown"):
            with self.assertRaises(RuntimeError):
                run.load_profile(name)


class EnvironmentTest(TemporaryDirectory):
    def test_every_commit_is_complete(self):
        environment.load_upstream()
        path = self.root/"upstream.json"
        path.write_text('{"repositories": {"GW-Core": {"commit": "main"}}}')
        with self.assertRaises(ValueError):
            environment.load_upstream(path)

    def test_data_with_another_digest_are_refused(self):
        content = b"orbit"
        item = {"source": self.root.as_uri()+"/",
                "sha256": {"a.oem": hashlib.sha256(content).hexdigest()}}
        (self.root/"a.oem").write_bytes(content)
        environment.fetch_data("set", item, self.root)
        target = self.root/"data/set/a.oem"
        self.assertEqual(target.read_bytes(), content)
        target.unlink()
        (self.root/"a.oem").write_bytes(b"another orbit")
        with self.assertRaisesRegex(RuntimeError, "pinned digest"):
            environment.fetch_data("set", item, self.root)
        self.assertFalse(target.exists())

    def test_changes_after_the_build_are_found(self):
        directory = self.root/"upstream"
        shutil.copytree(environment.checkout_directory(), directory, symlinks=True,
                        ignore=shutil.ignore_patterns("deps", "incremental"))
        environment.verify(directory)
        with open(directory/"GW-CPP/build/gw_cpp_benchmark", "ab") as stream:
            stream.write(b"x")
        with self.assertRaisesRegex(RuntimeError, "GW-CPP: build/gw_cpp_benchmark differs"):
            environment.verify(directory)
        with open(directory/"GW-Core/README.md", "a") as stream:
            stream.write("x")
        with self.assertRaisesRegex(RuntimeError, "GW-Core: modified source"):
            environment.verify(directory)


if __name__ == "__main__":
    unittest.main()

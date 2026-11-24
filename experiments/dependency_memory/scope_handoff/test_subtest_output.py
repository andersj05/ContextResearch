"""Check the recorder's public CLI on fixtures with a mixed verdict and a failure."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class RecorderTests(unittest.TestCase):
    def test_cli_keeps_parent_labels_skip_reasons_and_exit_status(self):
        source = """import unittest
from pathlib import Path
class Example(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ready = True
    def test_matrix(self):
        print("fixture output")
        self.assertTrue(Path("sample.py").is_file())
        with self.subTest("simple"):
            with self.subTest(mode="normal"):
                self.assertTrue(self.ready)
        data = [1]
        with self.subTest(value=data):
            data.append(2)
        with self.subTest("optional"):
            self.skipTest("backend absent")
    def test_failure(self):
        with self.subTest(mode="broken"):
            self.fail("observed mismatch")
"""
        cli = Path(__file__).resolve().parents[3] / "scripts/record_subtests.py"
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "sample.py").write_text(source, encoding="utf-8")
            def run(method):
                result = subprocess.run([sys.executable, "-I", str(cli), "--root", temp, "sample.Example." + method],
                                        capture_output=True, text=True, timeout=20)
                return result.returncode, json.loads(result.stdout)
            status, report = run("test_matrix")
            self.assertEqual(status, 0)
            self.assertEqual(report["events"][0]["contexts"],
                             [{"labels": ["simple"], "parameters": {}}, {"labels": [], "parameters": {"mode": "normal"}}])
            self.assertEqual(report["events"][-1]["reason"], "backend absent")
            self.assertEqual(report["events"][-2]["contexts"][0]["parameters"]["value"], [1])
            status, report = run("test_failure")
            self.assertEqual(status, 1)
            self.assertEqual(report["events"][0]["status"], "AssertionError")

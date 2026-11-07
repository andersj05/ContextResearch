"""Offline checks for evaluator separation and frozen intervention identity."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from . import controller
from .config import PACKAGE, ROOT
from .grading import production_path, tasks
from .harness import install_tools


class HarnessBoundaryTests(unittest.TestCase):
    def test_task_cohort_is_new_to_previous_pilot(self):
        old=json.loads((ROOT/'experiments/dependency_memory/codex_workflow/tasks.json').read_text(encoding='utf-8'))
        fresh=tasks()
        self.assertEqual(len(fresh),8)
        self.assertFalse({t['repo'] for t in fresh}&{t['repo'] for t in old})
        self.assertTrue(all(t['test_files'] for t in fresh))

    def test_production_filter_excludes_grader_and_traversal(self):
        task={'production_root':'src/demo'}
        for rel in ('tests/test_demo.py','src/demo/tests/test_demo.py','../src/demo/a.py','src/demoevil/a.py','/src/demo/a.py'):
            self.assertFalse(production_path(task,rel),rel)
        self.assertTrue(production_path(task,'src/demo/implementation.py'))

    def test_controller_still_matches_pre_intake_freeze(self):
        for rel,expected in json.loads((PACKAGE/'controller_freeze.json').read_text())['files'].items():
            self.assertEqual(hashlib.sha256((ROOT/rel).read_bytes()).hexdigest(),expected,rel)

    def test_standalone_receipt_matches_returned_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'module.py').write_text('def helper():\n return 2\ndef entry():\n return helper()\n')
            install_tools(root,'adaptive')
            p=subprocess.run([sys.executable,str(root/'.context-tool/reader.py'),'read','entry'],cwd=root,capture_output=True,check=True)
            packet=json.loads(p.stdout)
            receipt=json.loads((root/'.context-tool/calls.jsonl').read_text())
            self.assertEqual(packet['response_bytes'],len(p.stdout))
            self.assertEqual(receipt['response_bytes'],len(p.stdout))
            self.assertEqual(receipt['response_sha256'],hashlib.sha256(p.stdout).hexdigest())
            self.assertEqual(receipt['view'],'batch')


if __name__=='__main__': unittest.main()

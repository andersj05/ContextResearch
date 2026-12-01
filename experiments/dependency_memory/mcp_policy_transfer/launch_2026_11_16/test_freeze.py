import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from . import freeze


class FreezeTests(unittest.TestCase):
    def test_evaluator_success_cannot_qualify_actor(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'task-controls-scopefix/demo-public/record.json';path.parent.mkdir(parents=True)
            path.write_text(json.dumps({'passed':True,'execution_scope':'trusted_evaluator_only'}))
            with patch.object(freeze,'RUN',Path(d)),patch.object(freeze,'COHORT',[{'identity':'demo'}]):
                with self.assertRaisesRegex(ValueError,'Actor control'):freeze.assemble_controls()

    def test_missing_control_does_not_become_a_pass(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(freeze,'RUN',Path(d)),patch.object(freeze,'COHORT',[{'identity':'demo'}]):
                with self.assertRaises(FileNotFoundError):freeze.assemble_controls()


if __name__=='__main__':unittest.main()

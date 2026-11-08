"""Contract qualification, including independence from actor test edits."""
from pathlib import Path
import sys
import tempfile
import unittest
from . import fixture


class FixtureTests(unittest.TestCase):
    def test_public_base_passes_but_augmented_base_fails_and_reference_passes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            public = fixture.grade(sys.executable, fixture.install(root/'public'))
            base = fixture.grade(sys.executable, fixture.install(root/'base', trusted=True))
            reference = fixture.grade(sys.executable, fixture.install(root/'reference', trusted=True, reference=True))
        self.assertTrue(public['passed'])
        self.assertEqual(public['tests_run'], 3)
        self.assertFalse(base['passed'])
        self.assertEqual(base['tests_run'], 19)
        self.assertEqual(sum(row[1] != 'passed' for row in base['cases']), 6)
        self.assertTrue(reference['passed'])
        self.assertEqual(reference['tests_run'], 19)

    def test_actor_tests_cannot_weaken_the_fresh_production_grade(self):
        changes = [{'path': 'tests/test_contract.py', 'before': fixture.TRUSTED, 'after': ''},
                   {'path': 'run_tests.py', 'before': fixture.PUBLIC['run_tests.py'], 'after': 'raise SystemExit(0)'}]
        with tempfile.TemporaryDirectory() as temporary:
            folder = fixture.install(Path(temporary)/'candidate', trusted=True, changes=changes)
            result = fixture.grade(sys.executable, folder)
        self.assertFalse(result['passed'])
        self.assertEqual(result['tests_run'], 19)

    def test_reference_patch_applies_and_a_different_base_is_rejected(self):
        change = {'path': 'decoder.py', 'before': fixture.PUBLIC['decoder.py'],
                  'after': fixture.files(reference=True)['decoder.py']}
        with tempfile.TemporaryDirectory() as temporary:
            folder = fixture.install(Path(temporary)/'candidate', trusted=True, changes=[change])
            result = fixture.grade(sys.executable, folder)
            with self.assertRaises(ValueError):
                fixture.install(Path(temporary)/'wrong', changes=[dict(change, before='different source')])
        self.assertTrue(result['passed'])


if __name__ == '__main__':
    unittest.main()

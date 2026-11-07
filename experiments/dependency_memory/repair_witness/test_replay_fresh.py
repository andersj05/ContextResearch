"""The offline cohort adapter must retain exact changes and all modified tests."""
from pathlib import Path
import tempfile
import unittest
from . import replay_fresh as replay


class ReplayTests(unittest.TestCase):
    def setUp(self):
        parent = replay.ROOT / 'tmp';parent.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix='witness-replay-check-', dir=parent)
        self.root = Path(self.temporary.name).resolve();self.root.relative_to(parent.resolve())
        self.addCleanup(self.temporary.cleanup)

    def test_exact_before_images_and_line_endings_survive_patch_reconstruction(self):
        source = self.root / 'source.py';source.write_bytes(b'old\r\n')
        changes = [{'path': 'source.py', 'before': 'old\r\n', 'after': 'new\r\n'}]
        self.assertEqual(replay.apply_saved_changes(self.root, changes), ['source.py'])
        self.assertEqual(source.read_bytes(), b'new\r\n')
        with self.assertRaisesRegex(ValueError, 'before-image'):
            replay.apply_saved_changes(self.root, changes)

    def test_saved_changes_cannot_replace_the_pinned_wrapper_or_escape_the_copy(self):
        for name in ('.context-tool/test.py', '../outside.py', '.git/config'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                replay.apply_saved_changes(self.root, [{'path': name, 'before': None, 'after': 'changed'}])

    def test_all_present_modified_test_files_are_selected_without_evaluator_filenames(self):
        paths = ['tests/new_case.py', 'tests/changed.py', 'tests/public_unchanged.py',
                 'tests/data.txt', 'tests_extra/outside.py', 'src/code.py']
        for name in paths:
            path = self.root / name;path.parent.mkdir(parents=True, exist_ok=True);path.write_text('')
        applied = ['tests/new_case.py', 'tests/changed.py', 'tests/deleted.py',
                   'tests/data.txt', 'tests_extra/outside.py', 'src/code.py']
        self.assertEqual(replay.selected_actor_tests(self.root, applied, 'tests'),
                         ['tests/changed.py', 'tests/new_case.py'])


if __name__ == '__main__':
    unittest.main()

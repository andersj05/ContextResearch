"""Independent outcome fixtures and actual before/after Python execution."""
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from . import raw_witness as w

ROOT = Path(__file__).resolve().parents[3]
PYTHON = os.environ.get('CONTEXTRESEARCH_WITNESS_PYTHON', sys.executable)


def record(*states, **changes):
    return {'cases': [{'name': str(i), 'status': state} for i, state in enumerate(states)],
            'exit_code': 1 if 'failure' in states else 0, 'timed_out': False,
            'source_unchanged': True, 'inputs_unchanged': True, 'imports_verified': True, **changes}


class OutcomeTests(unittest.TestCase):
    def test_decisions_depend_on_both_source_versions(self):
        for before, after, expected in (
            (('failure', 'passed'), ('passed', 'passed'), 'witnessed_repair'),
            (('passed',), ('passed',), 'test_does_not_detect_original_bug'),
            (('failure',), ('failure',), 'repair_still_fails'),
            (('passed',), ('failure',), 'observed_regression')):
            with self.subTest(expected=expected):
                self.assertEqual(w.classify(record(*before), record(*after))['observation'], expected)

    def test_unknown_broken_and_mutated_runs_cannot_be_witnesses(self):
        for before in (record('failure', timed_out=True), record('failure', cases=None),
                       record('failure', source_unchanged=False), record('failure', imports_verified=False),
                       record('failure', inputs_unchanged=False), record('error', exit_code=1),
                       record('failure', exit_code=0), record('skipped'), record('invented')):
            with self.subTest(before=before):
                self.assertEqual(w.classify(before, record('passed'))['observation'], 'inconclusive')

    def test_case_changes_duplicate_names_and_skip_changes_cannot_be_witnesses(self):
        for after in (record('passed', 'passed'),
                      record('passed', cases=[{'name': 'different', 'status': 'passed'}]),
                      record('passed', cases=[{'name': '0', 'status': 'passed'}] * 2),
                      record('skipped')):
            self.assertEqual(w.classify(record('failure'), after)['observation'], 'inconclusive')

    def archive(self, entries):
        out = io.BytesIO()
        with tarfile.open(fileobj=out, mode='w') as archive:
            for name, raw, kind in entries:
                info = tarfile.TarInfo(name);info.type = kind;info.size = len(raw)
                archive.addfile(info, io.BytesIO(raw))
        return out.getvalue()

    def test_archive_rejects_traversal_links_duplicates_and_oversize(self):
        for entries in ([('../escape', b'x', tarfile.REGTYPE)],
                        [('C:/escape', b'x', tarfile.REGTYPE)],
                        [('source:stream', b'x', tarfile.REGTYPE)],
                        [('link', b'', tarfile.SYMTYPE)],
                        [('a', b'x', tarfile.REGTYPE), ('a', b'y', tarfile.REGTYPE)]):
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                w.archive_files(self.archive(entries))
        with patch.object(w, 'MAX_BYTES', 2), self.assertRaises(ValueError):
            w.archive_files(self.archive([('a', b'123', tarfile.REGTYPE)]))

    def test_source_roots_match_path_components_and_archive_bytes_are_exact(self):
        self.assertTrue(w.in_sources('src/lib/code.py', ['src/lib']))
        self.assertFalse(w.in_sources('src/library/code.py', ['src/lib']))
        raw = b'first\r\nsecond\n'
        self.assertEqual(w.archive_files(self.archive([('a.py', raw, tarfile.REGTYPE)])), {'a.py': raw})


class RepoFixture(unittest.TestCase):
    def setUp(self):
        parent = ROOT / 'tmp';parent.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix='repair-witness-test-', dir=parent)
        self.root = Path(self.temporary.name).resolve();self.root.relative_to(parent.resolve())
        self.addCleanup(self.temporary.cleanup)
        (self.root / 'src/demo').mkdir(parents=True)
        (self.root / 'src/demo/__init__.py').write_bytes(b'value = 1\r\n')
        (self.root / 'src/demo/deleted.py').write_text('old = True\n')
        (self.root / '.gitignore').write_text('.repair-witness/\n.context-tool/\n__pycache__/\n.pytest_cache/\n')
        self.local_git('init', '-q')
        self.local_git('add', '.')
        self.local_git('-c', 'user.name=Witness fixture', '-c', 'user.email=witness@example.invalid',
                       '-c', 'commit.gpgsign=false', 'commit', '-qm', 'baseline')

    def local_git(self, *arguments):
        result = subprocess.run(['git', '-c', 'safe.directory=' + self.root.as_posix(),
            '-c', 'core.autocrlf=false', '-c', 'core.hooksPath=', '-C', str(self.root), *arguments],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

class SnapshotTests(RepoFixture):
    def test_dirty_untracked_tests_are_identical_and_deleted_source_differs(self):
        (self.root / 'src/demo/__init__.py').write_bytes(b'value = 2\n')
        (self.root / 'src/demo/deleted.py').unlink()
        (self.root / 'test_new.py').write_text('assert True\n')
        before, after, metadata = w.paired_snapshots(self.root, 'HEAD', ['src/demo'])
        self.assertEqual(before['src/demo/__init__.py'], b'value = 1\r\n')
        self.assertEqual(after['src/demo/__init__.py'], b'value = 2\n')
        self.assertIn('src/demo/deleted.py', before);self.assertNotIn('src/demo/deleted.py', after)
        self.assertEqual(before['test_new.py'], after['test_new.py'])
        self.assertEqual(set(metadata['source_differences']), {'src/demo/__init__.py', 'src/demo/deleted.py'})

    def test_ignored_support_is_identical_and_old_output_is_never_recopied(self):
        (self.root / '.context-tool/witness/old').mkdir(parents=True)
        (self.root / '.context-tool/witness/old/data').write_text('excluded')
        (self.root / '.context-tool/test.py').write_text('support')
        before, after, _ = w.paired_snapshots(self.root, 'HEAD', ['src/demo'],
                                            ['.context-tool'], '.context-tool/witness')
        self.assertEqual(before['.context-tool/test.py'], after['.context-tool/test.py'])
        self.assertFalse(any('/witness/' in name for name in after))

    def test_bad_source_root_or_overlapping_output_is_rejected(self):
        for roots, out in ((['absent'], '.repair-witness'), (['src/demo'], 'src/demo/output'),
                           (['src/demo'], 'src'), (['../outside'], '.repair-witness')):
            with self.subTest(roots=roots, out=out), self.assertRaises(ValueError):
                w.paired_snapshots(self.root, 'HEAD', roots, output_root=out)

    def test_local_file_limits_and_escape_paths_are_rejected(self):
        with patch.object(w, 'MAX_BYTES', 1), self.assertRaises(ValueError):
            w.local_files(self.root, ['src/demo/__init__.py'], '.repair-witness')
        with self.assertRaises(ValueError):
            w.local_files(self.root, ['../outside'], '.repair-witness')


class ExecutionTests(RepoFixture):
    @classmethod
    def setUpClass(cls):
        probe = subprocess.run([PYTHON, '-c', 'import importlib.util; print(importlib.util.find_spec("pytest") is not None)'],
                               capture_output=True, text=True, timeout=20)
        cls.pytest_available = probe.returncode == 0 and probe.stdout.strip() == 'True'

    def setUp(self):
        if not self.pytest_available:
            self.skipTest('Real execution requires pytest; set CONTEXTRESEARCH_WITNESS_PYTHON to a pinned runtime')
        super().setUp()

    def evaluate(self, test, current='value = 2\n', **kwargs):
        (self.root / 'test_probe.py').write_text(test, encoding='utf-8')
        (self.root / 'src/demo/__init__.py').write_text(current, encoding='utf-8')
        return w.check(self.root, 'HEAD', ['src/demo'], ['-q', 'test_probe.py'],
                       modules=kwargs.pop('modules', ['demo']), python=PYTHON, **kwargs)

    def test_real_corrective_witness_preserves_the_working_tree(self):
        result = self.evaluate('import demo\ndef test_value():\n    assert demo.value == 2\n')
        self.assertEqual(result['observation'], 'witnessed_repair')
        self.assertEqual(result['records']['baseline']['case_counts'], {'failure': 1})
        self.assertEqual(result['records']['current']['case_counts'], {'passed': 1})
        self.assertEqual((self.root / 'src/demo/__init__.py').read_text(), 'value = 2\n')
        self.assertGreater(result['total_seconds'], 0)
        self.assertEqual(json.loads(Path(result['result_path']).read_text())['observation'], result['observation'])

    def test_real_irrelevant_test_does_not_establish_detection(self):
        result = self.evaluate('import demo\ndef test_value():\n    assert isinstance(demo.value, int)\n')
        self.assertEqual(result['observation'], 'test_does_not_detect_original_bug')

    def test_real_unfixed_bug_and_new_regression_remain_failures(self):
        result = self.evaluate('import demo\ndef test_value():\n    assert demo.value == 2\n', current='value = 1\n')
        self.assertEqual(result['observation'], 'repair_still_fails')
        result = self.evaluate('import demo\ndef test_value():\n    assert demo.value == 1\n')
        self.assertEqual(result['observation'], 'observed_regression')

    def test_real_collection_error_is_inconclusive(self):
        result = self.evaluate('import module_that_does_not_exist_for_witness\n')
        self.assertEqual(result['observation'], 'inconclusive')

    def test_real_source_or_test_mutation_is_inconclusive(self):
        for target in ('demo.__file__', '__file__'):
            with self.subTest(target=target):
                result = self.evaluate('import demo\nfrom pathlib import Path\ndef test_value():\n'
                                      f'    Path({target}).write_text("# changed")\n    assert True\n')
                self.assertEqual(result['observation'], 'inconclusive')

    def test_real_wrong_import_origin_cannot_manufacture_a_witness(self):
        result = self.evaluate('def test_value():\n    assert True\n', modules=['json'])
        self.assertEqual(result['observation'], 'inconclusive')
        self.assertFalse(result['records']['baseline']['imports_verified'])

    def test_real_timeout_stays_unknown_with_both_costs_recorded(self):
        result = self.evaluate('import time\ndef test_value():\n    time.sleep(10)\n', timeout=0.1)
        self.assertEqual(result['observation'], 'inconclusive')
        self.assertTrue(all(row['timed_out'] for row in result['records'].values()))
        self.assertGreater(result['total_seconds'], sum(row['seconds'] for row in result['records'].values()))

    def test_real_ignored_runner_is_copied_and_executed_in_each_copy(self):
        (self.root / '.context-tool').mkdir()
        (self.root / '.context-tool/test.py').write_text('import pytest,sys\nraise SystemExit(pytest.main(sys.argv[1:]))\n')
        result = self.evaluate('import demo\ndef test_value():\n    assert demo.value == 2\n',
                               runner='.context-tool/test.py', support=['.context-tool'])
        self.assertEqual(result['observation'], 'witnessed_repair')


if __name__ == '__main__':
    unittest.main()

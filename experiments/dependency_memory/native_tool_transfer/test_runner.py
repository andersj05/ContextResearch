"""Independent schedule, information access, repair replay and loss checks."""
from collections import Counter
import io
import hashlib
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from . import analysis, audit, common, grade, source, workflow


class RunnerTests(unittest.TestCase):
    def setUp(self):
        parent = common.ROOT / 'tmp'
        parent.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix='tool-transfer-', dir=parent)
        self.root = Path(self.temporary.name).resolve()
        self.addCleanup(self.temporary.cleanup)

    def cohort(self):
        return [{'id': 't' + str(i), 'repo': 'repo/' + str(i // 2), 'pr': i,
                 'prompt': 'Preserve the stated behavior.', 'regression_contract': ['source contract'],
                 'cross_definition': True, 'relationship': 'caller and callee'} for i in range(8)]

    def test_exact_allocation_has_balanced_serial_positions_and_reversed_pairs(self):
        cohort = self.cohort()
        rows = workflow.build_schedule(cohort)
        self.assertEqual(len({r['id'] for r in rows}), 64)
        self.assertEqual({(r['task_id'], r['arm'], r['repeat']) for r in rows},
            {(t['id'], a, r) for t in cohort for a in common.ARMS for r in (1, 2)})
        self.assertEqual(Counter((r['arm'], i % 4) for i, r in enumerate(rows)),
                         Counter({(a, p): 4 for a in common.ARMS for p in range(4)}))
        first = [r['task_id'] for r in rows[:32:4]]
        self.assertEqual(first, list(reversed([r['task_id'] for r in rows[32::4]])))
        for task in cohort:
            group = [r for r in rows if r['task_id'] == task['id']]
            self.assertEqual([r['arm'] for r in group[:4]], list(reversed([r['arm'] for r in group[4:]])))
            self.assertEqual(len({r['prompt_sha256'] for r in group if r['arm'] != 'native'}), 1)

    def test_cohort_enforces_new_repositories_and_no_reused_tasks(self):
        cohort = self.cohort()
        qualified = {'passed': True, 'tasks': [{'task_id': t['id'], 'passed': True} for t in cohort]}
        workflow.validate_cohort(cohort, qualified, [])
        with self.assertRaises(ValueError):
            workflow.validate_cohort(cohort, qualified, [cohort[0]])
        prior = [{'repo': 'repo/' + str(i), 'pr': 99} for i in range(3)]
        with self.assertRaises(ValueError):
            workflow.validate_cohort(cohort, qualified, prior)

    def test_native_installation_exposes_only_common_runtime_support(self):
        (self.root / 'pyproject.toml').write_text('[tool.pytest.ini_options]\n')
        bindings = workflow.install_tools({'modules': ['demo']}, self.root, 'native')
        self.assertIn('test.py', bindings)
        self.assertIn('config.json', bindings)
        for name in ('reader.py', 'engine.py', 'source_views.py', 'nav.py'):
            self.assertNotIn(name, bindings)
            self.assertFalse((self.root / '.context-tool' / name).exists())

    def test_real_installed_entry_exposes_fixed_cost_policy_and_literal_source(self):
        (self.root / 'pyproject.toml').write_text('[tool.pytest.ini_options]\n')
        code = 'def identity(value):\n    return value\n'
        (self.root / 'mod.py').write_text(code, encoding='utf-8', newline='\n')
        workflow.install_tools({'modules': ['demo']}, self.root, 'cost')
        index = workflow.nav.Index(self.root)
        target = next(key for key in index.symbols if 'identity' in key)
        result = common.run([str(common.PYTHON), '.context-tool/reader.py', 'read', target], self.root, 30)
        self.assertEqual(result['exit_code'], 0, result)
        packet = json.loads(result['stdout'])
        self.assertTrue(packet['root_complete'])
        self.assertIn(code, [item['text'] for item in packet['items']])
        calls = [json.loads(x) for x in (self.root / '.context-tool/calls.jsonl').read_text().splitlines()]
        self.assertEqual(calls[0]['mode'], 'cost')
        self.assertEqual(calls[0]['quality_weight'], 0)

    def test_native_source_and_spawn_work_through_real_guarded_test_entry(self):
        (self.root / 'demo').mkdir()
        (self.root / 'demo/__init__.py').write_text('')
        (self.root / 'pyproject.toml').write_text('[tool.pytest.ini_options]\naddopts=["--import-mode=importlib"]\n')
        workflow.install_tools({'modules': ['demo']}, self.root, 'native')
        result = common.run([str(common.PYTHON), '.context-tool/test.py', '-q',
                             '.context-tool/test_spawn_control.py'], self.root, 60)
        self.assertEqual(result['exit_code'], 0, result['stdout'] + result['stderr'])
        self.assertIn('1 passed', result['stdout'])

    def test_root_conftest_fixtures_are_visible_with_external_config_location(self):
        (self.root / 'demo').mkdir()
        (self.root / 'demo/__init__.py').write_text('')
        (self.root / 'pyproject.toml').write_text('[tool.pytest.ini_options]\n')
        (self.root / 'conftest.py').write_text('import pytest\n@pytest.fixture\ndef supplied():\n    return 23\n')
        (self.root / 'tests').mkdir()
        (self.root / 'tests/test_value.py').write_text('def test_value(supplied):\n    assert supplied == 23\n')
        workflow.install_tools({'modules': ['demo']}, self.root, 'native')
        result = common.run([str(common.PYTHON), '.context-tool/test.py', '-q', 'tests'], self.root, 60)
        self.assertEqual(result['exit_code'], 0, result['stdout'] + result['stderr'])
        self.assertIn('1 passed', result['stdout'])

    def test_source_metadata_plugin_starts_before_import_with_strict_warnings(self):
        (self.root / 'demo').mkdir()
        (self.root / 'demo/__init__.py').write_text('')
        (self.root / 'demo/plugin.py').write_text(
            "def pytest_addoption(parser):\n    parser.addoption('--demo-active',action='store_true')\n")
        (self.root / 'pyproject.toml').write_text(
            '[project]\nname="demo"\nlicense="MIT"\n'
            '[project.entry-points.pytest11]\ndemo="demo.plugin"\n'
            '[tool.pytest.ini_options]\nfilterwarnings=["error"]\n')
        (self.root / 'tests').mkdir()
        (self.root / 'tests/test_plugin.py').write_text(
            "from importlib.metadata import metadata,version\n"
            "def test_entrypoint_and_metadata(pytestconfig):\n"
            "    assert pytestconfig.getoption('--demo-active') is True\n"
            "    assert version('demo') == '0.0.0'\n"
            "    assert metadata('demo')['License-Expression'] == 'MIT'\n")
        task = {'modules': ['demo'], 'base': 'a' * 40, 'source_metadata': True,
                'source_metadata_version': '0.0.0', 'defer_source_import': True,
                'test_arguments': ['-p', 'demo', '--demo-active']}
        workflow.install_tools(task, self.root, 'native')
        result = common.run([str(common.PYTHON), '.context-tool/test.py', '-q', 'tests'], self.root, 60)
        self.assertEqual(result['exit_code'], 0, result['stdout'] + result['stderr'])
        self.assertIn('1 passed', result['stdout'])
        self.assertIn('SOURCE_ORIGINS', result['stdout'])

    def test_pristine_grade_applies_only_production_changes(self):
        (self.root / 'src/demo').mkdir(parents=True)
        path = self.root / 'src/demo/m.py'
        path.write_bytes(b'x = 1\r\n')
        (self.root / 'tests').mkdir()
        (self.root / 'tests/test_m.py').write_text('trusted')
        task = {'production_roots': ['src/demo']}
        changes = [{'path': 'src/demo/m.py', 'before': 'x = 1\r\n', 'after': 'x = 2\n'},
                   {'path': 'tests/test_m.py', 'before': 'trusted', 'after': 'weakened'}]
        self.assertEqual(grade.apply_changes(task, self.root, changes), ['src/demo/m.py'])
        self.assertEqual((self.root / 'tests/test_m.py').read_text(), 'trusted')
        with self.assertRaises(ValueError):
            grade.apply_changes(task, self.root, changes)
        self.assertFalse(grade.production_path(task, 'src/demo/../../../elsewhere'))

    def test_direct_and_ini_pytest_settings_are_preserved(self):
        for declared in ('[tool.pytest]', '[tool.pytest.ini_options]'):
            folder = self.root / str(len(list(self.root.iterdir())))
            folder.mkdir()
            (folder / 'pyproject.toml').write_text(declared + '\naddopts=["--tb=short"]\nxfail_strict=true\n')
            grade.install_test_wrapper({'modules': ['demo']}, folder)
            text = (folder / '.context-tool/pytest.ini').read_text()
            self.assertIn('--tb=short', text)
            self.assertIn('xfail_strict = true', text)

    def test_wrong_repair_is_retained_but_incomplete_accounting_stops(self):
        good = {'known_completion': True, 'helper_unchanged': True, 'policy_consistent': True,
                'errors': [], 'unsupported_items': [], 'success': False}
        self.assertTrue(workflow.continuation_allowed(good))
        for key, value in [('known_completion', False), ('helper_unchanged', False),
                           ('policy_consistent', False), ('errors', ['missing'])]:
            self.assertFalse(workflow.continuation_allowed({**good, key: value}))

    def make_archive(self, link='draft', file='pkg/data/draft/value.txt'):
        archive = self.root / 'source.tar.gz'
        with tarfile.open(archive, 'w:gz') as stream:
            member = tarfile.TarInfo(file)
            content = b'exact\r\nsource\x00'
            member.size = len(content)
            stream.addfile(member, io.BytesIO(content))
            member = tarfile.TarInfo('pkg/data/latest')
            member.type, member.linkname = tarfile.SYMTYPE, link
            stream.addfile(member)
        return archive

    def test_declared_internal_alias_preserves_raw_file_bytes(self):
        source.extract_source(self.make_archive(), self.root / 'out', [{'path': 'data/latest', 'target': 'draft'}])
        self.assertEqual((self.root / 'out/data/latest/value.txt').read_bytes(), b'exact\r\nsource\x00')
        self.assertEqual((self.root / 'out/data/draft/value.txt').read_bytes(), b'exact\r\nsource\x00')

    def test_undeclared_link_rejected_before_destination_creation(self):
        with self.assertRaises(ValueError):
            source.extract_source(self.make_archive(), self.root / 'out')
        self.assertFalse((self.root / 'out').exists())

    def test_declared_escaping_link_is_still_rejected(self):
        with self.assertRaises(ValueError):
            source.extract_source(self.make_archive('../../escape'), self.root / 'out',
                                  [{'path': 'data/latest', 'target': '../../escape'}])
        self.assertFalse((self.root / 'out').exists())

    def test_traversal_member_is_rejected_before_destination_creation(self):
        with self.assertRaises(ValueError):
            source.extract_source(self.make_archive(file='pkg/../escape'), self.root / 'out')
        self.assertFalse((self.root / 'out').exists())

    def test_gate_requires_whole_episode_quality_cost_and_accounting(self):
        tasks = [{'native': {'passes': 2}, 'bundle': {'passes': 2}} for _ in range(8)]
        self.assertTrue(analysis.gate(tasks, 'bundle', 'native', .84, 1.05, True, True)['efficiency_path'])
        self.assertFalse(analysis.gate(tasks, 'bundle', 'native', .84, 1.05, False, True)['efficiency_path'])
        self.assertFalse(analysis.gate(tasks, 'bundle', 'native', .90, 1.05, True, True)['efficiency_path'])
        tasks[0]['native']['passes'] = 0
        self.assertTrue(analysis.gate(tasks, 'bundle', 'native', 1.03, .97, True, True)['quality_path'])
        self.assertFalse(analysis.gate(tasks, 'bundle', 'native', 1.11, .97, True, True)['quality_path'])
        tasks[1]['bundle']['passes'] = 0
        tasks[2]['native']['passes'] = 0
        self.assertFalse(analysis.gate(tasks, 'bundle', 'native', 1.03, .97, True, True)['quality_path'])

    def test_failure_loss_boundary_matches_direct_utility_on_both_sides(self):
        boundary = analysis.loss_weight_boundary(100, -2)
        self.assertEqual(boundary['lower'], 50)
        self.assertGreater(100 + 49 * -2, 0)
        self.assertLessEqual(100 + 50 * -2, 0)
        self.assertEqual(analysis.loss_weight_boundary(-100, 2)['upper'], 50)
        self.assertEqual(analysis.loss_weight_boundary(1, 1)['condition'], 'no nonnegative lambda')
        self.assertEqual(analysis.loss_weight_boundary(0, 0)['condition'], 'all nonnegative lambda')

    def test_independent_packet_audit_preserves_raw_lines_and_reports_missing_versions(self):
        raw = b'# coding: latin-1\r\nlabel = "\xe9"\r\n'
        sha = hashlib.sha256(raw).hexdigest()
        versions = {('m.py', sha): raw}
        packet = {'budget_bytes': 1000, 'snapshot_sha256': 's', 'items': [
            {'path': 'm.py', 'source_sha256': sha, 'start_line': 2, 'end_line': 2,
             'text': 'label = "\u00e9"\r\n'}]}
        def receipt():
            encoded = workflow.exposure.bundle.nav.encode(packet)
            return {'response_sha256': hashlib.sha256(encoded).hexdigest(),
                    'response_bytes': len(encoded), 'snapshot_sha256': 's'}
        self.assertEqual(audit.verify_packet(packet, receipt(), versions)['verified_source_lines'], 1)
        self.assertEqual(len(audit.verify_packet(packet, receipt(), {})['intermediate_versions_not_reconstructed']), 1)
        packet['items'][0]['text'] = 'edited\r\n'
        with self.assertRaises(ValueError):
            audit.verify_packet(packet, receipt(), versions)

    def test_independent_usage_counts_cached_input_once_and_rejects_invalid_values(self):
        event = {'type': 'turn.completed', 'usage': {'input_tokens': 100, 'cached_input_tokens': 60, 'output_tokens': 20}}
        result = audit.independent_usage([event, event])
        self.assertEqual(result['total_tokens'], 240)
        self.assertEqual(result['uncached_input_plus_output'], 120)
        self.assertIsNone(audit.independent_usage([]))
        event['usage']['cached_input_tokens'] = 101
        with self.assertRaises(ValueError):
            audit.independent_usage([event])


if __name__ == '__main__':
    unittest.main()

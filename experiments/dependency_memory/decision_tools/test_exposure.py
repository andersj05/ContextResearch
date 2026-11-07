import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from . import bundle, exposure, probes


class ExposureTests(unittest.TestCase):
    def setUp(self):
        temporary_root = exposure.ROOT / 'tmp'
        temporary_root.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix='decision-exposure-test-', dir=temporary_root)
        self.root = Path(self.temporary.name).resolve()
        self.root.relative_to(temporary_root.resolve())
        self.addCleanup(self.temporary.cleanup)

    def test_original_fixtures_fail_and_references_pass_real_guarded_spawn_tests(self):
        with patch.object(exposure, 'PYTHON', Path(sys.executable)):
            for identity in exposure.IDENTITIES:
                for reference in (False, True):
                    folder = exposure.install_fixture(self.root / f'{identity}-{reference}', identity, reference)
                    result = exposure.run_local_tests(folder)
                    with self.subTest(identity=identity, reference=reference):
                        self.assertEqual(result['exit_code'], 0 if reference else 1, result['stderr'])
                        self.assertIn('test_spawned_worker', result['stderr'])
                        self.assertNotIn('ERROR', result['stderr'])

    def test_production_replay_cannot_replace_trusted_tests_or_public_model(self):
        folder = exposure.install_fixture(self.root / 'grade', 'planner')
        tests_before = (folder / 'tests/test_adapter.py').read_bytes()
        model_before = (folder / 'hypothesis-model.json').read_bytes()
        exposure.apply_production_changes(folder, [
            {'path': 'tests/test_adapter.py', 'after': ''},
            {'path': '.context-tool/test.py', 'after': 'raise SystemExit(0)'},
            {'path': 'hypothesis-model.json', 'after': '{}'},
            {'path': 'adapter.py', 'after': exposure.fixture('planner', True)['adapter.py']},
        ])
        self.assertEqual((folder / 'tests/test_adapter.py').read_bytes(), tests_before)
        self.assertEqual((folder / 'hypothesis-model.json').read_bytes(), model_before)
        self.assertEqual((folder / '.context-tool/test.py').read_text(encoding='utf-8'), exposure.TEST_WRAPPER)
        with patch.object(exposure, 'PYTHON', Path(sys.executable)):
            self.assertEqual(exposure.run_local_tests(folder)['exit_code'], 0)

    def test_candidate_paths_cannot_escape_independent_grade(self):
        with self.assertRaises(ValueError):
            exposure.apply_production_changes(self.root, [{'path': '../outside.py', 'after': 'bad'}])
        self.assertFalse((self.root.parent / 'outside.py').exists())

    def test_failed_integrity_or_unknown_completion_blocks_continuation(self):
        valid = {'known_completion': True, 'helper_unchanged': True, 'public_model_unchanged': True,
                 'unsupported_items': [], 'errors': [], 'trusted_patch_passed': False}
        self.assertTrue(exposure.continuation_allowed(valid))  # A wrong repair is retained, not retried.
        for key, value in (('known_completion', False), ('helper_unchanged', False),
                           ('public_model_unchanged', False), ('unsupported_items', ['mcp_tool_call']),
                           ('errors', [{'type': 'turn.failed'}])):
            with self.subTest(key=key):
                self.assertFalse(exposure.continuation_allowed({**valid, key: value}))

    def test_captured_source_requires_receipt_and_literal_source_match(self):
        folder = exposure.install_fixture(self.root / 'source', 'bundle')
        index = bundle.nav.Index(folder)
        packet, call = bundle.select(index, ['parse_text'], 'malformed whitespace input', detail='full')
        call.update(command='read', response_sha256=hashlib.sha256(bundle.nav.encode(packet)).hexdigest())
        events = [{'type': 'item.completed', 'item': {'type': 'command_execution', 'command': 'reader.py read parse_text',
                   'exit_code': 0, 'aggregated_output': bundle.nav.encode(packet).decode()}}]
        result = exposure.inspect_mechanism('bundle', [call], events, index.snapshot)
        self.assertTrue(result['mechanism_observed'])
        self.assertEqual(result['fully_captured_exact_reads'], 1)
        packet['items'][0]['text'] += '# fabricated source\n'
        call['response_sha256'] = hashlib.sha256(bundle.nav.encode(packet)).hexdigest()
        events[0]['item']['aggregated_output'] = bundle.nav.encode(packet).decode()
        tampered = exposure.inspect_mechanism('bundle', [call], events, index.snapshot)
        self.assertFalse(tampered['mechanism_observed'])
        self.assertTrue(tampered['source_capture_failures'])

    def test_planner_marker_alone_does_not_count_as_valid_plan(self):
        event = {'type': 'item.completed', 'item': {'type': 'command_execution', 'exit_code': 0,
                 'command': 'planner.py hypothesis-model.json --depth 2',
                 'aggregated_output': json.dumps({'version': probes.VERSION, 'policy': 'invented'})}}
        calls = [{'command': 'read', 'snapshot_sha256': 'base', 'response_sha256': 'absent'}]
        result = exposure.inspect_mechanism('planner', calls, [event], 'base')
        self.assertFalse(result['mechanism_observed'])
        expected = probes.plan(json.loads((exposure.PACKAGE / 'examples/complementary_contracts.json').read_text(encoding='utf-8')), depth=2)
        event['item']['aggregated_output'] = json.dumps(expected)
        accepted = exposure.inspect_mechanism('planner', calls, [event], 'base')
        self.assertTrue(accepted['mechanism_observed'])
        self.assertEqual(accepted['captured_initial_plans_matching_supplied_model'], 1)

    def fake_process(self, event, timed_out=False):
        class Process:
            pid, returncode = 12345, 0

            def __init__(process, *args, **kwargs):
                process.out = kwargs['stdout']

            def communicate(process, payload, timeout):
                process.out.write((json.dumps(event) + '\n').encode())
                process.out.flush()
                if timed_out:
                    raise subprocess.TimeoutExpired('offline fixture', timeout)

            def wait(process, timeout):
                process.returncode = -1
                return -1
        return Process

    def test_admitted_identity_cannot_be_executed_twice(self):
        event = {'type': 'turn.completed', 'usage': {'input_tokens': 40, 'cached_input_tokens': 20, 'output_tokens': 5}}
        destination = self.root / 'episode'
        with patch.object(exposure.subprocess, 'Popen', side_effect=self.fake_process(event)) as launch:
            first = exposure.execute('offline-fixture', self.root, 'test prompt', destination)
            self.assertTrue(first['known_completion'])
            self.assertEqual(first['usage']['total_tokens'], 45)
            with self.assertRaises(FileExistsError):
                exposure.execute('offline-fixture', self.root, 'test prompt', destination)
            self.assertEqual(launch.call_count, 1)

    def test_missing_usage_is_preserved_as_unknown(self):
        with patch.object(exposure.subprocess, 'Popen', side_effect=self.fake_process({'type': 'turn.completed'})):
            result = exposure.execute('offline-fixture', self.root, 'test', self.root / 'unknown')
        self.assertFalse(result['known_completion'])
        self.assertIsNone(result['usage'])
        self.assertTrue((self.root / 'unknown/admission.json').exists())

    def test_timeout_retains_usage_and_original_admission_without_relaunch(self):
        event = {'type': 'turn.completed', 'usage': {'input_tokens': 40, 'cached_input_tokens': 20, 'output_tokens': 5}}
        with patch.object(exposure.subprocess, 'Popen', side_effect=self.fake_process(event, timed_out=True)) as launch, \
             patch.object(exposure.subprocess, 'run') as terminate:
            result = exposure.execute('offline-fixture', self.root, 'test', self.root / 'timeout')
        self.assertTrue(result['timed_out'])
        self.assertFalse(result['known_completion'])
        self.assertEqual(result['usage']['total_tokens'], 45)
        self.assertEqual(launch.call_count, 1)
        self.assertEqual(terminate.call_args.args[0], ['taskkill', '/PID', '12345', '/T', '/F'])

    def test_local_timeout_retains_output_and_terminates_only_its_process_tree(self):
        from unittest.mock import Mock
        child = Mock(pid=23456, returncode=-1)
        child.communicate.side_effect = [subprocess.TimeoutExpired('local control', 1), ('partial output', 'test stuck')]
        kill = subprocess.CompletedProcess(['taskkill'], 0, 'terminated', '')
        with patch.object(exposure.subprocess, 'Popen', return_value=child), \
             patch.object(exposure.subprocess, 'run', return_value=kill) as terminate:
            record = exposure.bounded_local(['python', 'fixture.py'], self.root, 1)
        self.assertTrue(record['timed_out'])
        self.assertEqual(record['stdout'], 'partial output')
        self.assertEqual(record['stderr'], 'test stuck')
        self.assertEqual(record['termination']['exit_code'], 0)
        self.assertEqual(terminate.call_args.args[0], ['taskkill', '/PID', '23456', '/T', '/F'])


if __name__ == '__main__':
    unittest.main()

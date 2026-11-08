from datetime import timedelta
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

from . import deployment, telemetry
from .adapter import Emission, SourceTools
from . import test_adapter as fixture

SDK_AVAILABLE = importlib.util.find_spec('mcp') is not None


class JournalTests(unittest.TestCase):
    def setUp(self):
        temporary_root = deployment.ROOT / 'tmp'
        temporary_root.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix='source-journal-', dir=temporary_root)
        self.folder = Path(self.temp.name).resolve()
        self.folder.relative_to(temporary_root.resolve())
        self.addCleanup(self.temp.cleanup)
        self.repo = self.folder / 'repository'
        self.repo.mkdir()
        self.source = self.repo / 'example.py'
        self.source.write_text(fixture.SOURCE, encoding='utf-8', newline='\n')
        self.path = self.folder / 'journal.jsonl'

    def test_exact_responses_and_earlier_ledger_survive_later_source_changes(self):
        with telemetry.Journal(self.path, {'fixture': 'literal-source'}) as journal:
            tool = telemetry.RecordedSourceTools(SourceTools(self.repo), journal)
            first = tool.code_read(['parse'], support='none')
            self.source.write_text(fixture.SOURCE.replace('return result', 'return result.upper()'),
                                   encoding='utf-8', newline='\n')
            second = tool.code_read(['parse'], support='none')
        report = telemetry.inspect(self.path)
        self.assertEqual((report['requests'], report['responses'], report['errors']), (2, 2, 0))
        self.assertTrue(report['gracefully_closed'])
        self.assertFalse(report['delivery_verified'])
        responses = [json.loads(line) for line in self.path.read_text(encoding='utf-8').splitlines()
                     if json.loads(line)['kind'] == 'response']
        self.assertEqual([r['packet'] for r in responses], [first.text, second.text])
        self.assertEqual(responses[0]['receipt']['state_after'],
                         json.loads(json.dumps(first.receipt['state_after'])))
        self.assertNotEqual(responses[0]['receipt']['state_after'], responses[1]['receipt']['state_after'])
        self.assertEqual(responses[1]['receipt']['state_invalidated_files'], ['example.py'])

    def test_backend_error_is_recorded_and_does_not_prevent_next_valid_call(self):
        with telemetry.Journal(self.path, {}) as journal:
            tool = telemetry.RecordedSourceTools(SourceTools(self.repo), journal)
            with self.assertRaises(ValueError):
                tool.code_read(['missing_definition'])
            tool.code_map('parse')
        report = telemetry.inspect(self.path)
        self.assertEqual((report['requests'], report['responses'], report['errors']), (2, 1, 1))
        self.assertTrue(report['all_started_requests_reconciled'])

    def test_existing_journal_and_source_root_paths_are_preserved(self):
        self.path.write_bytes(b'prior evidence\n')
        with self.assertRaises(FileExistsError):
            telemetry.Journal(self.path, {})
        self.assertEqual(self.path.read_bytes(), b'prior evidence\n')
        for path in (self.path, self.repo / 'journal.jsonl'):
            with self.assertRaises(ValueError):
                deployment.deploy(self.repo / '.context-tool', self.repo, sys.executable,
                                  journal=path)
        self.assertFalse((self.repo / '.context-tool').exists())

    def test_recording_failure_prevents_further_backend_calls_and_keeps_pending_visible(self):
        class Backend:
            calls = 0
            def code_read(self):
                self.calls += 1
                return Emission('x' * 10000, {})
        backend = Backend()
        with telemetry.Journal(self.path, {}, max_bytes=1500) as journal:
            tool = telemetry.RecordedSourceTools(backend, journal)
            for _ in range(2):
                with self.assertRaises(telemetry.JournalUnavailable):
                    tool.code_read()
        self.assertEqual(backend.calls, 1)
        report = telemetry.inspect(self.path)
        self.assertEqual(report['pending_request_ids'], [0])
        self.assertFalse(report['all_started_requests_reconciled'])
        self.assertFalse(report['gracefully_closed'])

    def test_modified_record_is_detected(self):
        with telemetry.Journal(self.path, {'task': 'authored'}) as journal:
            telemetry.RecordedSourceTools(SourceTools(self.repo), journal).code_map()
        raw = self.path.read_bytes().replace(b'authored', b'modified', 1)
        self.path.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, 'hash differs'):
            telemetry.inspect(self.path)

    def test_instance_directory_keeps_exclusive_independent_records(self):
        with telemetry.Journal.in_directory(self.folder, {'source': 'fixture'}) as first:
            with telemetry.Journal.in_directory(self.folder, {'source': 'fixture'}) as second:
                self.assertNotEqual(first.path, second.path)
        records = [json.loads(path.read_text(encoding='utf-8').splitlines()[0])
                   for path in (first.path, second.path)]
        self.assertNotEqual(records[0]['metadata']['server_instance_id'],
                            records[1]['metadata']['server_instance_id'])
        for path in (first.path, second.path):
            self.assertTrue(telemetry.inspect(path)['gracefully_closed'])


@unittest.skipUnless(SDK_AVAILABLE, 'Optional MCP SDK is not installed in this interpreter')
class RecordedTransportTests(unittest.IsolatedAsyncioTestCase):
    setUp = JournalTests.setUp

    async def test_portable_sdk_responses_match_the_external_journal(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        result = deployment.deploy(self.repo / '.context-tool', self.repo,
                                   sys.executable, journal=self.path)
        startup = result['startup']
        params = StdioServerParameters(command=startup['command'], args=startup['args'],
                                       cwd=startup['cwd'])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=20)) as session:
                await session.initialize()
                catalog = await session.list_tools()
                self.assertEqual({tool.name for tool in catalog.tools}, {'code_map', 'code_read'})
                invalid = await session.call_tool('code_read', {'targets': 'parse'})
                self.assertTrue(invalid.isError)
                response = await session.call_tool('code_read', {'targets': ['parse']})
                self.assertFalse(response.isError)
                records = [json.loads(line) for line in self.path.read_text(encoding='utf-8').splitlines()]
                produced = [r for r in records if r['kind'] == 'response']
                self.assertEqual(len(produced), 1)
                self.assertEqual(produced[0]['packet'], response.content[0].text)
                self.assertGreater(produced[0]['receipt']['optimizer_states'], 0)
                self.assertEqual(telemetry.inspect(self.path)['responses'], 1)
        report = telemetry.inspect(self.path)
        # SDK validation precedes the backend wrapper, so the malformed request
        # is absent. Native-client events must cover that part of accounting.
        self.assertEqual(report['requests'], 1)
        self.assertTrue(report['all_started_requests_reconciled'])

    async def test_two_sdk_instances_keep_distinct_journals_and_range_ledgers(self):
        from contextlib import AsyncExitStack
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        journals = self.folder / 'journals'
        journals.mkdir()
        result = deployment.deploy(self.repo / '.context-tool', self.repo,
                                   sys.executable, journal_directory=journals)
        startup = result['startup']
        params = StdioServerParameters(command=startup['command'], args=startup['args'],
                                       cwd=startup['cwd'])
        async with AsyncExitStack() as stack:
            sessions = []
            for _ in range(2):
                read, write = await stack.enter_async_context(stdio_client(params))
                session = await stack.enter_async_context(ClientSession(read, write,
                    read_timeout_seconds=timedelta(seconds=20)))
                await session.initialize()
                sessions.append(session)
            first = await sessions[0].call_tool('code_read', {'targets': ['parse']})
            second = await sessions[1].call_tool('code_read', {'targets': ['parse']})
            again = await sessions[0].call_tool('code_read', {'targets': ['parse']})
            self.assertFalse(any(row.isError for row in (first, second, again)))
            self.assertEqual(first.content[0].text, second.content[0].text)
        paths = sorted(journals.glob('*.jsonl'))
        self.assertEqual(len(paths), 2)
        all_rows = [[json.loads(line) for line in p.read_text(encoding='utf-8').splitlines()] for p in paths]
        self.assertEqual(len({rows[0]['metadata']['pid'] for rows in all_rows}), 2)
        responses = [[r for r in rows if r['kind'] == 'response'] for rows in all_rows]
        self.assertEqual(sorted(map(len, responses)), [1, 2])
        for rows in responses:
            self.assertFalse(rows[0]['receipt']['state_before'].get('files'))
            if len(rows) == 2:
                self.assertTrue(rows[1]['receipt']['state_before']['files'])
        self.assertTrue(all(telemetry.inspect(p)['all_started_requests_reconciled'] for p in paths))


if __name__ == '__main__':
    unittest.main()

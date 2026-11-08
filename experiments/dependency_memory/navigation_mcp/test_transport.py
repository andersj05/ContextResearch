"""Actual SDK stdio discovery and calls; skipped without the optional SDK."""
import contextlib
from datetime import timedelta
import importlib.util
import json
from pathlib import Path
import sys
import unittest

from . import test_adapter as fixtures

ROOT, SOURCE = fixtures.ROOT, fixtures.SOURCE

SDK_AVAILABLE = importlib.util.find_spec('mcp') is not None
PROBE_RECORDS = []


@unittest.skipUnless(SDK_AVAILABLE, 'Optional MCP SDK is not installed in this interpreter')
class StdioTransportTests(unittest.IsolatedAsyncioTestCase):
    setUp = fixtures.SourceAdapterTests.setUp

    @contextlib.asynccontextmanager
    async def connection(self, enable_state=False):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        args = ['-m', 'experiments.dependency_memory.navigation_mcp.serve',
                '--root', str(self.root), '--mode', 'bundle']
        if enable_state:
            args.append('--enable-state')
        parameters = StdioServerParameters(command=sys.executable, args=args, cwd=str(ROOT))
        async with stdio_client(parameters) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=20)) as session:
                await session.initialize()
                yield session

    def one_packet(self, result):
        self.assertFalse(result.isError)
        self.assertIsNone(result.structuredContent)
        self.assertEqual(len(result.content), 1)
        self.assertEqual(result.content[0].type, 'text')
        text = result.content[0].text
        packet = json.loads(text)
        inner_bytes = len(text.encode('utf-8'))
        self.assertEqual(inner_bytes, packet['response_bytes'])
        self.assertLessEqual(inner_bytes, packet['budget_bytes'])
        # CallToolResult is still only part of a JSON-RPC response, not the
        # complete on-wire transport or model token count.
        result_bytes = len(result.model_dump_json(by_alias=True, exclude_none=True).encode('utf-8'))
        self.assertGreater(result_bytes, inner_bytes)
        PROBE_RECORDS.append({'command': packet['command'], 'inner_packet_bytes': inner_bytes,
            'call_tool_result_bytes': result_bytes, 'content_blocks': len(result.content),
            'duplicate_structured_content': result.structuredContent is not None,
            'snapshot_sha256': packet['snapshot_sha256']})
        return packet

    async def test_catalog_literal_read_and_edit_refusal(self):
        before = self.file.read_bytes()
        async with self.connection() as session:
            catalog = await session.list_tools()
            self.assertEqual({t.name for t in catalog.tools}, {'code_map', 'code_read'})
            for tool in catalog.tools:
                self.assertTrue(tool.annotations.readOnlyHint)
                self.assertFalse(tool.annotations.destructiveHint)
                self.assertFalse(tool.annotations.openWorldHint)
                self.assertNotIn('mode', tool.inputSchema['properties'])
                self.assertNotIn('root', tool.inputSchema['properties'])
                self.assertEqual(tool.inputSchema['properties']['max_bytes']['minimum'], 1200)
            mapped = self.one_packet(await session.call_tool('code_map', {'query': 'parse'}))
            identifier = mapped['items'][0]['id']
            packet = self.one_packet(await session.call_tool('code_read', {
                'targets': [identifier], 'expected_snapshot': mapped['snapshot_sha256']}))
            fixtures.SourceAdapterTests.literal(self, packet)
            self.assertTrue(packet['root_complete'])
            self.assertEqual(before, self.file.read_bytes())
            self.file.write_text(SOURCE + '\nEDITED = True\n', encoding='utf-8')
            stale = await session.call_tool('code_read', {'targets': [identifier],
                'expected_snapshot': mapped['snapshot_sha256']})
            self.assertTrue(stale.isError)
            self.assertIn('changed', stale.content[0].text)
            new_map = self.one_packet(await session.call_tool('code_map', {'query': 'parse'}))
            self.assertNotEqual(mapped['snapshot_sha256'], new_map['snapshot_sha256'])

    async def test_invalid_wire_arguments_are_rejected(self):
        async with self.connection() as session:
            for name, arguments in [
                ('code_map', {'offset': True}),
                ('code_map', {'max_bytes': '12000'}),
                ('code_map', {'max_bytes': 1199}),
                ('code_read', {'targets': []}),
                ('code_read', {'targets': ['parse'], 'detail': 'outline'}),
                ('code_read', {'targets': ['parse'], 'start_line': 0}),
                ('code_map', {'expected_snapshot': 'wrong'}),
            ]:
                with self.subTest(name=name, arguments=arguments):
                    response = await session.call_tool(name, arguments)
                    self.assertTrue(response.isError)

    async def test_state_tool_is_opt_in_over_real_transport(self):
        async with self.connection(enable_state=True) as session:
            catalog = await session.list_tools()
            self.assertEqual({t.name for t in catalog.tools}, {'code_map', 'code_read', 'code_state'})
            packet = self.one_packet(await session.call_tool('code_state', {'target': 'Box.put'}))
            self.assertTrue(any(row['symbol']['name'] == 'Box.dump' for row in packet['items']))
            self.assertEqual(self.file.read_text(encoding='utf-8'), SOURCE)


if __name__ == '__main__':
    unittest.main()

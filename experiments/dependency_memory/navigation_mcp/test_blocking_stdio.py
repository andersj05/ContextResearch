"""Independent SDK client against the serial stdio entry point."""
import contextlib
from datetime import timedelta
import io
import json
import sys
import unittest
from unittest.mock import patch

from . import test_transport
from .serve import create_server


class BlockingSdkClientTests(test_transport.StdioTransportTests):
    @contextlib.asynccontextmanager
    async def connection(self, enable_state=False):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        args = ['-m', 'experiments.dependency_memory.navigation_mcp.serve',
                '--root', str(self.root), '--mode', 'bundle', '--stdio-loop', 'blocking']
        if enable_state:
            args.append('--enable-state')
        parameters = StdioServerParameters(command=sys.executable, args=args, cwd=str(test_transport.ROOT))
        async with stdio_client(parameters) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=20)) as session:
                await session.initialize()
                yield session


@unittest.skipUnless(test_transport.SDK_AVAILABLE, 'Optional MCP SDK is not installed in this interpreter')
class BlockingProtocolTests(unittest.TestCase):
    setUp = test_transport.fixtures.SourceAdapterTests.setUp

    def initialize(self, version='2025-11-25'):
        return {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                'params': {'protocolVersion': version, 'capabilities': {},
                           'clientInfo': {'name': 'authored-check', 'version': '1'}}}

    def test_no_socketpair_or_event_loop_required_for_real_source_read(self):
        from . import blocking_stdio
        requests = [self.initialize(), {'jsonrpc': '2.0', 'method': 'notifications/initialized'},
            {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call',
             'params': {'name': 'code_read', 'arguments': {'targets': ['parse']}}}]
        incoming = io.BytesIO(b''.join(json.dumps(r).encode() + b'\n' for r in requests))
        outgoing = io.BytesIO()
        with patch('socket.socketpair', side_effect=AssertionError('Unexpected socket pair')):
            status = blocking_stdio.run(create_server(self.root), incoming, outgoing)
        replies = [json.loads(row) for row in outgoing.getvalue().splitlines()]
        self.assertEqual(status, 0)
        self.assertEqual([r['id'] for r in replies], [1, 2])
        self.assertFalse(replies[-1]['result']['isError'])
        self.assertIn('return result', replies[-1]['result']['content'][0]['text'])

    def test_lifecycle_capabilities_and_unknown_operations(self):
        from .blocking_stdio import Session
        session = Session(create_server(self.root))
        request = {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'}
        self.assertEqual(session.handle(request)['error']['code'], -32002)
        reply = session.handle(self.initialize('unsupported'))['result']
        self.assertNotEqual(reply['protocolVersion'], 'unsupported')
        self.assertEqual(set(reply['capabilities']), {'tools'})
        self.assertEqual(session.handle(request)['error']['code'], -32002)
        self.assertIsNone(session.handle({'jsonrpc': '2.0', 'method': 'notifications/initialized'}))
        self.assertEqual(len(session.handle(request)['result']['tools']), 2)
        self.assertEqual(session.handle({**request, 'method': 'resources/list'})['error']['code'], -32601)
        self.assertEqual(session.handle(self.initialize())['error']['code'], -32600)

    def test_invalid_frames_never_become_source_calls(self):
        from . import blocking_stdio
        data = b'{"jsonrpc":"2.0","id":1,"id":2}\nNaN\n\xff\n'
        outgoing = io.BytesIO()
        with patch('experiments.dependency_memory.navigation_mcp.serve.SourceTools.code_read',
                   side_effect=AssertionError('Invalid input ran a tool')):
            self.assertEqual(blocking_stdio.run(create_server(self.root), io.BytesIO(data), outgoing), 0)
        replies = [json.loads(row) for row in outgoing.getvalue().splitlines()]
        self.assertEqual([r['error']['code'] for r in replies], [-32700, -32700, -32700])

    def test_oversized_frame_closes_without_consuming_a_following_request(self):
        from . import blocking_stdio
        incoming = io.BytesIO(b'x' * (blocking_stdio.MAX_REQUEST_BYTES + 10) + b'\n' + json.dumps(self.initialize()).encode() + b'\n')
        outgoing = io.BytesIO()
        self.assertEqual(blocking_stdio.run(create_server(self.root), incoming, outgoing), 2)
        self.assertEqual(len(outgoing.getvalue().splitlines()), 1)
        self.assertTrue(incoming.read())


if __name__ == '__main__':
    unittest.main()

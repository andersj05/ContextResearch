"""Deployment checks keep repository modules out of the server import path."""
from datetime import timedelta
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

from . import deployment

SDK_AVAILABLE = importlib.util.find_spec('mcp') is not None


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        temporary_root = deployment.ROOT / 'tmp'
        temporary_root.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix='mcp-deployment-', dir=temporary_root)
        self.folder = Path(self.temp.name).resolve()
        self.folder.relative_to(temporary_root.resolve())
        self.addCleanup(self.temp.cleanup)
        self.repo = self.folder / 'repository'
        self.repo.mkdir()
        (self.repo / 'example.py').write_bytes(b'def target():\n    return 17\n')
        self.output = self.repo / '.context-tool' / 'source-mcp'

    def test_manifest_covers_exact_copy_and_contains_only_allowlisted_code(self):
        result = deployment.deploy(self.output, self.repo, sys.executable)
        found = {p.relative_to(self.output).as_posix() for p in self.output.rglob('*') if p.is_file()}
        self.assertEqual(found, set(result['copied_files_sha256']) | {'deployment.json'})
        for relative, expected in result['copied_files_sha256'].items():
            self.assertEqual(deployment.sha((self.output / relative).read_bytes()), expected)
        for relative in deployment.FILES:
            self.assertEqual((self.output / deployment.BASE / relative).read_bytes(),
                             (deployment.ROOT / deployment.BASE / relative).read_bytes())
        self.assertEqual(result['startup']['args'][0], '-I')
        self.assertEqual((self.repo / 'example.py').read_bytes(), b'def target():\n    return 17\n')
        self.assertFalse(any('test_' in name or 'results/' in name for name in found))

    def test_existing_destination_is_never_modified(self):
        self.output.mkdir(parents=True)
        marker = self.output / 'keep.txt'
        marker.write_bytes(b'keep')
        with self.assertRaises(FileExistsError):
            deployment.deploy(self.output, self.repo, sys.executable)
        self.assertEqual(list(self.output.iterdir()), [marker])
        self.assertEqual(marker.read_bytes(), b'keep')

    def test_configuration_is_fixed_before_startup(self):
        with self.assertRaises(ValueError):
            deployment.deploy(self.output, self.repo, sys.executable, mode='native')
        self.assertFalse(self.output.exists())
        result = deployment.deploy(self.output, self.repo, sys.executable, mode='reader', enable_state=True)
        self.assertEqual(result['mode'], 'reader')
        self.assertEqual(result['startup']['args'][-1], '--enable-state')


@unittest.skipUnless(SDK_AVAILABLE, 'Optional MCP SDK is not installed in this interpreter')
class DeployedTransportTests(unittest.IsolatedAsyncioTestCase):
    setUp = DeploymentTests.setUp

    async def test_deployed_server_ignores_poisoned_cwd_and_pythonpath(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        # These names collide with the frozen modules' standalone fallbacks.
        # If imported they create a marker before failing the server startup.
        marker = self.repo / 'IMPORTED_REPOSITORY_SOURCE'
        poison = ('from pathlib import Path\n' + f'Path({str(marker)!r}).write_text("executed")\n'
                  'raise RuntimeError("repository source imported")\n')
        for name in ('nav.py', 'source_views.py', 'sitecustomize.py'):
            (self.repo / name).write_text(poison, encoding='utf-8')
        (self.repo / 'experiments').mkdir()
        (self.repo / 'experiments' / '__init__.py').write_text(poison, encoding='utf-8')
        result = deployment.deploy(self.output, self.repo, sys.executable)
        startup = result['startup']
        # Deliberately hostile import context: actual isolation is checked,
        # rather than merely asserting the presence of a configuration flag.
        params = StdioServerParameters(command=startup['command'], args=startup['args'],
            cwd=str(self.repo), env={'PYTHONPATH': str(self.repo)})
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=20)) as session:
                await session.initialize()
                catalog = await session.list_tools()
                self.assertEqual({tool.name for tool in catalog.tools}, {'code_map', 'code_read'})
                response = await session.call_tool('code_read', {'targets': ['example.py:target']})
                self.assertFalse(response.isError)
                packet = json.loads(response.content[0].text)
                self.assertTrue(packet['root_complete'])
                self.assertIn('return 17', ''.join(item.get('text', '') for item in packet['items']))
        self.assertFalse(marker.exists())


if __name__ == '__main__':
    unittest.main()

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from .adapter import SourceTools, bundle, nav
from .index import ProtocolIndex

ROOT = Path(__file__).resolve().parents[3]
SOURCE = '''raise RuntimeError("repository source must never run")

def clean(value):
    """Normalize a café label."""
    return value.strip()

def parse(value):
    if not isinstance(value, str):
        raise TypeError("string required")
    result = clean(value)
    if not result:
        raise ValueError("Malformed input")
    return result

class Box:
    def put(self, value):
        self.items.append(value)

    def dump(self):
        return list(self.items)
'''


class SourceAdapterTests(unittest.TestCase):
    def setUp(self):
        temporary_root = ROOT / 'tmp'
        temporary_root.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix='navigation-mcp-', dir=temporary_root)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.file = self.root / 'example.py'
        self.file.write_text(SOURCE, encoding='utf-8', newline='\n')
        self.tool = SourceTools(self.root)

    def packet(self, emission, budget=12000):
        packet = json.loads(emission.text)
        raw = emission.text.encode('utf-8')
        self.assertEqual(packet['response_bytes'], len(raw))
        self.assertEqual(emission.receipt['packet_bytes'], len(raw))
        self.assertEqual(emission.receipt['packet_sha256'], hashlib.sha256(raw).hexdigest())
        self.assertLessEqual(len(raw), budget)
        return packet

    def literal(self, packet):
        for item in packet['items']:
            if not item.get('text'):
                continue
            raw = (self.root / item['path']).read_bytes()
            self.assertEqual(item['source_sha256'], hashlib.sha256(raw).hexdigest())
            lines = raw.decode('utf-8').splitlines(keepends=True)
            self.assertEqual(item['text'], ''.join(lines[item['start_line']-1:item['end_line']]))

    def test_parses_without_executing_and_preserves_source_files(self):
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        mapped = self.packet(self.tool.code_map('parse'))
        identifier = mapped['items'][0]['id']
        packet = self.packet(self.tool.code_read([identifier]))
        self.literal(packet)
        self.assertTrue(packet['root_complete'])
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_all_three_policies_match_existing_implementation(self):
        index = nav.Index(self.root)
        for mode in ('reader', 'cost', 'bundle'):
            for support in ('auto', 'none'):
                with self.subTest(mode=mode, support=support):
                    expected, _ = bundle.select(index, ['parse'], 'malformed input',
                        mode=mode, support=support == 'auto')
                    with patch('experiments.dependency_memory.navigation_mcp.adapter.ProtocolIndex', return_value=index):
                        actual = SourceTools(self.root, mode).code_read(['parse'],
                            'malformed input', support=support)
                    self.assertEqual(nav.encode(expected).decode('utf-8'), actual.text)

    def test_read_ledger_invalidates_after_edit_and_deleted_file(self):
        first = self.tool.code_read(['parse'], support='none')
        self.assertIn('example.py', first.receipt['state_after']['files'])
        self.file.write_text(SOURCE.replace('return result', 'return result.upper()'), encoding='utf-8')
        second = self.tool.code_read(['parse'], support='none')
        self.assertEqual(second.receipt['state_invalidated_files'], ['example.py'])
        self.assertNotEqual(first.receipt['state_after'], second.receipt['state_after'])
        self.file.unlink()
        mapped = self.tool.code_map()
        self.assertEqual(mapped.receipt['state_invalidated_files'], ['example.py'])
        self.assertEqual(mapped.receipt['state_after']['files'], {})

    def test_stale_snapshot_refuses_without_advancing_ledger(self):
        first = self.tool.code_read(['parse'])
        old = self.packet(first)['snapshot_sha256']
        before = self.tool._ledger
        self.file.write_text(SOURCE + '\nNEW_CONSTANT = 1\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.tool.code_read(['parse'], expected_snapshot=old)
        self.assertIs(before, self.tool._ledger)
        self.assertNotEqual(old, self.packet(self.tool.code_map())['snapshot_sha256'])

    def test_mapping_does_not_count_signatures_as_complete_source(self):
        emission = self.tool.code_map('parse')
        self.assertTrue(self.packet(emission)['items'])
        self.assertEqual(emission.receipt['state_after']['files'], {})

    def test_state_view_is_explicit_and_does_not_fill_read_ledger(self):
        with self.assertRaisesRegex(ValueError, 'not enabled'):
            self.tool.code_state('Box.put')
        emission = SourceTools(self.root, enable_state=True).code_state('Box.put')
        packet = self.packet(emission)
        self.assertTrue(any(row['symbol']['name'] == 'Box.dump' for row in packet['items']))
        self.assertEqual(emission.receipt['state_after']['files'], {})
        for row in packet['items']:
            for access in row['accesses']:
                self.assertIn(access['text'], SOURCE)

    def test_packet_budget_and_continuation_remain_explicit(self):
        self.file.write_text('def long_function():\n' + ''.join(
            f'    value_{i} = "café \\\"quoted\\\""\n' for i in range(300)) + '    return 1\n',
            encoding='utf-8')
        packet = self.packet(self.tool.code_read(['long_function'], max_bytes=2800), 2800)
        self.assertTrue(packet.get('truncated'))
        self.literal(packet)
        self.assertTrue(any(item.get('next_start_line') for item in packet['items']))
        for item in packet['items']:
            if item.get('next_start_line'):
                following = self.packet(self.tool.code_read(['long_function'],
                    max_bytes=6000, start_line=item['next_start_line']), 6000)
                self.literal(following)
                self.assertEqual(following['items'][0]['start_line'], item['next_start_line'])

    def test_invalid_requests_are_rejected_before_indexing(self):
        calls = [
            lambda: self.tool.code_map(offset=True),
            lambda: self.tool.code_map(offset=-1),
            lambda: self.tool.code_map(max_bytes=1199),
            lambda: self.tool.code_map(max_bytes=2_000_001),
            lambda: self.tool.code_map(query='x' * 8193),
            lambda: self.tool.code_read('parse'),
            lambda: self.tool.code_read([]),
            lambda: self.tool.code_read(['parse'] * 13),
            lambda: self.tool.code_read([None]),
            lambda: self.tool.code_read(['']),
            lambda: self.tool.code_read(['parse'], start_line=True),
            lambda: self.tool.code_read(['parse'], start_line=0),
            lambda: self.tool.code_read(['parse'], detail='outline'),
            lambda: self.tool.code_read(['parse'], support='required'),
            lambda: self.tool.code_map(expected_snapshot='invalid'),
        ]
        with patch('experiments.dependency_memory.navigation_mcp.adapter.ProtocolIndex',
                   side_effect=AssertionError('Invalid request reached indexing')):
            for call in calls:
                with self.subTest(call=calls.index(call)), self.assertRaises(ValueError):
                    call()

    def test_selectors_cannot_read_another_root(self):
        with self.assertRaises(ValueError):
            self.tool.code_read(['../outside.py:secret'])
        with self.assertRaises(TypeError):
            self.tool.code_read(['parse'], root=str(self.root.parent))
        with self.assertRaises(TypeError):
            self.tool.code_read(['parse'], mode='reader')

    def test_index_enumeration_matches_original_with_and_without_git_listing(self):
        from types import SimpleNamespace
        import subprocess
        for name in ('excluded.py', '.private.py', 'notes.txt'):
            (self.root/name).write_text('def excluded(): pass\n', encoding='utf-8')
        fake_probe = SimpleNamespace(returncode=0, stdout=str(self.root).encode())
        fake_listing = SimpleNamespace(returncode=0,
            stdout=b'example.py\0.private.py\0notes.txt\0../outside.py\0example.py\0')
        for git in (True, False):
            with self.subTest(git=git):
                side_effect = [fake_probe, fake_listing] if git else OSError('Git unavailable')
                with patch('subprocess.run', side_effect=side_effect):
                    original = nav.Index(self.root)
                side_effect = [fake_probe, fake_listing] if git else OSError('Git unavailable')
                with patch('subprocess.run', side_effect=side_effect) as process:
                    changed = ProtocolIndex(self.root)
                    self.assertTrue(all(call.kwargs['stdin'] == subprocess.DEVNULL
                        for call in process.call_args_list))
                self.assertEqual(original.snapshot, changed.snapshot)
                self.assertEqual(original.enumeration, changed.enumeration)
                self.assertEqual(set(original.symbols), set(changed.symbols))

    def test_real_git_listing_keeps_tracked_ignored_and_untracked_rules(self):
        import os
        import subprocess
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1',
                   GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='safe.directory',
                   GIT_CONFIG_VALUE_0=self.root.as_posix())
        def git(*args):
            return subprocess.run(['git', *args], cwd=self.root, env=env,
                stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=10)
        git('init', '-q')
        (self.root / '.gitignore').write_text('ignored.py\ntracked.py\n', encoding='utf-8')
        (self.root / 'ignored.py').write_text('def ignored(): pass\n', encoding='utf-8')
        (self.root / 'tracked.py').write_text('def tracked(): pass\n', encoding='utf-8')
        git('add', '-f', 'tracked.py')
        before = Path.cwd()
        with patch.dict(os.environ, env):
            index = ProtocolIndex(self.root)
        self.assertEqual(Path.cwd(), before)
        self.assertEqual(index.enumeration, 'git tracked and untracked nonignored files')
        names = {(symbol.path, symbol.qualname) for symbol in index.symbols.values()}
        self.assertIn(('example.py', 'parse'), names)
        self.assertIn(('tracked.py', 'tracked'), names)
        self.assertNotIn(('ignored.py', 'ignored'), names)


if __name__ == '__main__':
    unittest.main()

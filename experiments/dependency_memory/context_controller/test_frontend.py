"""Offline checks for the later CLI adapter; not part of the frozen intervention."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.context_reader import normalize_args


class ConvenientFrontendTest(unittest.TestCase):
    def test_argument_position_preserves_source_and_policy(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / 'repo with spaces'
            folder.mkdir()
            (folder / 'sample.py').write_text('def helper():\n    return 2\n\ndef entry():\n    return helper()\n', encoding='utf-8')
            prefix = [sys.executable, str(ROOT / 'scripts/context_reader.py')]
            global_args = ['--root', str(folder), '--mode', 'adaptive', '--max-bytes', '12000']
            read_args = ['read', 'entry', '--question', 'helper behavior']
            results = [subprocess.run(prefix + args, capture_output=True, check=True)
                       for args in (global_args + read_args, read_args + global_args)]
            packets = [json.loads(r.stdout) for r in results]
            for packet in packets:
                packet['index'].pop('seconds')
                packet.pop('response_bytes')
            self.assertEqual(packets[0], packets[1])
            self.assertEqual(packets[0]['selection']['mode'], 'adaptive')
            self.assertIn('return helper()', packets[0]['items'][0]['text'])

    def test_question_value_is_not_reinterpreted_as_global_option(self):
        args = ['read', 'entry', '--question', '--mode', '--max-bytes=5000']
        self.assertEqual(normalize_args(args), ['--max-bytes=5000', 'read', 'entry', '--question', '--mode'])

    def test_option_terminator_is_preserved(self):
        args = ['read', '--', '--mode', 'batch']
        self.assertEqual(normalize_args(args), args)

    def test_bad_symbol_still_returns_error(self):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/context_reader.py'),
                                     'read', 'missing', '--root', folder], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('Unknown symbol', json.loads(result.stdout)['error'])


if __name__ == '__main__':
    unittest.main()

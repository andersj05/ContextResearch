"""Positive controls against falsely reporting access denial."""
from pathlib import Path
import tempfile
import unittest
from .boundary_probe import denied_read, denied_write


class BoundaryProbeTests(unittest.TestCase):
    def test_missing_file_does_not_count_as_denied_access(self):
        with tempfile.TemporaryDirectory() as folder:
            result = denied_read(Path(folder) / 'missing')
        self.assertFalse(result['denied'])
        self.assertEqual(result['error'], 'FileNotFoundError')

    def test_readable_canary_is_reported_as_accessible(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'canary'
            path.write_text('authored canary', encoding='utf-8')
            self.assertFalse(denied_read(path)['denied'])

    def test_writable_canary_is_reported_as_accessible(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'canary'
            path.write_text('authored canary\n', encoding='utf-8')
            self.assertFalse(denied_write(path)['denied'])
            self.assertIn('authored boundary probe', path.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()

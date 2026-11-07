"""Raw object framing and independent real-Git export-conversion checks."""
from pathlib import Path
import unittest
from unittest.mock import patch
from . import raw_git, test_witness


OID = b'a' * 40


class FramingTests(unittest.TestCase):
    def test_tree_rejects_symlinks_traversal_duplicates_and_limits(self):
        valid = b'100644 blob ' + OID + b' 3\tfile.py\0'
        self.assertEqual(raw_git.parse_tree(valid), ([('file.py', OID, 3)], []))
        for bad in (valid[:-1], valid + valid, valid.replace(b'file.py', b'../file.py'),
                    valid.replace(b'100644', b'120000'), valid.replace(OID, b'z' * 40)):
            with self.subTest(raw=bad), self.assertRaises(ValueError):
                raw_git.parse_tree(bad)
        with patch.object(raw_git.witness, 'MAX_BYTES', 2), self.assertRaises(ValueError):
            raw_git.parse_tree(valid)

    def test_batch_keeps_binary_and_line_endings_and_rejects_bad_framing(self):
        payload = b'a\r\nb\0\n'
        entries = [('data', OID, len(payload))]
        raw = OID + b' blob 6\n' + payload + b'\n'
        self.assertEqual(raw_git.parse_batch(raw, entries), {'data': payload})
        for bad in (raw[:-1], raw + b'x', raw.replace(b'blob 6', b'blob 5'), raw.replace(OID, b'b' * 40)):
            with self.subTest(raw=bad), self.assertRaises(ValueError):
                raw_git.parse_batch(bad, entries)

    def test_gitlinks_are_explicit_and_are_not_read_as_blobs(self):
        raw = b'160000 commit ' + OID + b' -\tvendor/other\0'
        self.assertEqual(raw_git.parse_tree(raw), ([], ['vendor/other']))


class GitTests(test_witness.RepoFixture):
    def test_raw_blobs_ignore_export_and_eol_attributes(self):
        raw = b'value = 1\n# $Format:%H$\n'
        (self.root / 'src/demo/__init__.py').write_bytes(raw)
        (self.root / 'src/demo/deleted.py').write_bytes(b'old = True\n')
        (self.root / '.gitattributes').write_bytes(
            b'*.py text eol=crlf\nsrc/demo/__init__.py export-subst\nsrc/demo/deleted.py export-ignore\n')
        self.local_git('add', '--all')
        self.local_git('-c', 'user.name=Witness fixture', '-c', 'user.email=witness@example.invalid',
                       '-c', 'commit.gpgsign=false', 'commit', '-qm', 'Export attributes')
        self.local_git('config', 'core.autocrlf', 'true')
        committed, gitlinks = raw_git.read_commit(self.root, 'HEAD')
        self.assertEqual(committed['src/demo/__init__.py'], raw)
        self.assertEqual(committed['src/demo/deleted.py'], b'old = True\n')
        self.assertFalse(gitlinks)
        # The archive is an independent negative control: it transforms or
        # excludes these bytes, so merely parsing archive output cannot pass.
        archived = raw_git.witness.archive_files(raw_git.witness.git(self.root, 'archive', 'HEAD'))
        self.assertNotEqual(archived.get('src/demo/__init__.py'), raw)
        self.assertNotIn('src/demo/deleted.py', archived)

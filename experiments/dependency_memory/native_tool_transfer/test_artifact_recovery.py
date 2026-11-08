import unittest

from .artifact_recovery import classify, CACHE_PREFIX, ORIGINAL_DIFF


class ArtifactRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.task = {'repo': 'agronholm/typeguard', 'production_roots': ['src/typeguard']}
        self.cache = CACHE_PREFIX + '3.11/cache.0.db'
        self.binary = {'binary_sha256': '1' * 64}

    def test_only_new_untracked_nonproduction_cache_is_eligible(self):
        self.assertEqual(classify(self.task, {}, {self.cache: self.binary}, {}), [self.cache])
        for before, tracked in [({self.cache: 'old text'}, {}),
                                ({self.cache: {'binary_sha256': '2' * 64}}, {}),
                                ({}, {self.cache: {}})]:
            with self.subTest(before=before, tracked=tracked), self.assertRaises(ValueError):
                classify(self.task, before, {self.cache: self.binary}, tracked)

    def test_other_repo_and_binary_locations_still_stop(self):
        wrong_task = {**self.task, 'repo': 'python-attrs/attrs'}
        with self.assertRaises(ValueError):
            classify(wrong_task, {}, {self.cache: self.binary}, {})
        for path in ['src/typeguard/data.db', 'tests/data.db',
                     CACHE_PREFIX + '../data.db', '/outside.db']:
            with self.subTest(path=path), self.assertRaises(ValueError):
                classify(self.task, {}, {path: self.binary}, {})

    def test_unchanged_binary_assets_and_text_changes_are_unaffected(self):
        before = {'asset.dat': self.binary, 'src/typeguard/example.py': 'old\n'}
        after = {'asset.dat': self.binary, 'src/typeguard/example.py': 'new\n'}
        self.assertEqual(classify(self.task, before, after, {}), [])
        self.assertEqual(ORIGINAL_DIFF(before, after)[0], [
            {'path': 'src/typeguard/example.py', 'before': 'old\n', 'after': 'new\n'}])

    def test_filter_preserves_all_noncache_text_changes(self):
        before = {'src/typeguard/example.py': 'old\n', 'tests/test_x.py': 'old test\n'}
        after = {'src/typeguard/example.py': 'new\n', 'tests/test_x.py': 'new test\n',
                 self.cache: self.binary, CACHE_PREFIX + 'CACHEDIR.TAG': 'Signature\n'}
        approved = classify(self.task, before, after, {})
        changes, _ = ORIGINAL_DIFF(before, {k: v for k, v in after.items() if k not in approved})
        self.assertEqual({c['path'] for c in changes}, {
            'src/typeguard/example.py', 'tests/test_x.py', CACHE_PREFIX + 'CACHEDIR.TAG'})


if __name__ == '__main__':
    unittest.main()

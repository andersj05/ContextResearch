"""Independent invariants for the context view and evidence accounting."""
import ast
import unittest
import json
from pathlib import Path
import tempfile

from .context_tool import source_view, groups
from .runner import parse_events, diff
from .config import ROOT


class ContextTests(unittest.TestCase):
    def test_decorators_defaults_and_transitive_calls_survive(self):
        source = 'import functools\nA=3\nUNUSED=99\ndef deco(f):\n return f\ndef helper(x):\n return x+A\n@deco\ndef target(x=A):\n return helper(x)\ndef unrelated():\n return 123\n'
        view = source_view(source, ['target'])
        self.assertIsNone(view['fallback_reason'])
        compact = ''.join(x['text'] for x in view['excerpts'])
        before, after = {}, {}
        exec(source, before)
        exec(compact, after)
        self.assertEqual(before['target'](), after['target']())
        self.assertNotIn('unrelated', after)
        self.assertNotIn('UNUSED', after)

    def test_class_base_and_module_initialization_survive(self):
        source = 'V=2\nclass Base:\n def f(self): return V\nclass Child(Base):\n pass\ninstance=Child()\ndef target(): return instance.f()\ndef other(): return 9\n'
        view = source_view(source, ['target'])
        namespace = {}
        exec(''.join(x['text'] for x in view['excerpts']), namespace)
        self.assertEqual(namespace['target'](), 2)
        self.assertEqual(set(view['selected_symbols']), {'Base', 'Child', 'target'})

    def test_full_source_on_uncertainty(self):
        samples = [('def f():\n return globals()\n', ['f']), ('from x import *\ndef f(): pass\n', ['f']), ('def f(): pass\n', ['missing']), ('if True:\n def f(): pass\n', ['f'])]
        for source, roots in samples:
            with self.subTest(source=source):
                view = source_view(source, roots)
                self.assertTrue(view['fallback_reason'])
                self.assertEqual(''.join(x['text'] for x in view['excerpts']), source)

    def test_grouping_never_pairs_dependency_chain(self):
        source = 'def a(): return 1\ndef b(): return a()\ndef c(): return 2\n'
        result = groups(source, ['a', 'b', 'c'])
        self.assertEqual(sorted(r for g in result['groups'] for r in g), ['a', 'b', 'c'])
        self.assertFalse(any('a' in g and 'b' in g for g in result['groups']))

    def test_ranges_retain_original_line_identity(self):
        source = 'def unused():\n return 0\n\n@staticmethod\ndef kept():\n return 7\n'
        view = source_view(source, ['kept'])
        self.assertEqual(view['excerpts'][0]['start_line'], 4)
        self.assertEqual(view['excerpts'][0]['text'], ''.join(source.splitlines(keepends=True)[3:6]))
        ast.parse(view['excerpts'][0]['text'])


class EvidenceTests(unittest.TestCase):
    def parse(self, events):
        parent = ROOT / 'tmp'
        parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as directory:
            path = Path(directory) / 'events.jsonl'
            path.write_text(''.join(json.dumps(e) + '\n' for e in events))
            return parse_events(path)

    def test_usage_subsets_are_not_double_counted(self):
        result = self.parse([{'type': 'turn.completed', 'usage': {'input_tokens': 100, 'cached_input_tokens': 60, 'output_tokens': 20, 'reasoning_output_tokens': 10}}])
        self.assertEqual(result['usage']['total_tokens'], 120)
        self.assertEqual(result['usage']['uncached_input_plus_output'], 60)

    def test_missing_usage_is_not_zero(self):
        for event in ({'type': 'turn.failed'}, {'type': 'turn.completed'}, {'type': 'turn.completed', 'usage': {}}):
            self.assertIsNone(self.parse([event])['usage'])

    def test_invalid_cache_counter_is_rejected(self):
        with self.assertRaises(ValueError):
            self.parse([{'type': 'turn.completed', 'usage': {'input_tokens': 10, 'cached_input_tokens': 11, 'output_tokens': 0}}])

    def test_patch_includes_added_and_deleted_files(self):
        changes, patch = diff({'gone.py': 'gone\n', 'keep.py': 'same\n'}, {'new.py': 'new\n', 'keep.py': 'same\n'})
        self.assertEqual({c['path'] for c in changes}, {'gone.py', 'new.py'})
        self.assertIn('--- /dev/null', patch)
        self.assertIn('+++ /dev/null', patch)


if __name__ == '__main__':
    unittest.main()

"""Navigation invariants with independent source fixtures and CLI checks."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from .nav import Index, bounded, encode


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.fixture_root = Path(__file__).resolve().parents[3] / 'tmp/code-navigation-tests'
        self.fixture_root.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=self.fixture_root)
        self.root = Path(self.temp.name).resolve()
        self.addCleanup(self.cleanup_fixture)

    def cleanup_fixture(self):
        if not self.root.is_relative_to(self.fixture_root.resolve()):
            raise ValueError('Fixture cleanup escaped its dedicated root')
        self.temp.cleanup()

    def put(self, path, text):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8', newline='\n')

    def index(self, **kwargs):
        return Index(self.root, **kwargs)

    def edges(self, index, selector):
        return {index.symbols[e['to']].qualname for e in index.outgoing[index.select(selector)]}

    def test_relative_import_alias_and_transitive_reverse_trace(self):
        self.put('pkg/__init__.py', '')
        self.put('pkg/a.py', 'def target(): return 7\n')
        self.put('pkg/b.py', 'from .a import target as t\ndef middle(): return t()\n')
        self.put('pkg/c.py', 'from . import b\ndef caller(): return b.middle()\n')
        i = self.index()
        incoming = [x for x in i.impact('target')['items'] if x['direction'] == 'incoming']
        self.assertEqual({x['name']: x['distance'] for x in incoming}, {'middle': 1, 'caller': 2})

    def test_package_reexport_and_src_layout(self):
        self.put('src/pkg/__init__.py', 'from .impl import target\n')
        self.put('src/pkg/impl.py', 'def target(): return 3\n')
        self.put('consumer.py', 'from pkg import target\ndef use(): return target()\n')
        i = self.index()
        self.assertEqual(self.edges(i, 'use'), {'target'})

    def test_parameter_shadowing_does_not_link_unrelated_global(self):
        self.put('a.py', 'def helper(): pass\ndef f(helper): return helper()\n')
        i = self.index()
        self.assertEqual(self.edges(i, 'f'), set())
        self.assertEqual(i.unresolved[i.select('f')][0]['expression'], 'helper')

    def test_enclosing_local_binding_is_not_resolved_as_global(self):
        self.put('a.py', 'def helper(): pass\ndef outer(helper):\n def inner(): return helper()\n return inner()\n')
        i = self.index()
        self.assertEqual(self.edges(i, 'outer.inner'), set())
        self.assertEqual(self.edges(i, 'outer'), {'outer.inner'})

    def test_rebound_import_is_not_claimed_as_resolved(self):
        self.put('a.py', 'def target(): pass\n')
        self.put('b.py', 'from a import target\ntarget = unknown\ndef f(): return target()\n')
        self.put('c.py', 'from a import target\ndef local_import():\n from elsewhere import target\n return target()\ndef global_write():\n global target\n target = lambda: 4\n return target()\n')
        i = self.index()
        self.assertEqual(self.edges(i, 'f'), set())
        self.assertEqual(self.edges(i, 'local_import'), set())
        self.assertEqual(self.edges(i, 'global_write'), set())

    def test_conditional_definition_is_navigable_without_full_file_dump(self):
        self.put('a.py', 'if True:\n def target(): return 3\n' + '\n'.join('def unused%d(): return %d' % (n, n) for n in range(100)))
        i = self.index()
        result = bounded(i.context(['target']), 3000)
        self.assertIn('conditional_definition', result['items'][0]['warnings'])
        self.assertNotIn('unused99', result['items'][0]['text'])
        self.assertLess(len(encode(result)), 3000)

    def test_duplicate_definitions_require_explicit_map_id(self):
        self.put('a.py', 'if True:\n def f(): return 1\nelse:\n def f(): return 2\n')
        i = self.index()
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            i.select('f')
        ids = [x['id'] for x in i.map('f')['items']]
        self.assertEqual(len(ids), 2)
        self.assertEqual(i.select(ids[0]), ids[0])

    def test_methods_retain_class_header_and_resolve_self_call(self):
        self.put('a.py', 'class Thing:\n def first(self): return self.second()\n def second(self): return 2\n')
        i = self.index()
        self.assertEqual(self.edges(i, 'Thing.first'), {'Thing.second'})
        r = i.context(['Thing.first'])
        self.assertIn('class_header', {x['role'] for x in r['items']})

    def test_context_includes_referenced_module_bindings(self):
        self.put('a.py', 'BASE = 2\nRATE = BASE + 1\nUNUSED = 77\ndef f(): return RATE\n')
        result = self.index().context(['f'])
        text = ''.join(x['text'] for x in result['items'])
        self.assertIn('BASE = 2', text)
        self.assertIn('RATE = BASE + 1', text)
        self.assertNotIn('UNUSED', text)

    def test_cycle_terminates_and_never_duplicates_symbols(self):
        self.put('a.py', 'def first(): return second()\ndef second(): return first()\n')
        i = self.index()
        self.assertEqual(len(i.walk([i.select('first')], depth=8)), 2)
        r = i.context(['first'], depth=8)
        self.assertEqual(len([x for x in r['items'] if x['role'] in {'requested', 'dependency'}]), 2)

    def test_unicode_complete_response_budget_and_source_pagination(self):
        self.put('a.py', 'def long_function():\n' + ''.join('    x%d = "\u03bb\u732b"\n' % n for n in range(200)) + '    return x199\n')
        i = self.index()
        r = bounded(i.context(['long_function']), 3000)
        self.assertEqual(r['response_bytes'], len(encode(r)))
        self.assertLessEqual(len(encode(r)), 3000)
        first = r['items'][0]
        self.assertIsNotNone(first['next_start_line'])
        again = bounded(i.context(['long_function'], start_line=first['next_start_line']), 3000)
        self.assertNotEqual(first['text'], again['items'][0]['text'])
        source_lines = i.files['a.py']['lines']
        self.assertEqual(first['text'], ''.join(source_lines[first['start_line']-1:first['end_line']]))

    def test_map_pagination_preserves_ranking_without_duplicates(self):
        self.put('a.py', '\n'.join('def symbol%d(): return %d' % (n, n) for n in range(30)))
        i = self.index()
        page = bounded(i.map('symbol', limit=30), 2500)
        self.assertTrue(all('symbol' in x['matched_terms'] for x in page['items']))
        second = bounded(i.map('symbol', limit=30, offset=page['next_offset']), 2500)
        self.assertFalse({x['id'] for x in page['items']} & {x['id'] for x in second['items']})
        self.assertEqual(page['next_offset'], len(page['items']))

    def test_tests_distinguish_reference_path_from_text_coincidence(self):
        self.put('a.py', 'def target(): return 3\ndef wrapper(): return target()\n')
        self.put('tests/test_a.py', 'from a import target, wrapper\ndef test_direct(): assert target() == 3\ndef test_indirect(): assert wrapper() == 3\ndef test_text(): assert "target"\n')
        r = self.index().tests('target')
        confidence = {x['name']: x['confidence'] for x in r['items']}
        self.assertEqual(confidence['test_direct'], 'static_reference_path')
        self.assertEqual(confidence['test_indirect'], 'static_reference_path')
        self.assertEqual(confidence['test_text'], 'text_match_only')

    def test_batch_keeps_dependent_edits_together_and_deduplicates_source(self):
        self.put('a.py', 'def validate(): return 1\ndef first(): return validate()\ndef second(): return validate()\ndef third(): return first()\n')
        i = self.index()
        r = i.batch(['first', 'second', 'third'], max_batch_size=3)
        groups = [{i.symbols[x].qualname for x in g} for g in r['coordination_groups']]
        self.assertIn({'first', 'third'}, groups)
        self.assertEqual(len(r['items']), 1)
        b = r['items'][0]
        self.assertLess(b['selected_source_bytes_shared'], b['selected_source_bytes_read_separately'])

    def test_batch_does_not_split_connected_unit_to_satisfy_size(self):
        self.put('a.py', 'def a(): return 1\ndef b(): return a()\ndef c(): return b()\n')
        r = self.index().batch(['a', 'b', 'c'], max_batch_size=2)
        self.assertEqual(len(r['items']), 1)
        self.assertTrue(r['items'][0]['exceeds_requested_batch_size'])

    def test_source_is_not_executed_and_dynamic_calls_remain_uncertain(self):
        self.put('a.py', 'raise RuntimeError("MUST NOT RUN")\ndef f(name): return globals()[name]()\n')
        i = self.index()
        self.assertIn('dynamic_lookup_or_execution', i.brief(i.select('f'))['warnings'])

    def test_changed_file_changes_snapshot_and_hash(self):
        self.put('a.py', 'def f(): return 1\n')
        a = self.index()
        self.put('a.py', 'def f(): return 2\n')
        b = self.index()
        self.assertNotEqual(a.snapshot, b.snapshot)
        self.assertNotEqual(a.files['a.py']['sha256'], b.files['a.py']['sha256'])

    def test_parse_errors_size_limits_and_hidden_files_are_disclosed(self):
        self.put('bad.py', 'def unfinished(')
        self.put('good.py', 'def good(): return 1\n')
        self.put('huge.py', '#' * 200)
        self.put('.hidden.py', 'def secret(): pass\n')
        i = self.index(max_file_bytes=100)
        self.assertEqual(set(i.files), {'good.py'})
        self.assertEqual({x['reason'] for x in i.skipped}, {'SyntaxError', 'file_size_limit'})

    def test_file_count_bound_is_reported(self):
        for n in range(3):
            self.put(f'm{n}.py', f'def f{n}(): return {n}\n')
        i = self.index(max_files=2)
        self.assertEqual(len(i.files), 2)
        self.assertTrue(i.limit_hit)

    def test_invalid_source_selector_cannot_escape_root(self):
        self.put('a.py', 'def f(): pass\n')
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            self.index().select('../outside.py:secret')

    def test_cli_rejects_stale_snapshot_and_emits_bounded_json(self):
        self.put('a.py', 'def f(): return 1\n')
        tool = Path(__file__).with_name('nav.py')
        p = subprocess.run([sys.executable, str(tool), '--root', str(self.root), 'map', '--query', 'f', '--max-bytes', '2000'], capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertLessEqual(len(p.stdout), 2000)
        j = json.loads(p.stdout)
        self.put('a.py', 'def f(): return 2\n')
        q = subprocess.run([sys.executable, str(tool), '--root', str(self.root), '--expected-snapshot', j['snapshot_sha256'], 'context', 'f'], capture_output=True)
        self.assertEqual(q.returncode, 2)
        self.assertIn('Source changed', q.stderr.decode())


if __name__ == '__main__':
    unittest.main()

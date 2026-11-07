"""Source-fidelity, quality-objective and information-state invariants."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from . import controller as c


class FineViewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def index(self, files):
        for relative, text in files.items():
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
        return c.nav.Index(self.root)

    def assert_exact_packet(self, index, packet, budget):
        self.assertLessEqual(len(c.nav.encode(packet)), budget)
        self.assertEqual(packet['response_bytes'], len(c.nav.encode(packet)))
        for item in packet['items']:
            if 'text' in item:
                self.assertEqual(item['text'], c.source(index, item['path'], item['start_line'], item['end_line']))
                self.assertEqual(item['source_sha256'], index.files[item['path']]['sha256'])

    def test_reader_is_unchanged_default_operation(self):
        index = self.index({'m.py': 'def helper(x):\n    return x + 1\n\ndef entry(x):\n    return helper(x)\n'})
        packet, _ = c.select(index, ['entry'], mode='reader')
        expected = c.nav.bounded(index.context([index.select('entry')], depth=1, limit=12), 12000)
        self.assertEqual(packet, expected)

    def test_every_emitted_range_is_exact_unicode_source(self):
        index = self.index({'m.py': 'LIMIT = 4\n\ndef helper(x):\n    if x is None:\n        return "café ☃"\n    return str(x)\n\ndef entry(x):\n    return helper(x)[:LIMIT]\n'})
        for budget in (1200, 2500, 6000, 12000):
            with self.subTest(budget=budget):
                packet, _ = c.select(index, ['entry'], 'None conversion', max_bytes=budget)
                self.assert_exact_packet(index, packet, budget)

    def test_finer_views_exist_for_large_definition(self):
        lines = ['def route(value):', '    if value is None:', '        return 0']
        lines += [f'    unrelated_{i} = value + {i}' for i in range(70)]
        lines += ['    return value']
        index = self.index({'m.py': '\n'.join(lines) + '\n'})
        _, variants = c.view_ranges(index, index.select('route'), 'None input')
        by_name = {v['name']: c.line_set(v['ranges']) for v in variants}
        self.assertTrue({'signature', 'outline', 'focus', 'full'} <= set(by_name))
        self.assertLess(len(by_name['outline']), len(by_name['full']))
        self.assertIn(2, by_name['outline'])
        self.assertIn(3, by_name['outline'])

    def test_quality_penalty_changes_actual_selected_source(self):
        body = '\n'.join(f'    data_{i} = value + {i}' for i in range(25))
        index = self.index({'m.py': f'def helper(value):\n{body}\n    return value\n\ndef entry(value):\n    return helper(value)\n',
                            'tests/test_m.py': 'from m import entry\n\ndef test_empty():\n    assert entry(0) == 0\n'})
        cheap, a = c.select(index, ['entry'], 'empty input', mode='cost')
        careful, b = c.select(index, ['entry'], 'empty input')
        self.assertLess(b['uncovered_evidence_score'], a['uncovered_evidence_score'])
        self.assertNotEqual([x['text'] for x in cheap['items']], [x['text'] for x in careful['items']])
        self.assertIn('assert entry(0) == 0', ''.join(x['text'] for x in careful['items']))

    def test_multi_line_assertion_needs_all_its_lines(self):
        index = self.index({'test_m.py': 'def test_case():\n    assert (\n        1 + 1\n        == 2\n    )\n'})
        identifier = index.select('test_case')
        units = c.evidence_units(index, identifier, '')
        assertion = next(u for u in units if u.kind == 'assertion')
        self.assertEqual((assertion.start, assertion.end), (2, 5))
        groups, _ = c.components(index, [identifier], '', {'test_m.py': {1, 2}})
        smallest = min(groups[0]['variants'], key=lambda v: len(c.line_set(v['ranges'])))
        self.assertLess(smallest['coverage'], 1)

    def test_guards_include_else_and_finally(self):
        index = self.index({'m.py': 'def operation(x):\n    try:\n        if x:\n            return 1\n        else:\n            return 2\n    finally:\n        close()\n'})
        units = c.evidence_units(index, index.select('operation'), '')
        guards = c.line_set([(u.start, u.end) for u in units if u.kind == 'guard'])
        self.assertTrue({2, 3, 5, 7} <= guards)

    def test_import_constants_and_parent_header_are_available(self):
        index = self.index({'m.py': 'import math\nLIMIT = 3\nclass Service:\n    def run(self, value):\n        return math.ceil(value) + LIMIT\n'})
        packet, _ = c.select(index, ['Service.run'], 'rounding')
        text = ''.join(x['text'] for x in packet['items'])
        self.assertIn('import math', text)
        self.assertIn('LIMIT = 3', text)
        self.assertIn('class Service:', text)

    def test_source_is_parsed_never_executed(self):
        sentinel = self.root / 'executed.txt'
        text = 'from pathlib import Path\nPath(' + repr(str(sentinel)) + ').write_text("bad")\ndef entry():\n    return 1\n'
        index = self.index({'m.py': text})
        c.select(index, ['entry'])
        self.assertFalse(sentinel.exists())

    def test_state_contains_only_emitted_ranges_and_invalidates_edits(self):
        index = self.index({'m.py': 'def entry(x):\n    return x + 1\n', 'other.py': 'def other():\n    return 2\n'})
        packet, _ = c.select(index, ['entry'])
        state = c.update_state(index, {}, packet)
        self.assertNotIn('other.py', state['files'])
        known, invalid = c.valid_seen(index, state)
        self.assertEqual(known['m.py'], {1, 2})
        self.assertEqual(invalid, [])
        (self.root / 'm.py').write_text('def entry(x):\n    return x + 2\n')
        changed = c.nav.Index(self.root)
        known, invalid = c.valid_seen(changed, state)
        self.assertNotIn('m.py', known)
        self.assertEqual(invalid, ['m.py'])

    def test_seen_support_can_be_deferred_but_requested_header_is_returned(self):
        index = self.index({'m.py': 'def helper(x):\n    return x + 1\n\ndef entry(x):\n    return helper(x)\n'})
        first, _ = c.select(index, ['helper'], detail='full')
        state = c.update_state(index, {}, first)
        packet, audit = c.select(index, ['entry'], state=state)
        self.assertGreater(audit['known_source_lines'], 0)
        self.assertIn('def entry(x):', ''.join(i['text'] for i in packet['items']))
        self.assertEqual(next(v['view'] for v in packet['views'] if 'helper' in v['symbol']), 'deferred')

    def test_joint_contract_loss_requires_both_endpoints(self):
        groups = [dict(id='a', priority=1, roots=[], full_bytes=100, variants=[{'coverage': 0}, {'coverage': 1}]),
                  dict(id='b', priority=1, roots=['a'], full_bytes=100, variants=[{'coverage': 0}, {'coverage': 1}])]
        self.assertEqual(c.losses(groups, (1, 1))[0], 0)
        self.assertGreater(c.losses(groups, (1, 0))[0], 1)

    def test_public_tests_and_bounded_support_pool(self):
        code = ''.join(f'def h{i}(x):\n    return x + {i}\n\n' for i in range(12))
        code += 'def entry(x):\n    return ' + ' + '.join(f'h{i}(x)' for i in range(12)) + '\n'
        index = self.index({'m.py': code, 'tests/test_m.py': 'from m import entry\ndef test_entry():\n    assert entry(0) == 66\n'})
        rows, limited = c.support_candidates(index, [index.select('entry')], '')
        self.assertLessEqual(len(rows), 8)
        self.assertTrue(limited)
        self.assertTrue(any(r['role'] == 'public_test' for r in rows))

    def test_overlapping_requested_ranges_emit_each_line_once(self):
        index = self.index({'m.py': 'class Service:\n    def run(self):\n        return 1\n'})
        packet, _ = c.select(index, ['Service', 'Service.run'])
        ranges = [set(range(x['start_line'], x['end_line'] + 1)) for x in packet['items']]
        self.assertEqual(sum(map(len, ranges)), len(set().union(*ranges)))

    def test_options_preserve_question_values_and_terminator(self):
        self.assertEqual(c.normalize_args(['read', 'x', '--question', '--mode', '--max-bytes=5000']),
                         ['--max-bytes=5000', 'read', 'x', '--question', '--mode'])
        self.assertEqual(c.normalize_args(['read', '--', '--mode', 'quality']), ['read', '--', '--mode', 'quality'])

    def test_standalone_output_receipt_and_state_match(self):
        self.index({'m.py': 'def entry(x):\n    return x\n'})
        tool = self.root / '.context-tool'
        tool.mkdir()
        shutil.copyfile(Path(c.__file__), tool / 'reader.py')
        shutil.copyfile(Path(c.nav.__file__), tool / 'nav.py')
        (tool / 'config.json').write_text(json.dumps({'mode': 'quality', 'telemetry': True}))
        command = [sys.executable, str(tool / 'reader.py'), 'read', 'entry', '--max-bytes', '6000']
        result = subprocess.run(command, cwd=self.root, capture_output=True, check=True)
        packet = json.loads(result.stdout)
        receipt = json.loads((tool / 'calls.jsonl').read_text())
        self.assertEqual(receipt['response_sha256'], hashlib.sha256(result.stdout).hexdigest())
        self.assertEqual(packet['response_bytes'], len(result.stdout))
        self.assertEqual(receipt['state_after'], json.loads((tool / 'state.json').read_text()))
        self.assertEqual(receipt['state_before'], {})

    def test_explicit_full_and_continuation_are_shared_capabilities(self):
        index = self.index({'m.py': 'def entry(x):\n    y = x + 1\n    return y\n'})
        for mode in ('reader', 'quality'):
            packet, audit = c.select(index, ['entry'], mode=mode, start_line=2)
            self.assertEqual(audit['view'], 'continuation')
            self.assertIn('    y = x + 1', packet['items'][0]['text'].splitlines())


if __name__ == '__main__':
    unittest.main()

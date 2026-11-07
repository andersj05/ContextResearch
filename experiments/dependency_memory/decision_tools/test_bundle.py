import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from . import bundle


ROOT = Path(__file__).resolve().parents[3]


class BundleTests(unittest.TestCase):
    def setUp(self):
        temporary_root = ROOT / 'tmp'
        temporary_root.mkdir(exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix='decision-tools-test-', dir=temporary_root)
        Path(self.temporary.name).resolve().relative_to(temporary_root.resolve())
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.put('api.py', '''from helper import normalize

def parse(value):
    """Parse a value and preserve the malformed-input contract."""
    if not isinstance(value, str):
        raise TypeError("string required")
    cleaned = normalize(value)
    if not cleaned:
        raise ValueError("Malformed input")
    return cleaned

def route(value):
    return parse(value)
''')
        self.put('helper.py', '''def normalize(value):
    """Normalize surrounding whitespace."""
    return value.strip()
''')
        self.put('tests/test_api.py', '''import pytest
from api import parse

def test_empty_is_malformed():
    with pytest.raises(ValueError, match="Malformed"):
        parse("  ")

def test_string_result():
    assert parse("  café ") == "café"
''')
        self.index = bundle.nav.Index(self.root)

    def put(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf-8', newline='\n')

    def assert_literal(self, packet):
        seen = set()
        for item in packet['items']:
            raw = (self.root / item['path']).read_bytes()
            lines = raw.decode('utf-8').splitlines(keepends=True)
            self.assertEqual(item['source_sha256'], hashlib.sha256(raw).hexdigest())
            self.assertEqual(item['text'], ''.join(lines[item['start_line']-1:item['end_line']]))
            for line in range(item['start_line'], item['end_line'] + 1):
                self.assertNotIn((item['path'], line), seen)
                seen.add((item['path'], line))
        return seen

    def test_full_request_keeps_root_and_still_selects_public_test(self):
        packet, audit = bundle.select(self.index, ['parse'], 'malformed empty input', detail='full')
        seen = self.assert_literal(packet)
        root = self.index.symbols[self.index.select('parse')]
        self.assertTrue(all((root.path, n) in seen for n in range(root.start, root.end + 1)))
        self.assertTrue(packet['root_complete'])
        self.assertGreater(audit['optimizer_states'], 0)
        self.assertGreater(audit['selected_public_tests'], 0)
        self.assertIn('match="Malformed"', ''.join(i['text'] for i in packet['items']))

    def test_default_and_full_share_complete_root_support_semantics(self):
        automatic = bundle.select(self.index, ['parse'], 'malformed empty input')[0]
        full = bundle.select(self.index, ['parse'], 'malformed empty input', detail='full')[0]
        self.assertEqual(automatic, full)

    def test_reader_control_is_byte_identical_to_frozen_reader(self):
        for detail in ('auto', 'full'):
            actual, _ = bundle.select(self.index, ['parse'], mode='reader', detail=detail)
            expected, _ = bundle.views.select(self.index, ['parse'], mode='reader', detail=detail)
            self.assertEqual(bundle.nav.encode(actual), bundle.nav.encode(expected))

    def test_explicit_support_disable_remains_available_and_recorded(self):
        packet, audit = bundle.select(self.index, ['parse'], support=False)
        expected = bundle.nav.bounded(self.index.context(['parse'], depth=0, limit=12), 12000)
        self.assertEqual(packet, expected)
        self.assertFalse(audit['support_selection_enabled'])
        self.assertEqual(audit['view'], 'explicit_support_disabled')

    def test_support_disable_has_same_source_meaning_for_reader_control(self):
        bundle_packet, _ = bundle.select(self.index, ['parse'], support=False)
        control_packet, audit = bundle.select(self.index, ['parse'], mode='reader', support=False)
        self.assertEqual(bundle_packet, control_packet)
        self.assertTrue(audit['explicit_support_disabled'])

    def test_every_serialized_budget_and_literal_source(self):
        for budget in (1200, 1800, 3000, 6000, 12000, 20000):
            with self.subTest(budget=budget):
                packet, audit = bundle.select(self.index, ['parse'], 'empty malformed', max_bytes=budget)
                self.assertLessEqual(len(bundle.nav.encode(packet)), budget)
                if audit['view'] == 'full_roots_selected_support':
                    self.assertEqual(packet['response_bytes'], len(bundle.nav.encode(packet)))
                    self.assert_literal(packet)
                else:
                    self.assertEqual(audit['view'], 'root_budget_fallback')
                    self.assertFalse(audit['root_complete'])

    def test_multiple_requested_roots_are_complete_and_not_duplicated(self):
        packet, audit = bundle.select(self.index, ['parse', 'normalize', 'parse'])
        seen = self.assert_literal(packet)
        for identifier in ('parse', 'normalize'):
            symbol = self.index.symbols[self.index.select(identifier)]
            self.assertTrue(all((symbol.path, n) in seen for n in range(symbol.start, symbol.end + 1)))
        self.assertEqual(len(audit['roots']), 2)

    def test_larger_than_budget_root_has_explicit_recovery(self):
        body = 'def giant(value):\n' + ''.join(f'    value += {i}\n' for i in range(900)) + '    return value\n'
        self.put('large.py', body)
        index = bundle.nav.Index(self.root)
        packet, audit = bundle.select(index, ['giant'], max_bytes=2400, detail='full')
        self.assertEqual(audit['view'], 'root_budget_fallback')
        self.assertFalse(audit['root_complete'])
        self.assertLessEqual(len(bundle.nav.encode(packet)), 2400)
        next_line = next(i['next_start_line'] for i in packet['items'] if i.get('next_start_line'))
        continued, details = bundle.select(index, ['giant'], start_line=next_line, max_bytes=2400)
        self.assertEqual(details['view'], 'continuation')
        self.assertEqual(continued['items'][0]['start_line'], next_line)

    def test_changed_file_invalidates_history(self):
        first, _ = bundle.select(self.index, ['parse'])
        state = bundle.views.update_state(self.index, {}, first)
        self.put('helper.py', 'def normalize(value):\n    return value.lstrip()\n')
        changed = bundle.nav.Index(self.root)
        packet, audit = bundle.select(changed, ['parse'], state=state)
        self.assertIn('helper.py', audit['state_invalidated_files'])
        self.assert_literal(packet)

    def test_quality_term_changes_support_selection_without_changing_root(self):
        quality, qa = bundle.select(self.index, ['parse'], 'malformed empty input')
        cost, ca = bundle.select(self.index, ['parse'], 'malformed empty input', mode='cost')
        self.assertNotEqual(quality['items'], cost['items'])
        self.assertGreater(qa['selected_public_tests'], ca['selected_public_tests'])
        self.assertEqual([v for v in quality['views'] if v['role'] == 'requested'],
                         [v for v in cost['views'] if v['role'] == 'requested'])

    def test_small_menu_agrees_with_independent_exhaustive_score(self):
        # The fixture has a small enough view menu to enumerate all combinations.
        groups, limited = bundle.views.components(self.index, [self.index.select('parse')], 'malformed', {})
        groups[0]['variants'] = [v for v in groups[0]['variants'] if v['name'] == 'full']
        rows = []
        for choices in itertools.product(*(range(len(g['variants'])) for g in groups)):
            packet = bundle.render(self.index, [groups[0]['id']], groups, choices, 12000, limited)
            if len(bundle.nav.encode(packet)) > 12000:
                continue
            cover = {g['id']: g['variants'][c]['coverage'] for g, c in zip(groups, choices)}
            risk = sum(g['priority'] * (1-cover[g['id']]) for g in groups)
            risk += sum(.3*g['priority']*(1-min(cover[r], cover[g['id']])) for g in groups for r in g['roots'])
            future = sum(min(.95,g['priority']/2)*(1-cover[g['id']])*(350+g['full_bytes']) for g in groups)
            size = len(bundle.nav.encode(packet))
            rows.append((size + future + 1800*risk, size, choices))
        _, audit = bundle.select(self.index, ['parse'], 'malformed', beam_width=256)
        self.assertAlmostEqual(audit['objective'], min(rows)[0])

    def test_invalid_inputs_fail_without_unbounded_work(self):
        for kwargs in ({'max_bytes': 1199}, {'max_bytes': True}, {'quality_weight': float('nan')},
                       {'beam_width': 10000}, {'state': {'files': []}}, {'mode': 'unknown'}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                bundle.select(self.index, ['parse'], **kwargs)

    def test_cli_options_after_subcommand_and_exact_byte_count(self):
        result = subprocess.run([sys.executable, str(ROOT/'scripts/decision_context.py'),
            'read', 'parse', '--question', 'malformed empty', '--detail', 'full',
            '--root', str(self.root), '--max-bytes', '12000'], capture_output=True, check=True)
        packet = json.loads(result.stdout)
        self.assertEqual(packet['version'], bundle.VERSION)
        self.assertEqual(packet['response_bytes'], len(result.stdout))
        self.assertTrue(packet['root_complete'])


if __name__ == '__main__':
    unittest.main()

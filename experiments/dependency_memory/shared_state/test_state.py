"""Check state relationships against independently authored source semantics."""
import ast
from pathlib import Path
import tempfile
import unittest
from . import inspect as state

FIXTURE = '''class Ledger(list):
    def __init__(self):
        self._items = []
        self._count = 0

    def append(self, value):
        self._items.append(value)
        self._count += 1
        list.append(self, value)

    def render(self):
        return str(self._items)

    def size(self):
        return self._count

    def replace(self, key, value):
        self._items[key] = value

    def clear(self):
        del self._items

    def unrelated(self, other):
        return other._items

    @staticmethod
    def external(self):
        return self._items

    def closure(self):
        def later():
            return self._items
        return later

    def alias(self):
        alias = self._items
        alias.clear()

    def dynamic(self, name):
        return getattr(self, name)

    def rebound(self, other):
        self = other
        return self._items
'''


class StateViewTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[3] / 'tmp'
        root.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix='state-view-', dir=root)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'ledger.py').write_text(FIXTURE, encoding='utf-8', newline='\n')
        self.index = state.nav.Index(self.root)

    def view(self, target='Ledger.append', **kwargs):
        return state.inspect(self.index, target, **kwargs)

    def test_shared_fields_find_readers_without_a_call_edge(self):
        packet = self.view()
        relations = {(r['field'], r['symbol']['name']) for r in packet['items']}
        self.assertIn(('_items', 'Ledger.render'), relations)
        self.assertIn(('_count', 'Ledger.size'), relations)
        root, reader = self.index.select('Ledger.append'), self.index.select('Ledger.render')
        self.assertNotIn(reader, [r['to'] for r in self.index.outgoing[root]])

    def test_read_write_and_mutation_candidates_remain_distinct(self):
        events = self.view()['target_accesses']
        self.assertTrue(any(e['field'] == '_count' and e['kind'] == 'read_and_assign' for e in events))
        self.assertTrue(any(e['field'] == '_items' and e['kind'] == 'mutation_call_candidate' and e['operation'] == 'append' for e in events))
        self.assertTrue(any(e['kind'] == 'contained_state_write_candidate' for e in self.view('Ledger.replace')['target_accesses']))
        self.assertTrue(any(e['kind'] == 'delete' for e in self.view('Ledger.clear')['target_accesses']))

    def test_other_receivers_static_methods_and_nested_closures_do_not_add_edges(self):
        names = {r['symbol']['name'] for r in self.view()['items']}
        self.assertNotIn('Ledger.unrelated', names)
        self.assertNotIn('Ledger.external', names)
        self.assertNotIn('Ledger.closure', names)
        self.assertNotIn('Ledger.rebound', names)

    def test_alias_and_dynamic_access_are_explicitly_unresolved(self):
        alias = self.view('Ledger.alias')
        self.assertIn('field_alias_or_escape_unresolved', alias['warnings'])
        self.assertFalse(any(e['kind'] == 'mutation_call_candidate' for e in alias['target_accesses']))
        self.assertIn('dynamic_attribute_access_unresolved', self.view('Ledger.dynamic')['warnings'])
        self.assertIn('receiver_reassigned_state_unresolved', self.view('Ledger.rebound')['warnings'])

    def test_base_storage_operation_is_exposed_without_claiming_resolution(self):
        operations = self.view()['inherited_operations']
        self.assertEqual(operations[0]['expression'], 'list.append')
        self.assertEqual(operations[0]['status'], 'unresolved_base_or_external_operation')

    def test_all_access_text_is_literal_source_with_revision_binding(self):
        packet = self.view()
        lines = FIXTURE.splitlines(keepends=True)
        for event in packet['target_accesses'] + [e for r in packet['items'] for e in r['accesses']]:
            self.assertEqual(event['text'], lines[event['line'] - 1])
        self.assertEqual(packet['target']['source_sha256'], state.nav.digest(FIXTURE.encode()))
        self.assertEqual(packet['snapshot_sha256'], self.index.snapshot)

    def test_pages_cover_each_relationship_once_with_exact_byte_accounting(self):
        code = 'class Many:\n    def root(self):\n        return self.value\n'
        code += ''.join('    def read_' + str(i) + '(self):\n        return self.value\n' for i in range(70))
        (self.root / 'many.py').write_text(code, encoding='utf-8')
        index = state.nav.Index(self.root)
        offset, identifiers = 0, []
        for _ in range(100):
            packet = state.inspect(index, 'Many.root', offset=offset, max_bytes=5000)
            self.assertNotIn('error', packet)
            self.assertLessEqual(len(state.nav.encode(packet)), 5000)
            self.assertEqual(packet['response_bytes'], len(state.nav.encode(packet)))
            identifiers.extend(row['symbol']['id'] for row in packet['items'])
            if packet['next_offset'] is None:
                break
            self.assertTrue(packet['truncated'])
            self.assertGreater(packet['next_offset'], offset)
            offset = packet['next_offset']
        self.assertEqual(len(identifiers), 70)
        self.assertEqual(len(set(identifiers)), 70)

    def test_tiny_budget_refuses_with_recovery_and_remains_bounded(self):
        packet = self.view(max_bytes=1200)
        self.assertIn('error', packet)
        self.assertTrue(packet['truncated'])
        self.assertEqual(packet['next_offset'], 0)
        self.assertLessEqual(len(state.nav.encode(packet)), 1200)
        self.assertEqual(packet['response_bytes'], len(state.nav.encode(packet)))

    def test_source_is_not_executed_and_changes_invalidate_snapshot(self):
        path = self.root / 'ledger.py'
        path.write_text('raise RuntimeError("must not execute")\n' + FIXTURE, encoding='utf-8')
        other = state.nav.Index(self.root)
        self.assertNotEqual(self.index.snapshot, other.snapshot)
        self.assertTrue(state.inspect(other, 'Ledger.append')['items'])

    def test_module_function_and_invalid_budgets_are_rejected(self):
        (self.root / 'plain.py').write_text('def plain(value):\n    return value\n')
        index = state.nav.Index(self.root)
        with self.assertRaises(ValueError):
            state.inspect(index, 'plain')
        with self.assertRaises(ValueError):
            self.view(max_bytes=1000)
        with self.assertRaises(ValueError):
            self.view(offset=-1)


if __name__ == '__main__':
    unittest.main()

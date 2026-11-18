import unittest

from .checks import check_incidence, check_path_lifting, check_query_bounds
from .model import (Atom, Fact, Query, Schema, decode_incidence, encode_incidence,
                    evaluate, lift_path, projected_witnesses, query_lineage,
                    relation_interval, world_answers)


class FiniteGraphSemanticsTests(unittest.TestCase):
    def setUp(self):
        self.schema = Schema({v: 'vertex' for v in ('a', 'b', 'c', 'd', 'z')},
                             {'edge': ('vertex', 'vertex')})
        self.two_hops = Query((Atom('edge', ('?x', '?y')), Atom('edge', ('?y', '?z'))), ('?x', '?z'))

    def test_incidence_preserves_order_repeated_roles_and_evidence_ids(self):
        self.assertEqual(check_incidence(), 30)

    def test_incidence_rejects_missing_duplicate_and_foreign_positions(self):
        headers = {'f': 'edge'}
        for legs in [(), (('f', 0, 'a'),), (('f', 0, 'a'), ('f', 0, 'b')),
                     (('other', 0, 'a'),), (('f', -1, 'a'),), (('f', True, 'a'),),
                     (('f', 0, 'a'), ('f', 2, 'b'))]:
            with self.subTest(legs=legs), self.assertRaises(ValueError):
                decode_incidence(self.schema, headers, legs)

    def test_zero_arity_relation_retains_assertion_header(self):
        schema = Schema({}, {'flag': ()})
        facts = (Fact('f', 'flag', ()),)
        headers, legs = encode_incidence(schema, facts)
        self.assertEqual(legs, ())
        self.assertEqual(decode_incidence(schema, headers, legs), facts)

    def test_typed_facts_and_assertion_ids_are_checked(self):
        for facts in [(Fact('f', 'missing', ('a', 'b')),), (Fact('f', 'edge', ('a',)),),
                      (Fact('f', 'edge', ('a', 'unknown')),),
                      (Fact('f', 'edge', ('a', 'b')), Fact('f', 'edge', ('b', 'c')))]:
            with self.subTest(facts=facts), self.assertRaises(ValueError):
                self.schema.validate(facts)
        schema = Schema({'a': 'method', 'b': 'resource'}, {'reads': ('method', 'resource')})
        with self.assertRaises(ValueError):
            schema.validate((Fact('f', 'reads', ('b', 'a')),))

    def test_repeated_variable_requires_same_entity(self):
        facts = (Fact('one', 'edge', ('a', 'b')), Fact('loop', 'edge', ('c', 'c')))
        query = Query((Atom('edge', ('?x', '?x')),), ('?x',))
        self.assertEqual(evaluate(self.schema, facts, query), {('c',)})

    def test_query_rejects_unbound_output_and_unknown_relations(self):
        for query in [Query((), ('?x',)), Query((Atom('missing', ('?x',)),), ('?x',))]:
            with self.assertRaises(ValueError):
                evaluate(self.schema, (), query)

    def test_registration_identity_prevents_cross_product(self):
        schema = Schema({'reg': 'registry', 'k1': 'key', 'k2': 'key', 'h1': 'handler', 'h2': 'handler'},
                        {'registers': ('registry', 'key', 'handler')})
        facts = (Fact('one', 'registers', ('reg', 'k1', 'h1')),
                 Fact('two', 'registers', ('reg', 'k2', 'h2')))
        query = Query((Atom('registers', ('reg', '?key', '?handler')),), ('?key', '?handler'))
        expected = {('k1', 'h1'), ('k2', 'h2')}
        self.assertEqual(evaluate(schema, facts, query), expected)
        flat_keys = {fact.arguments[1] for fact in facts}
        flat_handlers = {fact.arguments[2] for fact in facts}
        self.assertEqual(len({(k,h) for k in flat_keys for h in flat_handlers} - expected), 2)

    def test_positive_query_bounds_against_complete_assignments(self):
        self.assertEqual(check_query_bounds(), {'nested_relation_triples': 256,
                         'query_bound_checks': 768, 'independent_assignment_comparisons': 2304})

    def test_world_union_can_create_an_infeasible_joint_answer(self):
        worlds = {'first': (Fact('one', 'edge', ('a', 'b')),),
                  'second': (Fact('two', 'edge', ('b', 'c')),)}
        certain, possible = world_answers(self.schema, worlds, self.two_hops)
        self.assertEqual((certain, possible), (set(), set()))
        _, upper = relation_interval(worlds)
        self.assertEqual(evaluate(self.schema, upper, self.two_hops), {('a', 'c')})

    def test_relation_bounds_can_lose_correlated_certainty(self):
        worlds = {'first': (Fact('ab', 'edge', ('a', 'b')), Fact('bz', 'edge', ('b', 'z'))),
                  'second': (Fact('ac', 'edge', ('a', 'c')), Fact('cz', 'edge', ('c', 'z')))}
        certain, possible = world_answers(self.schema, worlds, self.two_hops)
        self.assertEqual(certain, {('a', 'z')})
        self.assertEqual(possible, certain)
        lower, _ = relation_interval(worlds)
        self.assertEqual(evaluate(self.schema, lower, self.two_hops), set())

    def test_empty_worlds_are_not_vacuous_certainty(self):
        with self.assertRaises(ValueError):
            world_answers(self.schema, {}, self.two_hops)

    def test_lineage_preserves_alternatives_and_shared_premises(self):
        facts = (Fact('ab1', 'edge', ('a', 'b')), Fact('ab2', 'edge', ('a', 'b')),
                 Fact('bz', 'edge', ('b', 'z')))
        lineage = query_lineage(self.schema, facts, self.two_hops)
        self.assertEqual(lineage[('a', 'z')], {frozenset({'ab1','bz'}), frozenset({'ab2','bz'})})
        query = Query((Atom('edge', ('a', 'b')), Atom('edge', ('a', 'b'))), ())
        self.assertEqual(query_lineage(self.schema, facts[:1], query)[()], {frozenset({'ab1'})})

    def test_nonmonotone_absence_does_not_inherit_positive_bounds(self):
        vertices = {'a', 'b'}
        lower, upper = set(), {('a', 'b')}
        no_outgoing = lambda edges: vertices - {source for source, _ in edges}
        self.assertFalse(no_outgoing(lower) <= no_outgoing(upper))

    def test_file_path_requires_compatible_members(self):
        edges = {('entry','helper'), ('other','db')}
        projection = {'entry':'A','helper':'B','other':'B','db':'C'}
        witnesses = projected_witnesses(edges, projection)
        self.assertIn(('A','B'), witnesses)
        self.assertIn(('B','C'), witnesses)
        self.assertEqual(lift_path(('A','B','C'), witnesses), set())

    def test_exhaustive_path_lifting_against_vertex_sequences(self):
        self.assertEqual(check_path_lifting(), 32768)


if __name__ == '__main__':
    unittest.main()

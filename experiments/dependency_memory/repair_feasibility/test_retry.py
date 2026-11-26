from itertools import permutations
import unittest

from scripts.audit_retry_gate import audit
from .data import sources
from .oracles import (TOPO, brute_strings, check, graph_domain, graph_fixtures,
                      program, result, valid_graph, valid_string)
from .selection import aggregate
from .standard_replay import graph_call, load_function


class RetryChecks(unittest.TestCase):
    def test_objective_and_feasibility_are_independent(self):
        args=['TATAGC','TAGCAG']
        self.assertTrue({'TAAG','TAGC'}<=brute_strings(*args))
        self.assertTrue(valid_string(args,'TAGC'))
        self.assertFalse(valid_string(args,'TA'))
        self.assertFalse(valid_string(args,'ZZZZ'))
        self.assertTrue(valid_string(['','x'],''))

    def test_graph_domain_independent_dag_count(self):
        domain=list(graph_domain())
        self.assertEqual(len(domain),543)
        self.assertEqual(sum(len(legal) for _,legal in domain),24*64)
        for graph,legal in domain:
            self.assertEqual({p for p in permutations(range(4)) if valid_graph([graph],list(p))},legal)

    def test_graph_adapter_requires_original_node_objects(self):
        fixture=graph_fixtures(sources()['python_programs/topological_ordering_test.py'])[0]
        bad=program(TOPO,'def topological_ordering(nodes):\n    return [n.value for n in nodes]')
        self.assertFalse(check(TOPO,fixture['args'],result(bad,fixture['args'])))

    def test_ordinary_identity_builtin_is_valid_in_a_graph_repair(self):
        from .oracles import Node
        source='def topological_ordering(nodes):\n    return list({id(n):n for n in nodes}.values())'
        graph={'vertices':[0,1], 'edges':[]}
        self.assertEqual(graph_call(load_function(TOPO,source),Node,graph),[0,1])

    def test_accepted_control_and_incorrect_control_have_distinct_outcomes(self):
        rows=[dict(id='alternate',input=1,output=2,valid=True),
              dict(id='defect',input=1,output=-1,valid=False)]
        counts=audit(lambda x,y:y>0,rows)['counts']
        self.assertEqual((counts['accepted_valid'],counts['retried_invalid']),(1,1))

    def test_checker_exceptions_do_not_count_as_correct_retries(self):
        rows=[dict(id='invalid',input=[],output=[],valid=False)]
        report=audit(lambda args,output:1/0,rows)
        self.assertEqual(report['counts']['undecided'],1)
        self.assertEqual(report['counts']['retried_invalid'],0)
        with self.assertRaises(ValueError): audit(lambda a,b:True,rows+rows)

    def test_a_selector_can_gain_when_a_hidden_failure_has_a_correct_partner(self):
        good=dict(public=True,correct=True)
        silent=dict(public=True,correct=False)
        visible=dict(public=False,correct=False)
        r=aggregate([[good,silent],[good,visible]])
        self.assertEqual((r['one'],r['public_retry'],r['perfect']),(1,1.5,2))
        self.assertEqual((r['hidden_mixed'],r['public_retry_generations']),(1,2.5))

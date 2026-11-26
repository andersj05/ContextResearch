import ast
import unittest

from .benchmark import original_results, search
from .data import OUT, read
from .mutations import match
from .probe import Probes, disposition
from .runtime import checked_tree,compile_program,execute


def inspect(source, rows, line=2):
    tree=checked_tree(source);program=compile_program(tree)
    public=[dict(id=i,args=args,expected=expected) for i,(args,expected) in enumerate(rows)]
    return Probes(tree,'f',public,original_results(program,'f',public)).inspect(line)


class FeasibilityChecks(unittest.TestCase):
    def test_conflict_needs_equal_observation_and_disjoint_actions(self):
        source='def f(x, tag):\n    if x == 0:\n        return 1\n    return 0'
        report=inspect(source,[([1,True],1),([1,False],0)])
        self.assertEqual(disposition(report,'operands'),'operands')
        self.assertEqual(disposition(report,'any'),'inconclusive')
        for tag in (False,True):
            candidate=compile_program(checked_tree(source.replace('x == 0','tag')))
            self.assertEqual(execute(candidate,'f',dict(args=[1,tag],expected=int(tag)))['outcome'],'pass')

    def test_distinct_outputs_can_share_the_same_branch(self):
        s='def f(x, tag):\n    if x == 0:\n        return tag\n    return -1'
        report=inspect(s,[([1,2],2),([1,3],3)])
        self.assertEqual([t['allowed'] for t in report['trials']],[[True],[True]])
        self.assertEqual(disposition(report,'truth'),'inconclusive')

    def test_truth_only_is_narrower_than_actual_operands(self):
        s='def f(x):\n    if x == 0:\n        return 1\n    return 0'
        report=inspect(s,[([1],1),([2],0)])
        self.assertEqual(disposition(report,'truth'),'truth')
        self.assertEqual(disposition(report,'operands'),'inconclusive')

    def test_reentry_is_unknown_even_when_constant_forcing_would_fail(self):
        s='def f(x):\n    if x == 0:\n        return 0\n    return 1+f(x-1)'
        report=inspect(s,[([3],2)])
        self.assertEqual(report['trials'][0]['outcomes'][0]['outcome'],'reentry')
        self.assertEqual(disposition(report,'truth'),'inconclusive')

    def test_no_action_and_coverage_are_distinct(self):
        s='def f(x):\n    if x:\n        return 1\n    if x == 2:\n        return 2\n    return 0'
        self.assertEqual(disposition(inspect(s,[([1],99)]),'any'),'forcing')
        self.assertEqual(disposition(inspect(s,[([1],99)],4),'any'),'coverage')

    def test_first_pass_retained_with_a_real_positive(self):
        source='def f(x):\n    if x < 2:\n        return 1\n    return 0'
        case=dict(program='f', public=[dict(id=0,args=[2],expected=1),dict(id=1,args=[3],expected=0),
                                       dict(id=2,args=[1],expected=1)])
        winners=[search(source,case,p)['winner'] for p in ('ordinary','coverage','forcing','scoped')]
        self.assertIsNotNone(winners[0]); self.assertEqual(len(set(winners)),1)

    def test_match_respects_broader_edits_and_typed_states(self):
        s='def f(x):\n    if x:\n        return 1\n    return 0'
        self.assertEqual(match(ast.parse(s),ast.parse(s.replace('if x:', 'if not x:')))['scope'],'truth')
        self.assertEqual(match(ast.parse(s),ast.parse(s.replace('return 0','return 2')))['kind'],'other edit')
        report=inspect(s,[([True],0),([1],1)])
        self.assertEqual(disposition(report,'operands'),'inconclusive')

    def test_nested_import_and_generator_conventions(self):
        s='def f(x):\n    from collections import Counter\n    yield Counter(x)[1]'
        self.assertEqual(execute(compile_program(checked_tree(s)),'f',dict(args=[[1,1]],expected=[2]))['outcome'],'pass')

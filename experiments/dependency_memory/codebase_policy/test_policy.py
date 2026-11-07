import copy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from ..code_navigation import nav
from .fixtures import FAMILIES
from .observations import adapt, digest, encode, read_packet
from .solver import Problem, Optimum, best_fixed_order, forced_first, myopic, replay
from .verify import verify


def parity_problem(penalty=None, overhead=0):
    return Problem({'leaf_0': ('0', '0', '1', '1'), 'leaf_1': ('0', '1', '0', '1')},
        {'leaf_0': (100,) * 4, 'leaf_1': (100,) * 4}, (0, 1, 1, 0), (F(1, 4),) * 4,
        F(overhead), None if penalty is None else F(penalty))


class ExactPolicyTests(unittest.TestCase):
    def test_complementarity_requires_two_queries(self):
        p = parity_problem(1)
        optimum = Optimum(p)
        self.assertEqual(optimum.value(p.root), F(1, 5))
        totals, _ = replay(p, optimum.decide)
        self.assertEqual(totals['calls'], 2)
        self.assertEqual(totals['error'], 0)
        greedy, _ = replay(p, myopic(p))
        self.assertEqual(greedy['calls'], 0)
        self.assertEqual(greedy['error'], F(1, 2))
        self.assertEqual(greedy['objective'], F(1, 2))

    def test_joint_view_changes_available_optimum(self):
        p = parity_problem(1)
        p.observations['bundle'] = ('00', '01', '10', '11')
        p.response_bytes['bundle'] = (150,) * 4
        optimum = Optimum(p)
        self.assertEqual(optimum.value(p.root), F(3, 20))
        self.assertEqual(optimum.decide(p.root), ('query', 'bundle'))
        self.assertEqual(myopic(p)(p.root), ('query', 'bundle'))

    def test_no_look_optimal_when_inspection_is_expensive(self):
        p = parity_problem(1, overhead=2)
        optimum = Optimum(p)
        self.assertEqual(optimum.value(p.root), F(1, 2))
        self.assertEqual(optimum.decide(p.root), ('stop', 0))

    def test_skewed_prior_changes_terminal_decision(self):
        p = parity_problem(1, overhead=10)
        p.weights = (F(1, 10), F(7, 10), F(1, 10), F(1, 10))
        optimum = Optimum(p)
        self.assertEqual(optimum.value(p.root), F(1, 5))
        self.assertEqual(optimum.decide(p.root), ('stop', 1))

    def test_zero_error_constraint_prevents_cheap_guess(self):
        p = parity_problem(overhead=10)
        optimum = Optimum(p)
        self.assertEqual(optimum.value(p.root), F(101, 5))
        totals, _ = replay(p, optimum.decide)
        self.assertEqual(totals['error'], 0)

    def test_equal_information_cheaper_query_dominates(self):
        p = parity_problem(1)
        p.observations['expensive_copy'] = p.observations['leaf_0']
        p.response_bytes['expensive_copy'] = (1000,) * 4
        optimum = Optimum(p)
        self.assertEqual(optimum.value(p.root), F(1, 5))
        self.assertNotEqual(optimum.decide(p.root), ('query', 'expensive_copy'))

    def test_noninformative_forced_read_is_still_charged(self):
        p = parity_problem()
        p.observations['entry'] = ('same',) * 4
        p.response_bytes['entry'] = (300,) * 4
        optimum = Optimum(p)
        self.assertEqual(optimum.value(p.root), F(1, 5))
        totals, _ = replay(p, forced_first(optimum, 'entry'))
        self.assertEqual(totals['cost'], F(1, 2))
        self.assertEqual(totals['calls'], 3)

    def test_adaptive_route_beats_every_fixed_leaf_order(self):
        # Route chooses which of two fair values matters. Unit read costs.
        states = [(r, a, b) for r in (0, 1) for a in (0, 1) for b in (0, 1)]
        p = Problem({f'leaf_{j}': tuple(str(s[j]) for s in states) for j in range(3)},
            {f'leaf_{j}': (1000,) * 8 for j in range(3)},
            tuple(s[s[0] + 1] for s in states), (F(1, 8),) * 8, F(), None)
        optimum = Optimum(p)
        self.assertEqual(optimum.value(p.root), 2)
        fixed = best_fixed_order(p)
        self.assertEqual(fixed.value(p.root), F(5, 2))
        self.assertEqual(replay(p, fixed.decide)[0]['cost'], F(5, 2))

    def test_independent_verifier_and_corruption_detection(self):
        p = parity_problem(1)
        optimum = Optimum(p)
        optimum.value(p.root)
        self.assertEqual(verify(p, optimum.values, optimum.actions)['status'], 'PASS')
        bad = dict(optimum.values)
        bad[p.root] += F(1, 100)
        with self.assertRaises(AssertionError):
            verify(p, bad, optimum.actions)
        bad_action = dict(optimum.actions)
        bad_action[p.root] = ('stop', 0)
        with self.assertRaises(AssertionError):
            verify(p, optimum.values, bad_action)

    def test_all_policy_worlds_share_same_first_decision(self):
        p = parity_problem()
        optimum = Optimum(p)
        totals, traces = replay(p, optimum.decide, keep_traces=True)
        self.assertEqual(len({e['queries'][0]['action'] for e in traces}), 1)
        self.assertEqual(totals['objective'], optimum.value(p.root))


class ReaderIntegrationTests(unittest.TestCase):
    def setUp(self):
        parent = Path(__file__).resolve().parents[3] / 'tmp/codebase-policy-tests'
        parent.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=parent)
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def test_complete_populations_and_priors(self):
        self.assertEqual([len(list(f.worlds())) for f in FAMILIES], [64, 4, 4])
        for family in FAMILIES:
            for prior in ('uniform', 'skewed'):
                self.assertEqual(sum(family.weight(w, prior) for w in family.worlds()), 1)

    def test_actual_reader_hash_channel_is_removed(self):
        family = FAMILIES[0]
        worlds = list(family.worlds())[:2]  # Only an unselected backend changes.
        packets = []
        for n, world in enumerate(worlds):
            checkout = self.root / str(n)
            family.materialize(checkout, world)
            packets.append(read_packet(nav.Index(checkout), family.actions()['entry_d0']))
        self.assertNotEqual(packets[0][0]['snapshot_sha256'], packets[1][0]['snapshot_sha256'])
        self.assertEqual(packets[0][1], packets[1][1])
        self.assertEqual(packets[0][1]['response_bytes'], len(encode(packets[0][1])))

    def test_cli_default_matches_library_observation(self):
        family = FAMILIES[1]
        family.materialize(self.root, next(family.worlds()))
        expected = read_packet(nav.Index(self.root), family.actions()['entry_d1'])[1]
        result = subprocess.run([sys.executable, '-B', str(Path(nav.__file__)), '--root', str(self.root),
                                 'context', family.entry], capture_output=True, check=True)
        self.assertEqual(adapt(json.loads(result.stdout)), expected)

    def test_actual_patches_execute_and_one_matches(self):
        grader = Path(__file__).with_name('grade.py')
        for family in FAMILIES:
            # Includes both labels for every family, not only successful zero patches.
            seen = set()
            for world in family.worlds():
                if world['label'] in seen:
                    continue
                seen.add(world['label'])
                checkout = self.root / family.name / world['id']
                family.materialize(checkout, world)
                result = subprocess.run([sys.executable, '-B', '-I', str(grader), str(checkout), family.name],
                                        capture_output=True, check=True)
                grade = json.loads(result.stdout)
                self.assertFalse(grade['unpatched_passed'])
                self.assertTrue(grade['candidates'][str(world['label'])]['passed'])
                self.assertFalse(grade['candidates'][str(1 - world['label'])]['passed'])
            self.assertEqual(seen, {0, 1})

    def test_changed_fixture_is_not_silently_overwritten(self):
        family = FAMILIES[2]
        world = next(family.worlds())
        family.materialize(self.root, world)
        (self.root / 'app.py').write_text('def required_value(): return 999\n')
        with self.assertRaisesRegex(ValueError, 'Refusing to overwrite'):
            family.materialize(self.root, world)

    def test_adapter_preserves_code_and_continuations(self):
        raw = {'index': {'seconds': 10}, 'snapshot_sha256': 'private', 'response_bytes': 99,
               'items': [{'source_sha256': 'private', 'text': 'return 1\n',
                          'start_line': 4, 'next_start_line': 5}], 'omitted_items': 1}
        original = copy.deepcopy(raw)
        result = adapt(raw)
        self.assertEqual(raw, original)
        self.assertEqual(result['items'][0], {'text': 'return 1\n', 'start_line': 4, 'next_start_line': 5})
        self.assertEqual(result['omitted_items'], 1)
        self.assertNotIn('private', json.dumps(result))


if __name__ == '__main__':
    unittest.main()

from copy import deepcopy
from fractions import Fraction
import itertools
import random
import unittest

from .probes import plan


def parity_model():
    ids = ['00', '01', '10', '11']
    return {'assumptions': 'Authored diagnostic: known uniform two-bit worlds and deterministic observations.',
            'loss_units': 'unit loss for the wrong parity repair',
            'hypotheses': [{'id': h, 'prior': '1/4'} for h in ids],
            'decisions': [{'id': str(y), 'loss': {h: int((int(h[0]) ^ int(h[1])) != y) for h in ids}}
                          for y in (0, 1)],
            'probes': [{'id': str(q), 'cost': '1/10', 'outcomes': {h: h[q] for h in ids}} for q in (0, 1)]}


def execute_policy(spec, policy, hypothesis):
    """Independent per-world evaluator of the exported decision tree."""
    cost = Fraction(0)
    queries = {r['id']: r for r in spec['probes']}
    decisions = {r['id']: r for r in spec['decisions']}
    visited = set()
    while policy['action'] == 'probe':
        q = policy['probe']
        if q in visited:
            raise AssertionError('Repeated a deterministic observation')
        visited.add(q)
        cost += Fraction(str(queries[q]['cost']))
        label = queries[q]['outcomes'][hypothesis]
        policy = policy['branches'][label]['next']
    return cost + Fraction(str(decisions[policy['decision']]['loss'][hypothesis]))


class ProbeTests(unittest.TestCase):
    def test_complementary_observations_overcome_myopic_stopping(self):
        model = parity_model()
        short = plan(model, depth=1)
        full = plan(model, depth=2)
        self.assertEqual(short['policy']['action'], 'stop')
        self.assertEqual(short['expected_total_loss'], '1/2')
        self.assertEqual(full['expected_total_loss'], '1/5')
        self.assertEqual(full['net_value'], '3/10')
        self.assertTrue(all(r['myopic_net_value'] == '-1/10' for r in full['ranked_probes']))
        self.assertEqual(full['executed_probes'], 0)

    def test_exported_policy_matches_independent_world_execution(self):
        model = parity_model()
        result = plan(model, depth=2)
        expected = sum(Fraction(h['prior'])*execute_policy(model, result['policy'], h['id'])
                       for h in model['hypotheses'])
        self.assertEqual(expected, Fraction(result['expected_total_loss']))

    def test_information_gain_is_not_the_decision_objective(self):
        ids = [f'{bug}{noise}' for bug in range(2) for noise in range(4)]
        model = {'assumptions': 'Synthetic independent bug bit and irrelevant four-way label.',
                 'loss_units': 'wrong repair loss',
                 'hypotheses': [{'id': h, 'prior': 1} for h in ids],
                 'decisions': [{'id': str(b), 'loss': {h: int(int(h[0]) != b) for h in ids}} for b in (0, 1)],
                 'probes': [{'id': 'noise', 'cost': '.05', 'outcomes': {h: h[1] for h in ids}},
                            {'id': 'bug', 'cost': '.05', 'outcomes': {h: h[0] for h in ids}}]}
        result = plan(model, depth=1)
        rows = {r['probe']: r for r in result['ranked_probes']}
        self.assertGreater(rows['noise']['information_gain_bits'], rows['bug']['information_gain_bits'])
        self.assertEqual(result['policy']['probe'], 'bug')

    def test_expensive_perfect_probe_is_rejected(self):
        model = parity_model()
        model['probes'] = [{'id': 'perfect', 'cost': 1,
                            'outcomes': {h['id']: h['id'] for h in model['hypotheses']}}]
        result = plan(model)
        self.assertEqual(result['policy']['action'], 'stop')
        self.assertEqual(result['net_value'], '0')

    def test_asymmetric_repair_loss_changes_the_best_action(self):
        model = {'assumptions': 'Authored two-state loss example, not calibrated probabilities.',
                 'loss_units': 'declared failure severity',
                 'hypotheses': [{'id': 'ordinary', 'prior': 9}, {'id': 'danger', 'prior': 1}],
                 'decisions': [{'id': 'fast', 'loss': {'ordinary': 0, 'danger': 100}},
                               {'id': 'careful', 'loss': {'ordinary': 1, 'danger': 0}}],
                 'probes': [{'id': 'check', 'cost': '1/5',
                             'outcomes': {'ordinary': 'ordinary', 'danger': 'danger'}}]}
        result = plan(model)
        self.assertEqual(result['baseline_decision'], 'careful')
        self.assertEqual(result['baseline_expected_loss'], '9/10')
        self.assertEqual(result['expected_total_loss'], '1/5')

    def test_observed_results_update_prior_and_remove_used_probe(self):
        result = plan(parity_model(), observations={'0': '1'})
        self.assertEqual(result['posterior'], {'10': '1/2', '11': '1/2'})
        self.assertEqual(result['policy']['probe'], '1')
        self.assertEqual(result['expected_total_loss'], '1/10')
        done = plan(parity_model(), observations={'0': '1', '1': '0'})
        self.assertEqual(done['policy']['decision'], '1')
        self.assertEqual(done['expected_total_loss'], '0')

    def test_unpredicted_observation_rejects_the_model(self):
        with self.assertRaisesRegex(ValueError, 'zero prior support'):
            plan(parity_model(), observations={'0': 'unexpected'})

    def test_zero_depth_stops_and_exact_ties_prefer_stopping(self):
        self.assertEqual(plan(parity_model(), depth=0)['policy']['action'], 'stop')
        model = parity_model()
        model['probes'] = [{'id': 'perfect', 'cost': '1/2',
                            'outcomes': {h['id']: h['id'] for h in model['hypotheses']}}]
        self.assertEqual(plan(model)['policy']['action'], 'stop')

    def test_zero_prior_world_is_not_revived_by_an_observation(self):
        model = parity_model()
        model['hypotheses'][0]['prior'] = 0
        with self.assertRaisesRegex(ValueError, 'zero prior support'):
            plan(model, observations={'0': '0', '1': '0'})

    def test_declared_state_bound_fails_explicitly(self):
        with self.assertRaisesRegex(ValueError, 'state limit'):
            plan(parity_model(), depth=2, max_states=1)

    def test_bad_models_are_rejected(self):
        changes = [lambda m: m.update(loss_units=''), lambda m: m.update(assumptions=''),
                   lambda m: m['hypotheses'][0].update(prior=-1),
                   lambda m: m['probes'][0].update(cost=float('nan')),
                   lambda m: m['hypotheses'][0].update(prior=True),
                   lambda m: m['decisions'][0]['loss'].pop('00'),
                   lambda m: m['probes'][0]['outcomes'].update({'00': None}),
                   lambda m: m['probes'][0].update(id=m['probes'][1]['id'])]
        for change in changes:
            model = parity_model()
            change(model)
            with self.subTest(model=model), self.assertRaises(ValueError):
                plan(model)

    def test_exact_small_models_against_enumerated_policies(self):
        rng = random.Random(2026110603)
        for trial in range(20):
            model = {'assumptions': 'Authored exhaustive check', 'loss_units': 'synthetic units',
                     'hypotheses': [{'id': str(i), 'prior': rng.randrange(1, 5)} for i in range(3)],
                     'decisions': [{'id': str(a), 'loss': {str(h): rng.randrange(5) for h in range(3)}}
                                   for a in range(2)],
                     'probes': [{'id': str(q), 'cost': str(Fraction(rng.randrange(4), 5)),
                                 'outcomes': {str(h): str(rng.randrange(2)) for h in range(3)}} for q in range(2)]}

            def trees(worlds, available):
                for decision in model['decisions']:
                    yield {'action': 'stop', 'decision': decision['id']}
                for q in available:
                    probe = model['probes'][q]
                    partitions = {}
                    for h in worlds:
                        partitions.setdefault(probe['outcomes'][h], []).append(h)
                    labels = list(partitions)
                    child_trees = [list(trees(partitions[label], [j for j in available if j != q])) for label in labels]
                    for selected in itertools.product(*child_trees):
                        yield {'action': 'probe', 'probe': probe['id'],
                               'branches': {label: {'next': child} for label, child in zip(labels, selected)}}

            total = sum(h['prior'] for h in model['hypotheses'])
            values = [sum(Fraction(h['prior'], total)*execute_policy(model, tree, h['id'])
                          for h in model['hypotheses']) for tree in trees(['0', '1', '2'], [0, 1])]
            result = plan(model, depth=2)
            with self.subTest(trial=trial):
                self.assertEqual(min(values), Fraction(result['expected_total_loss']))


if __name__ == '__main__':
    unittest.main()

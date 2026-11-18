from fractions import Fraction as Q
import itertools
import unittest

from .checks import enumerated_cost, full_world_optimum, mask_distribution
from .model import (Problem, bellman_optimum, execute, individual_recovery_optimum,
                    optimal_order, optimum, order_cost)


class RecoveryModelTests(unittest.TestCase):
    def test_cost_and_probability_contract(self):
        for p, c, f, b in [((Q(3, 2),), (1,), 2, 0), ((Q(1, 2),), (0,), 2, 0),
                           ((Q(1, 2),), (1,), 0, 0), ((Q(1, 2),), (1,), 2, -1),
                           ((0.5,), (1,), 2, 0), ((True,), (1,), 2, 0),
                           ((), (), 2, 0), ((Q(1, 2),), (1, 2), 2, 0)]:
            with self.subTest(p=p, c=c, f=f, b=b), self.assertRaises(ValueError):
                Problem(p, c, f, b)

    def test_any_missing_payload_leaves_both_parities_possible(self):
        for known in itertools.product((None, 0, 1), repeat=4):
            possible = {sum(bits) % 2 for bits in itertools.product((0, 1), repeat=4)
                        if all(value is None or bits[i] == value for i, value in enumerate(known))}
            self.assertEqual(len(possible), 2 if None in known else 1)

    def test_exact_order_and_recovery_regime(self):
        p, c = (Q(9, 10), Q(1, 2), Q(4, 5)), (1, 2, 1)
        problem = Problem(p, c, 12, Q(1, 2))
        self.assertEqual(optimal_order(problem), (1, 2, 0))
        self.assertEqual(optimum(problem), Q(277, 25))
        self.assertEqual(optimum(Problem(p, c, 6, Q(1, 2))), 6)
        boundary = Problem(p, c, Q(85, 9), Q(1, 2))
        self.assertEqual(order_cost(boundary, optimal_order(boundary)), boundary.recovery)

    def test_order_matches_all_permutations_by_mask_execution(self):
        problem = Problem((Q(1), Q(3, 4), Q(1, 3), Q(2, 3)), (1, 3, 2, 1), 20)
        self.assertEqual(order_cost(problem, optimal_order(problem)),
                         min(enumerated_cost(problem, order)
                             for order in itertools.permutations(range(4))))

    def test_full_world_solver_matches_closed_form(self):
        for p in itertools.product((Q(1, 4), Q(3, 4)), repeat=3):
            for f in (2, 20):
                problem = Problem(p, (1, 2, 1), f, Q(1, 2))
                self.assertEqual(optimum(problem), full_world_optimum(problem))
                self.assertEqual(optimum(problem), bellman_optimum(problem))

    def test_zero_and_certain_availability(self):
        self.assertEqual(optimum(Problem((0, 1), (1, 1), 100)), 100)
        certain = Problem((1, 1), (1, 2), 10, 1)
        self.assertEqual(optimum(certain), 4)
        self.assertEqual(optimal_order(Problem((1, Q(1, 2)), (1, 2), 10)), (1, 0))

    def test_setup_can_reverse_the_choice(self):
        self.assertEqual(optimum(Problem((Q(3, 4),), (1,), 4)), 2)
        self.assertEqual(optimum(Problem((Q(3, 4),), (1,), 4, 3)), 4)

    def test_execution_correct_on_all_payloads_and_masks(self):
        problem = Problem((Q(9, 10), Q(1, 2), Q(4, 5)), (1, 2, 1), 12, Q(1, 2))
        for payload in itertools.product((0, 1), repeat=3):
            expected = Q(0)
            for mask, weight in mask_distribution(problem.probabilities).items():
                answer, cost, actions = execute(problem, payload, mask)
                self.assertEqual(answer, sum(payload) % 2)
                if not all(mask):
                    self.assertEqual(actions[-1], 'recover')
                    self.assertEqual(len([i for i in actions[:-1] if mask[i] == 0]), 1)
                expected += weight * cost
            self.assertEqual(expected, optimum(problem))

    def test_correlations_change_optimum_at_fixed_marginals(self):
        problem = Problem((Q(1, 2), Q(1, 2)), (1, 1), 4)
        correlated = {(0, 0): Q(1, 2), (1, 1): Q(1, 2)}
        anticorrelated = {(0, 1): Q(1, 2), (1, 0): Q(1, 2)}
        self.assertEqual(full_world_optimum(problem), 4)
        self.assertEqual(full_world_optimum(problem, correlated), Q(7, 2))
        self.assertEqual(full_world_optimum(problem, anticorrelated), 4)

    def test_silent_wrong_payload_breaks_zero_error(self):
        # A completeness-only gate accepts both items, despite a corrupted bit.
        truth, packet = (0, 1), {0: 1, 1: 1}
        self.assertEqual(set(packet), {0, 1})
        self.assertNotEqual(sum(packet.values()) % 2, sum(truth) % 2)

    def test_individual_recovery_is_a_different_access_contract(self):
        problem = Problem((Q(9, 10), Q(1, 2), Q(4, 5)), (1, 2, 1), 12, Q(1, 2))
        self.assertEqual(individual_recovery_optimum(problem, (3, 3, 3)), Q(32, 5))
        self.assertLess(individual_recovery_optimum(problem, (3, 3, 3)), optimum(problem))

    def test_increasing_recovery_cost_cannot_reduce_optimum(self):
        costs = [optimum(Problem((Q(2, 3), Q(3, 4)), (1, 2), f)) for f in range(1, 12)]
        self.assertEqual(costs, sorted(costs))


if __name__ == '__main__':
    unittest.main()

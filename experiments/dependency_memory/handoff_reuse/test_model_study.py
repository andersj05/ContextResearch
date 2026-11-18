import unittest
from fractions import Fraction
from itertools import permutations

from . import online, verification


class IndependentFormulations(unittest.TestCase):
    def test_fixed_order_prefix_formula_with_dependent_masks(self):
        # Enumerate the actual stopping path under unequal, non-product masses.
        outcomes = {(1, 1, 1): Fraction(2, 9), (0, 1, 0): Fraction(3, 9), (1, 0, 0): Fraction(4, 9)}
        costs = [2, 3, 5]
        for order in permutations(range(3)):
            executed = Fraction(0)
            for mask, probability in outcomes.items():
                cost = 1
                for item in order:
                    cost += costs[item]
                    if not mask[item]:
                        cost += 17
                        break
                executed += probability * cost
            prefix = [sum(p for mask, p in outcomes.items() if all(mask[i] for i in order[:j])) for j in range(4)]
            formula = 1 + sum(costs[item] * prefix[j] for j, item in enumerate(order)) + (1 - prefix[-1]) * 17
            self.assertEqual(formula, executed)

    def test_identifier_scope_survives_both_boundaries(self):
        rows = [("s", "e", str(i), str(i + 10)) for i in range(6)]
        for cue in (rows[0][:3], None):
            four = online.compact(rows, 4, cue)
            two = online.compact(four, 2, cue)
            self.assertEqual(two, online.compact(rows, 2, cue))
            self.assertEqual(rows[0] in two, cue is not None)

    def test_saved_evidence_and_native_replies(self):
        result = verification.verify()
        self.assertEqual(result["distinct_threads"], result["model_decisions"])
        self.assertEqual(result["single_cut_equivalent"], 72)
        self.assertEqual(result["exact_matcher_agreements"], 72)

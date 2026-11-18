import unittest
from fractions import Fraction
from itertools import product

from . import enumerate_codes, evidence, model, sparse


class ReceiptTests(unittest.TestCase):
    def test_adaptive_companion_purchase_on_ambiguous_cell(self):
        # Three compatible worlds. After buying B, A is still ambiguous in two.
        # In the singleton companion branch the decoder saves the expensive read.
        self.assertEqual(enumerate_codes.cell_costs(2, (2, 0, 1, 1), (9, 1)), (31, 27, 4, 2))

    def test_availability_threshold_moves_with_demand(self):
        for p in (Fraction(3, 4), Fraction(4, 5), Fraction(9, 10)):
            pair = model.Pair((4, 1), (p, p), (1, 1))
            a, b, coded = pair.gains()
            self.assertEqual((a, b), (4, 1))
            self.assertEqual(coded, 5 * p)
            self.assertEqual(model.best_saving([pair], 1), max(4, 5 * p))

    def test_delayed_pair_selection_costs_an_exact_half_read(self):
        pair = model.Pair((Fraction(1, 4),) * 2, (1, 1), (1, 1))
        self.assertEqual(model.best_saving([pair, pair], 1), Fraction(1, 2))
        self.assertEqual(model.best_saving([pair, pair], 2), 1)

    def test_fitted_signed_pattern_and_heldout_unseen_failure(self):
        rows = ["FFPP", "FFPP", "FFPP", "PPPF"]
        receipt = model.fit_receipt(rows, [1] * 4)
        self.assertEqual(dict(receipt.pattern), {0: "F", 1: "F", 2: "P", 3: "P"})
        for values in product("PF", repeat=4):
            for i, sign in receipt.decode(receipt.encode(values)).items():
                self.assertEqual(values[i], sign)

    def test_train_rows_and_coordinate_patterns_are_independent_searches(self):
        rows, mass, weights = ["PPF", "FPF", "FFF", "FPP"], [4, 2, 1, 3], [2, 5, 4]
        optimum = model.fit_receipt(rows, weights, mass)
        candidates = [model.first_literal(weights)]
        for signs in product("PF-", repeat=3):
            pattern = tuple((i, s) for i, s in enumerate(signs) if s != "-")
            candidates.append(model.Receipt(False, pattern))
        def value(receipt):
            return sum(w * sum(weights[i] for i in receipt.decode(receipt.encode(row))) for row, w in zip(rows, mass))
        self.assertEqual(value(optimum), max(map(value, candidates)))

    def test_sparse_escape_is_a_real_word_and_bad_words_fail(self):
        for plain in (True, False):
            ids = {4, 33, 52}
            word = sparse.encode(ids, 64, 2, plain)
            self.assertIsNone(sparse.decode(word, 64, 2, plain))
            self.assertEqual(sparse.decode(sparse.encode({3, 19}, 64, 2, plain), 64, 2, plain), {3, 19})
            with self.assertRaises(ValueError):
                sparse.decode(1 << 24, 64, 2, plain)

    def test_saved_results_reproduce(self):
        self.assertEqual(evidence.verify()["held_out_patches"], 32)

from itertools import product
import unittest

from . import finite, literal, model, timing
from .blocks import BlockCode


class ScopeHandoffTests(unittest.TestCase):
    def test_an_action_costs_less_than_reconstruction(self):
        self.assertEqual(model.reread_limits(1000, 5), (31, 16))
        self.assertEqual(finite.exhaustive_game(4, 1, range(16), (1,) * 4), (2, 1, 32768))

    def test_reference_can_be_nonzero_and_unknown_to_encoder(self):
        labels = model.scope_labels(11, 2)
        reference = {0, 2, 4, 7}
        for i in range(11):
            source = reference ^ {i}
            delta = model.encode(source, labels) ^ model.encode(reference, labels)
            for scope in ({0, 3, 7}, set(range(11)), set()):
                answer = model.scope_answer(labels, delta, scope, (1,) * 11,
                                            lambda j: (j in source) != (j in reference))
                self.assertEqual(answer, i in scope)

    def test_two_flips_in_one_group_cancel_in_the_short_sketch(self):
        _, labels = model.group_labels(["a::first", "a::second", "b::third"])
        source, reference = {0, 2}, {1, 2}
        short = model.encode(source, labels) ^ model.encode(reference, labels)
        self.assertEqual(model.decode_groups(short, 2), [])
        self.assertIsNone(model.guarded_groups(model.guarded_message(source),
                                               model.guarded_message(reference), labels))
        code = BlockCode(labels)
        self.assertEqual(code.decode(code.encode(source) ^ code.encode(reference)), {0, 1})

    def test_mixed_group_code_including_several_field_chunks(self):
        labels = [73] * 10 + [9] * 8 + [2] * 7 + [6] * 5 + [81] * 3 + [1]
        code = BlockCode(labels)
        self.assertEqual(code.bits, 18)
        source = set(range(0, len(labels), 3))
        for coordinates in code.positions.values():
            for mask in range(1 << len(coordinates)):
                flips = {i for j, i in enumerate(coordinates) if mask & (1 << j)}
                self.assertEqual(code.decode(code.encode(source) ^ code.encode(source ^ flips)), flips)

    def test_extra_groups_can_exceed_two_largest_bound(self):
        code = BlockCode([82, 3, 7, 11])
        self.assertEqual((code.two_largest, code.lower_bits, code.bits), (2, 3, 3))
        for i in range(4):
            self.assertEqual(code.decode(code.encode({i})), {i})

    def test_fingerprint_collision_for_each_fixed_nonzero_difference(self):
        matrices = list(product(range(8), repeat=2))
        for delta in range(1, 8):
            collisions = sum(all((row & delta).bit_count() % 2 == 0 for row in matrix)
                             for matrix in matrices)
            self.assertEqual(4 * collisions, len(matrices))

    def test_literal_control_decodes_consecutive_messages_without_lengths(self):
        for n in range(1, 9):
            sources = [{i for i in range(n) if word & (1 << i)} for word in range(1 << n)]
            remaining = "".join(literal.encode(n, fails) for fails in sources)
            for expected in sources:
                found, remaining = literal.decode(n, remaining)
                self.assertEqual(found, expected)
            self.assertEqual(remaining, "")

    def test_one_child_bit_can_be_impossible_even_with_unlimited_parent_bits(self):
        self.assertIsNone(timing.parent_width({0: 0, 1: 1, 2: 1, 3: 1}))
        self.assertEqual(timing.parent_width({0: 0, 1: 1, 2: 2, 3: 3}), 2)
        self.assertEqual(timing.parent_width({0: 0, 3: 1, 12: 2, 15: 3}), 2)

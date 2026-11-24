import unittest
from collections import defaultdict
from itertools import combinations

from . import equality, progressive, regression_coverage, two_bit
from .timing import linear_rank


class TwoBitTests(unittest.TestCase):
    def test_two_bits_distinguish_an_odd_cycle_but_not_a_four_clique(self):
        edges = [(i, (i + 1) % 5) for i in range(5)]
        self.assertEqual(two_bit.coordinate_code(5, 31, edges)[0], 2)
        self.assertEqual(two_bit.coordinate_code(4, 15, list(combinations(range(4), 2)))[0], 3)
        self.assertEqual(two_bit.coordinate_code(5, 0, edges)[0], 0)

    def test_overlapping_scopes_force_a_connected_component_up_to_complement(self):
        triples = (0b00111, 0b11100)
        rows = [r for s in triples for r in two_bit.scope_rows(s)]
        images = {tuple((x & r).bit_count() % 2 for r in rows) for x in range(32)}
        self.assertEqual(len(images), 16)
        self.assertEqual(linear_rank(rows), 4)
        self.assertEqual(linear_rank(rows + two_bit.scope_rows(3)), 5)

    def test_each_certificate_matches_the_complete_preimage(self):
        for n in range(1, 5):
            for base in range(1 << n):
                code = equality.ComparisonCode(n, base)
                for method in ("green", "count", "dictionary"):
                    cells = defaultdict(set)
                    for x in range(1 << n):
                        cells[code.word(method, x)].add(x)
                    for word, cell in cells.items():
                        for y in range(1 << n):
                            outcomes = {x == y for x in cell}
                            expected = "fetch" if len(outcomes) > 1 else ("equal" if True in outcomes else "different")
                            self.assertEqual(code.decide(method, word, y), expected)

    def test_fetches_only_the_unseen_suffix_of_a_multibyte_gap(self):
        n = 10000
        x = (1 << 6) | (1 << 510)
        y = (1 << 6) | (1 << 3000)
        for fmt in ("gaps", "sparse"):
            a, b = progressive.pack(fmt, n, x), progressive.pack(fmt, n, y)
            self.assertGreater(len(a), 1)
            self.assertEqual(progressive.decide(fmt, n, a[0], y, b), "fetch")
            self.assertEqual(progressive.unpack(fmt, n, a[:1] + a[1:]), x)
            self.assertEqual(progressive.decide(fmt, n, a[0], 0, progressive.pack(fmt, n, 0)), "different")

    def test_single_test_counterexample_and_correction(self):
        raw = progressive.pack("gaps", 1, 1)
        self.assertEqual(raw, bytes([1, 0]))
        self.assertEqual(progressive.decide("gaps", 1, raw[0], 1, raw), "fetch")
        self.assertEqual(progressive.decide("gaps", 1, raw[0], 1, raw, singleton_fix=True), "equal")

    def test_green_exit_preserves_skips_and_absences(self):
        grade = {"workspace": "suite", "exit_code": 0, "cases": [{"name": "a", "status": "passed"},
                                                                {"name": "b", "status": "skipped"}]}
        out = regression_coverage.transitions(grade, ("a", "b", "c"))
        self.assertEqual(out["coverage"], "some")
        self.assertEqual(out["observed"], {"a": "passed", "b": "skipped", "c": "absent"})

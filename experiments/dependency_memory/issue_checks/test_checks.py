"""Independent small cases for sampling partial fixes and adjudicating a public check."""
import unittest

from .analysis import assertion_verdict, measure, suite_verdict
from .candidates import apply_edits, edits, partials


class CandidateTests(unittest.TestCase):
    def test_split_edits_recover_both_intermediate_modules(self):
        base = b"a = 1\r\n# stable\r\nb = 2"
        head = b"a = 3\r\n# stable\r\nb = 4"
        rows, admitted = partials(base, head)
        self.assertEqual(set(admitted.values()), {
            b"a = 1\r\n# stable\r\nb = 4", b"a = 3\r\n# stable\r\nb = 2",
        })
        self.assertEqual([r["disposition"] for r in rows],
                         ["admitted", "admitted", "same as only-1", "same as omit-1"])

    def test_insertion_deletion_and_no_final_newline_round_trip(self):
        old = "word = 'é'\nvalue = 3\n# end".encode()
        new = "# top\nword = 'é'\n# end".encode()
        self.assertEqual(apply_edits(old, edits(old, new)), new)
        with self.assertRaises(ValueError):
            apply_edits(old, [(1, 2, ""), (0, 1, "")])

    def test_invalid_partial_and_endpoints_never_enter_frame(self):
        self.assertFalse(partials(b"x = 1\n", b"x = 2\n")[1])
        base = b"x = 1\n2\nz = 3\n"
        head = b"items = (\n2\n)\n"
        rows, admitted = partials(base, head)
        self.assertIn("syntax failure", {r["disposition"] for r in rows})
        self.assertFalse(admitted)

    def test_cap_counts_unique_compilable_modules_in_source_order(self):
        old = b"a = 1\n# A\nb = 2\n# B\nc = 3\n"
        new = b"a = 4\n# A\nb = 5\n# B\nc = 6\n"
        rows, admitted = partials(old, new, cap=1)
        self.assertEqual(list(admitted), ["omit-1"])
        self.assertEqual(sum(r["disposition"] == "over cap" for r in rows), 5)


class DecisionTests(unittest.TestCase):
    def test_behavioral_exception_and_transport_loss_get_distinct_verdicts(self):
        for status, rc, assertions, expected in (
            ("exception", 0, 0, False), ("timeout", 124, 0, None),
            ("pass", 0, 0, None), ("pass", 0, 2, True), ("assertion failed", 0, 1, False),
        ):
            self.assertIs(assertion_verdict({"status": status, "rc": rc, "assertions": assertions}), expected)

    def test_old_suite_compares_named_base_passes(self):
        baseline = {"cases": {"a": "passed", "b": "failure"}}
        self.assertTrue(suite_verdict(baseline, {"rc": 1, **baseline}, upstream=False))
        changed = {"rc": 1, "cases": {"a": "failure", "b": "passed"}}
        self.assertFalse(suite_verdict(baseline, changed, upstream=False))
        incomplete = {"rc": 2, "cases": {"a": "passed"}}
        self.assertIsNone(suite_verdict(baseline, incomplete, upstream=False))
        self.assertIsNone(suite_verdict(baseline, {"rc": 0, "cases": {"b": "passed"}}, upstream=True))

    def test_skip_cannot_cover_an_independent_pass(self):
        baseline = {"cases": {"a": "passed", "b": "skipped"}}
        self.assertFalse(suite_verdict(baseline, {"rc": 0, "cases": {"a": "skipped", "b": "passed"}}, upstream=True))
        self.assertFalse(suite_verdict(baseline, {"rc": 1, "cases": {"a": "passed", "b": "error"}}, upstream=True))

    def test_incremental_catches_and_false_rejections_condition_on_original(self):
        rows = [dict(zip(("original", "second", "old_suite", "upstream"), data)) for data in [
            (True, False, True, False), (True, False, False, False), (True, True, True, False),
            (False, False, True, False), (True, False, True, True), (True, None, True, False),
        ]]
        counts = measure(rows)
        self.assertEqual([counts[k] for k in ("fully_observed", "original_pass_upstream_fail", "second_catches",
                         "second_misses", "additional_beyond_old_suite", "second_false_rejections")], [5, 4, 2, 1, 1, 1])

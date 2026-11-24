import unittest

from .patch_selection import added_failures, case_counts, select, stages


class PatchSelectionTests(unittest.TestCase):
    def test_an_inconclusive_check_cannot_veto_a_revision(self):
        for observation in ("timeout", "unreached", "unavailable", "unknown"):
            with self.subTest(observation=observation):
                self.assertEqual(select("veto", "pass", observation, True), ("A", True))
                self.assertEqual(select("veto", observation, "exception", True), ("A", False))
        self.assertEqual(select("veto", "pass", "exception", True), ("first", True))
        self.assertEqual(select("veto", "pass", "exception", False), ("A", False))

    def test_stopping_and_reverting_charge_different_calls(self):
        self.assertEqual(stages("reader", "stop", "first"), ["first", "reader"])
        self.assertEqual(stages("reader", "veto", "first"), ["first", "reader", "review", "A"])
        self.assertEqual(stages("reviewer", "stop", "A"), ["first", "review", "A"])
        self.assertEqual(stages("suite", "stop", "first"), ["first"])

    def test_only_comparable_completed_runs_support_a_count_veto(self):
        def measured(passed, failed, skipped=1, command="same", errors=0, rc=None):
            suite = {"command": [command], "rc": int(bool(failed or errors)) if rc is None else rc,
                     "counts": {"passed": passed, "failure": failed, "skipped": skipped, "error": errors}}
            return case_counts({"smoke": {"rc": 0}, "public_suite": suite})

        first = measured(5, 1)
        self.assertTrue(added_failures(first, measured(4, 2)))
        for candidate in (first, measured(6, 0), measured(3, 2), measured(4, 2, skipped=2),
                          measured(4, 2, command="another"), measured(4, 2, errors=1),
                          measured(0, 0), measured(6, 0, rc=1), None):
            self.assertFalse(added_failures(first, candidate))
        self.assertFalse(added_failures(None, first))

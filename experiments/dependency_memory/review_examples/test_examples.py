import unittest

from ..repair_check_pilot.intake import read
from .checks import arguments
from .common import ARMS, CASES, OUT, PRIOR
from .design import packets, schedule
from . import repair


class HistoricalExamples(unittest.TestCase):
    def test_assignment_and_information_in_common(self):
        rows = schedule()
        self.assertEqual(len({r["id"] for r in rows}), 36)
        observations = read(OUT / "observations.json")
        for case in CASES:
            for block in range(1, 7):
                self.assertCountEqual([r["arm"] for r in rows if r["case"] == case and r["block"] == block], ARMS)
            text = packets(case, observations[case])
            before, after = text["decision"].split("\n\nReturn the complete replacement")
            self.assertEqual(text["decision"].encode(), (PRIOR / "packets" / (case + "-decision.txt")).read_bytes())
            for arm in ARMS[1:]:
                self.assertTrue(text[arm].startswith(before + "\n\nOne observed public call"))
                self.assertTrue(text[arm].endswith("\n\nReturn the complete replacement" + after))
            if case == "sympy-28696":
                self.assertEqual(text["comparison"].replace("19, -1, evaluate=True", "19, -1, evaluate=False"), text["targeted"])

    def test_displayed_calls_excluded_from_both_grids(self):
        for case in CASES:
            group = arguments(case)
            default = case == "click-2365"
            self.assertEqual(len(group["primary"]), 48)
            self.assertEqual(len(group["extension"]), 96)
            for example in group["examples"]:
                self.assertNotIn(example, group["primary"])
                self.assertNotIn(example + [default], group["extension"])
            self.assertEqual(len({repr(args) for args in group["extension"]}), 96)

    def test_repair_packets_differ_only_in_recorded_candidate_output(self):
        fixed = repair.candidates()
        for case, candidate in fixed.items():
            reference = repair.packet(case, "reference", candidate)
            measured = repair.packet(case, "measured", candidate)
            self.assertNotEqual(candidate["expected"], candidate["actual"])
            self.assertEqual(reference.count("(not supplied)"), 1)
            self.assertEqual(reference.replace("(not supplied)", candidate["actual"]), measured)
            self.assertEqual(measured.count(candidate["method"]), 1)
            for block in range(1, 5):
                arms = [r["arm"] for r in repair.schedule() if r["block"] == block and r["case"] == case]
                self.assertCountEqual(arms, repair.ARMS)


if __name__ == "__main__":
    unittest.main()

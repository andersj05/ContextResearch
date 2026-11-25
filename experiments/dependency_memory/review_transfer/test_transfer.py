import unittest

from experiments.dependency_memory.repair_check_pilot.intake import read
from experiments.dependency_memory.review_transfer.design import ARMS, CASES, render, schedule
from experiments.dependency_memory.review_transfer.frame import OUT
from experiments.dependency_memory.review_transfer.test_contracts import compare


class AuditTests(unittest.TestCase):
    def test_changed_input_under_unchanged_header_and_later_text_check(self):
        base = "def test_x():\n    with pytest.raises(ValueError) as e:\n        f(1)\n"
        new = base.replace("f(1)", "f(2)") + "    assert str(e.value) == 'two'\n"
        row, = compare(base,new)["assertions"]
        self.assertTrue(row["touched"])
        self.assertFalse(row["equivalent_in_parent"])
        self.assertEqual(row["type"],"ValueError")
        self.assertIn("str(e.value)",row["captured_checks"][0]["text"])
        self.assertFalse(compare(new,"\n"+new)["assertions"])

    def test_each_current_packet_contains_the_known_decision(self):
        all_inputs = read(OUT/"formatting-sources.json")
        methods = read(OUT/"formatting-methods.json")
        for case, spec in all_inputs.items():
            current = spec["messages"][-1]
            self.assertLessEqual(current["edited"] or current["published"],spec["cutoff"])
            self.assertEqual(current["id"],CASES[case][2])
            for arm in ARMS:
                text = render(case,spec,methods[case]["start"]["method"],arm)
                self.assertEqual(text.count(current["body"].strip().replace("\r\n","\n")),int(arm != "without"))
                self.assertIn(methods[case]["start"]["method"], text)
            for block in range(1,7):
                self.assertCountEqual([r["arm"] for r in schedule(CASES) if r["block"]==block and r["case"]==case],ARMS)

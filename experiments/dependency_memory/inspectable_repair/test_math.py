import contextlib
from fractions import Fraction
import io
import tempfile
from pathlib import Path
import unittest

from . import math_tasks as tasks, math_audit, runner
from ..rollback_pilot.records import strict_loads, wire


class MathTests(unittest.TestCase):
    def test_fixed_complete_ladder_and_readable_prompts(self):
        cohort = tasks.generate()
        self.assertEqual(cohort, tasks.generate())
        self.assertEqual(len({t["id"] for t in cohort}), 24)
        self.assertEqual(len({t["prompt"] for t in cohort}), 24)
        for family in tasks.FAMILIES:
            for level in tasks.LEVELS:
                self.assertEqual(sum(t["family"] == family and t["level"] == level for t in cohort), 2)
        self.assertTrue(all(len(t["prompt"].splitlines()) == 5 for t in cohort))
        with self.assertRaises(ValueError):
            tasks.generate(per_family=8)

    def test_all_prompt_derived_answers_agree_across_seeds(self):
        for seed in (tasks.SEED, 7, 19):
            for task in tasks.generate(seed):
                with self.subTest(seed=seed,task=task["id"]):
                    expected, _ = math_audit.solve(task["family"],task["prompt"])
                    self.assertEqual(tasks.oracle(task)[0], expected)

    def test_known_small_combinatorial_cases(self):
        # Six paths across a 2x2 grid: 2 have one turn, 2 have two, 2 have three.
        for turns in (1,2,3):
            self.assertEqual(tasks.oracle({"family":"paths","data":{"east":2,"north":2,"turns":turns,"blocked":[]}})[0], "2")
        # Two nonadjacent red and two blue around a circle have one orbit.
        self.assertEqual(tasks.oracle({"family":"necklaces","data":{"counts":[2,2],"restriction":"red"}})[0], "1")
        # One of each color: clockwise and counterclockwise remain distinct.
        self.assertEqual(tasks.oracle({"family":"necklaces","data":{"counts":[1,1,1],"restriction":"all"}})[0], "2")
        # Empty conditioning events are rejected, never assigned probability zero.
        with self.assertRaisesRegex(ValueError, "Empty conditioning"):
            tasks.oracle({"family":"probability","data":{"counts":[1,1],"values":[1,2],"draw":1,"threshold":9,"blue_parity":0,"red":1}})

    def test_fraction_equivalence_and_invalid_formats(self):
        task = next(t for t in tasks.generate() if t["family"] == "probability")
        p = Fraction(tasks.oracle(task)[0])
        self.assertTrue(tasks.grade(task,wire({"answer":f"{2*p.numerator}/{2*p.denominator}","explanation":""}))["correct"])
        for answer in ("1/0", "0.5", "-1/2", "01/2", "1 / 2", "1e3", "9"*31+"/2"):
            self.assertEqual(tasks.grade(task,wire({"answer":answer,"explanation":""}))["status"],"invalid")
        for text in ('{"answer":"1/2","answer":"1/3","explanation":""}', '{"answer":0,"explanation":""}', "x"*8193):
            self.assertEqual(tasks.grade(task,text)["status"], "invalid")
        self.assertEqual(tasks.grade(task,wire({"answer":"2/1","explanation":""}))["status"],"incorrect")

    def test_private_checker_is_absent_and_only_failed_attempt_changes(self):
        for task in tasks.generate():
            task = {**task, "private_answer":"PRIVATE_SENTINEL"}
            failed = wire({"answer":"0","explanation":"Earlier attempt"})
            initial = strict_loads(tasks.render(task))
            keep = strict_loads(tasks.render(task,"keep",failed))
            remove = strict_loads(tasks.render(task,"remove",failed))
            self.assertEqual(set(initial),{"instruction","task"})
            self.assertEqual(keep.pop("failed_attempt"),failed)
            self.assertIsNone(remove.pop("failed_attempt"))
            self.assertEqual(keep,remove)
            self.assertNotIn("PRIVATE_SENTINEL",wire(initial))

    def test_math_fixture_end_to_end_and_independent_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)/"math"
            manifest = runner.prepare(folder,fixture=True,suite="math-v1")
            self.assertEqual((manifest["task_count"],manifest["max_calls"],manifest["seed"]),(24,72,tasks.SEED))
            with contextlib.redirect_stdout(io.StringIO()):
                result = runner.run(folder)
            self.assertEqual(result["admitted_calls"],72)
            self.assertEqual(result["paired"],{"keep_wins":6,"remove_wins":6,"both_correct":12,"both_wrong":0,"incomplete":0})
            self.assertEqual(runner.verify(folder)["received_regraded"],72)
            self.assertEqual(math_audit.audit(folder)["received_grades_checked"],72)
            self.assertEqual(runner.view(folder)["suite"],"math-v1")
            with self.assertRaisesRegex(ValueError,"already started"):
                runner.run(folder)

    def test_legacy_saved_evidence_remains_verifiable(self):
        folder = runner.ROOT/"experiments/dependency_memory/results/inspectable_luna56_low_2026-10-16"
        self.assertEqual(runner.verify(folder)["received_regraded"],30)
        self.assertEqual(runner.view(folder)["analysis"]["initial_correct"],21)

    def test_unknown_suite_rejected(self):
        with self.assertRaisesRegex(ValueError,"Unknown benchmark"):
            runner.task_suite("math-v999")


if __name__ == "__main__":
    unittest.main()

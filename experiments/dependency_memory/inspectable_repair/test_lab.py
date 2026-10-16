import contextlib
import io
import itertools
from pathlib import Path
import tempfile
import unittest

from . import tasks, runner
from ..rollback_pilot.records import wire, strict_loads


class TaskTests(unittest.TestCase):
    def test_fixed_balanced_readable_cohort(self):
        cohort = tasks.generate()
        self.assertEqual(cohort, tasks.generate())
        self.assertEqual(len({t["id"] for t in cohort}), 24)
        self.assertTrue(all(len(t["prompt"].splitlines()) <= 11 for t in cohort))
        self.assertEqual({f: sum(t["family"] == f for t in cohort) for f in ("ledger", "schedule", "dependencies")},
                         {"ledger": 8, "schedule": 8, "dependencies": 8})

    def test_ledger_against_cancelled_set_formulation(self):
        for seed in range(20):
            for task in tasks.generate(seed):
                if task["family"] != "ledger":
                    continue
                data = task["data"]
                voided = {e["target"] for e in data["events"] if e["kind"] == "void"}
                deposits = sum(e["amount"] for e in data["events"] if e["kind"] == "credit" and e["id"] not in voided)
                withdrawals = sum(e["amount"] for e in data["events"] if e["kind"] == "debit" and e["id"] not in voided)
                self.assertEqual(int(tasks.oracle(task)[0]), data["opening"] + deposits - withdrawals)

    def test_schedule_against_weighted_interval_dynamic_program(self):
        for seed in range(20):
            for task in tasks.generate(seed):
                if task["family"] != "schedule":
                    continue
                jobs = sorted(task["data"]["jobs"], key=lambda j: (j["end"], j["id"]))
                best = [(0, "")]
                for index, job in enumerate(jobs):
                    previous = max([i+1 for i in range(index) if jobs[i]["end"] <= job["start"]], default=0)
                    take = (best[previous][0] + job["value"], ",".join(sorted(filter(None, best[previous][1].split(",") + [job["id"]]))))
                    best.append(min((best[-1], take), key=lambda x: (-x[0], x[1])))
                self.assertEqual(tasks.oracle(task)[0], best[-1][1])

    def test_dependencies_against_forbidden_assignment_sets(self):
        universe = set(itertools.product((1, 2, 3), repeat=3))
        for seed in range(12):
            for task in tasks.generate(seed):
                if task["family"] != "dependencies":
                    continue
                allowed = universe.copy()
                for rule in task["data"]["rules"]:
                    a, b = ord(rule["if_package"])-65, ord(rule["then_package"])-65
                    forbidden = {v for v in universe if v[a] == rule["if_version"] and v[b] not in rule["allowed"]}
                    allowed -= forbidden
                actual = tuple(int(s[1:]) for s in tasks.oracle(task)[0].split(","))
                self.assertEqual(actual, sorted(allowed)[-1])

    def test_exact_answer_format_and_strict_json(self):
        task = tasks.generate()[0]
        answer = tasks.oracle(task)[0]
        self.assertTrue(tasks.grade(task, wire({"answer": answer, "explanation": "A short check."}))["correct"])
        for text in ('{"answer":"1","answer":"2","explanation":""}', '{"answer":true,"explanation":""}',
                     wire({"answer": answer+".0", "explanation": ""}), "```json\n{}\n```", "x"*8193):
            self.assertEqual(tasks.grade(task, text)["status"], "invalid")

    def test_treatment_changes_only_failed_record(self):
        task = {**tasks.generate()[0], "private_answer": "EVALUATOR_SENTINEL"}
        failed = wire({"answer": "0", "explanation": "Wrong intermediate work."})
        keep = strict_loads(tasks.render(task, "keep", failed))
        remove = strict_loads(tasks.render(task, "remove", failed))
        self.assertEqual(keep.pop("failed_attempt"), failed)
        self.assertIsNone(remove.pop("failed_attempt"))
        self.assertEqual(keep, remove)
        self.assertNotIn("EVALUATOR_SENTINEL", tasks.render(task))
        self.assertEqual(keep["task"], task["prompt"])


class RunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / "fixture"
        runner.prepare(self.folder, fixture=True, per_family=1)

    def run_quietly(self, transport=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return runner.run(self.folder, transport)

    def test_recorded_replay_grades_every_call_without_transport(self):
        result = self.run_quietly()
        self.assertEqual(result["admitted_calls"], 9)
        self.assertEqual(result["paired"], {"keep_wins": 1, "remove_wins": 1, "both_correct": 1, "both_wrong": 0, "incomplete": 0})
        verified = runner.verify(self.folder)
        self.assertEqual(verified["received_regraded"], 9)
        self.assertEqual(verified["real_model_calls"], 0)
        self.assertEqual(runner.view(self.folder)["evidence_kind"], "fixture")

    def test_started_allocation_cannot_be_retried(self):
        self.run_quietly()
        with self.assertRaisesRegex(ValueError, "already started"):
            self.run_quietly()

    def test_unknown_stops_and_keeps_all_unsent_tasks(self):
        class Broken:
            def generate(self, _):
                raise RuntimeError("sensitive provider text should not be saved")
        with self.assertRaises(RuntimeError):
            self.run_quietly(Broken())
        view = runner.view(self.folder)
        self.assertEqual(view["status"], "stopped")
        self.assertEqual(view["analysis"]["unknown_calls"], 1)
        self.assertEqual(len(view["tasks"]), 3)
        self.assertIsNone(view["analysis"]["remove_minus_keep_bounds"])
        self.assertNotIn("sensitive provider text", wire(view))
        self.assertTrue(runner.verify(self.folder)["passed"])

    def test_no_failures_is_unassessable_not_equivalence(self):
        cohort = runner.read(self.folder / "manifest.json")["tasks"]
        class Perfect:
            def generate(self, text):
                task = next(t for t in cohort if t["prompt"] == strict_loads(text)["task"])
                return {"text": wire({"answer": tasks.oracle(task)[0], "explanation": "fixture"}), "usage": {}}
        result = self.run_quietly(Perfect())
        self.assertEqual(result["admitted_calls"], 3)
        self.assertEqual(result["eligible"], 0)
        self.assertIsNone(result["arms"]["keep"]["success_fraction"])
        self.assertIsNone(result["remove_minus_keep_bounds"])

    def test_receipt_tampering_rejected(self):
        self.run_quietly()
        path = self.folder / "calls" / "ledger-01--initial.json"
        value = runner.read(path)
        value["text"] = "tampered"
        path.write_text(wire(value), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "integrity"):
            runner.verify(self.folder)

    def test_frozen_task_and_source_tampering_rejected(self):
        manifest = runner.read(self.folder / "manifest.json")
        source = next(iter(manifest["source_bindings"]))
        path = self.folder / "source" / source
        path.write_text("tampered", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "source changed"):
            runner.check_bundle(self.folder)

    def test_manifest_cannot_be_overwritten(self):
        with self.assertRaisesRegex(ValueError, "new directory"):
            runner.prepare(self.folder, fixture=True)

    def test_old_model_or_effort_preflight_cannot_authorize_new_allocation(self):
        for model, effort, listed in (("gpt-5.5", "medium", True), ("gpt-5.6-luna", "medium", True), ("gpt-5.6-luna", "low", False)):
            destination = Path(self.temp.name) / "new_live_allocation"
            with self.assertRaisesRegex(ValueError, "Preflight must match"):
                runner.prepare(destination, checked={"audit_passed": True, "model": model, "effort": effort, "model_listed": listed})
            self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()

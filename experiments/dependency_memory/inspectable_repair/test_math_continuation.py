import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from . import runner, client, math_continuation, math_report
from ..rollback_pilot.records import wire


class ContinuationTests(unittest.TestCase):
    def setUp(self):
        # Parent evidence must be inside the repository to use ordinary source bindings.
        self.temp = tempfile.TemporaryDirectory(dir=runner.ROOT/"tmp")
        self.addCleanup(self.temp.cleanup)
        self.parent = Path(self.temp.name)/"parent"
        self.child = Path(self.temp.name)/"child"
        manifest = runner.prepare(self.parent,fixture=True,suite="math-v1")
        scripted = runner.FixtureTransport(manifest["tasks"])
        class Interrupted:
            count = 0
            def generate(self,text):
                self.count += 1
                if self.count == 4:
                    raise client.ProtocolError(wire({"reason_code":"rpc_error","rpc_method":"account/read","rpc_numeric_code":-32603,"observation":{}}))
                return scripted.generate(text)
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(RuntimeError):
            runner.run(self.parent,Interrupted())

    def test_only_never_admitted_tasks_within_cumulative_budget(self):
        original = runner.receipts(self.parent)
        manifest = math_continuation.prepare(self.child,self.parent)
        self.assertEqual(manifest["task_count"],22)
        self.assertEqual(manifest["max_calls"],66)
        self.assertEqual(manifest["parent"]["admissions"],4)
        self.assertEqual(manifest["parent"]["excluded_task_ids"],["paths-L1-01","subsets-L1-01"])
        with contextlib.redirect_stdout(io.StringIO()):
            result = runner.run(self.child)
        self.assertEqual(result["admitted_calls"],66)
        self.assertFalse(set(original) & set(runner.receipts(self.child)))
        self.assertEqual(original,runner.receipts(self.parent))
        self.assertTrue(runner.verify(self.parent)["passed"])
        self.assertTrue(runner.verify(self.child)["passed"])
        report = math_report.summarize(self.parent,self.child)
        self.assertEqual(len(report["tasks"]),24)
        self.assertEqual(report["analysis"]["admitted_calls"],70)
        self.assertEqual(report["analysis"]["unknown_calls"],1)
        self.assertEqual(report["analysis"]["initial_known"],23)
        self.assertEqual(report["analysis"]["eligible"],23)
        self.assertEqual(report["initial_accuracy_completion_bounds"],[0,1/24])
        self.assertEqual(report["by_level"]["1"],{"planned":8,"known":7,"correct":0})

    def test_parent_tampering_prevents_dispatch(self):
        math_continuation.prepare(self.child,self.parent)
        path = self.parent/"calls/subsets-L1-01--initial.json"
        path.write_text("tampered",encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"differs from frozen"):
            runner.run(self.child)
        self.assertFalse((self.child/"events.jsonl").exists())

    def test_recursive_or_unfinished_parent_rejected(self):
        math_continuation.prepare(self.child,self.parent)
        with self.assertRaisesRegex(ValueError,"Only one continuation"):
            math_continuation.prepare(Path(self.temp.name)/"third",self.child)
        # A sealed phase cannot be overwritten.
        with self.assertRaisesRegex(ValueError,"new directory"):
            math_continuation.prepare(self.child,self.parent)


if __name__ == "__main__":
    unittest.main()

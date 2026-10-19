"""Never resend known or unknown original calls; keep fixed tasks and bounds."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from . import continuation, tasks
from ..inspectable_repair import runner
from ..rollback_pilot.records import strict_loads, wire, digest


class ContinuationTests(unittest.TestCase):
    def test_only_unsent_work_and_immutable_progress_independent_of_parent_outcomes(self):
        parent=runner.ROOT/"experiments/dependency_memory/results/explanation_ablation_2026-10-19"
        previous=runner.receipts(parent)
        original=runner.read(parent/"manifest.json")
        parent_hash=digest((parent/"events.jsonl").read_bytes())
        with tempfile.TemporaryDirectory(dir=runner.ROOT/"tmp") as temp:
            folder=Path(temp)/"continuation-fixture"
            m=continuation.prepare(folder,parent.relative_to(runner.ROOT),None,fixture=True)
            self.assertEqual(m["tasks"],original["tasks"])
            self.assertEqual(m["max_calls"]+len(previous),1200)
            self.assertEqual(m["historical_unknowns"],7)
            plan=continuation.next_work(m,previous)
            fresh=next(t["prompt"] for t,stage,_ in plan if stage=="initial")
            lookup={t["prompt"]:t for t in m["tasks"]}
            identities=[]
            class Fake:
                def generate(self,request):
                    b=strict_loads(request)
                    task=lookup[b["task"]]
                    if "feedback" not in b:
                        stage="initial"
                    else:
                        fields=b["failed_attempt"]
                        stage="keep" if all(v is not None for v in fields.values()) else "answer_only" if fields["answer"] is not None else "explanation_only" if fields["explanation"] is not None else "remove"
                    identity=task["id"]+"--"+stage
                    assert identity not in previous and identity not in identities
                    identities.append(identity)
                    expected=int(tasks.oracle(task)[0])
                    answer=expected+1 if stage=="initial" and b["task"]==fresh else expected
                    return {"text":wire({"answer":str(answer),"explanation":"Synthetic fixture, not a model outcome."}),"usage":{},"metadata":{}}
            with redirect_stdout(StringIO()):
                result=continuation.run(folder,Fake())
            checked=continuation.verify(folder)
            self.assertTrue(checked["passed"])
            self.assertEqual(checked["duplicate_identities"],0)
            self.assertEqual(result["unknown_calls"],7)
            self.assertEqual(result["phases"]["discovery"]["planned"],60)
            self.assertEqual(result["phases"]["confirmation"]["initial_known"],178)
            self.assertEqual(digest((parent/"events.jsonl").read_bytes()),parent_hash)
            self.assertFalse((folder/"progress.json").exists())
            with self.assertRaises(ValueError):
                continuation.run(folder,Fake())
            bad=dict(m,parent_bindings={**m["parent_bindings"],next(iter(m["parent_bindings"])):"0"*64})
            with self.assertRaises(ValueError):
                continuation.parent_calls(bad)


if __name__=="__main__":
    unittest.main()

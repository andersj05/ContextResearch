import contextlib
import copy
import io
from pathlib import Path
import shutil
import tempfile
import threading
import unittest

from . import repeat
from ..inspectable_repair import runner, math_tasks, client
from ..rollback_pilot.records import wire, strict_loads


class Synthetic:
    def __init__(self, manifest):
        self.tasks={b["task"]["prompt"]:b["task"] for b in manifest["baselines"].values()}
        self.counts={}
        self.lock=threading.Lock()

    def generate(self,text):
        payload=strict_loads(text)
        task=self.tasks[payload["task"]]
        with self.lock:
            n=self.counts.get(text,0)+1
            self.counts[text]=n
        keep=payload["failed_attempt"] is not None
        correct=n<=4 if keep else n>4
        answer=math_tasks.oracle(task)[0]
        return {"text":wire({"answer":answer if correct else str(int(answer)+1),
                    "explanation":"Synthetic fixture, not a model response."}),
                "usage":{"input_tokens":10,"cached_input":2,"output":5,"reasoning":3},
                "metadata":{"synthetic":True}}


class RepeatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.prepared=Path(cls.temp.name)/"prepared"
        cls.manifest=repeat.prepare(cls.prepared,
            runner.ROOT/"experiments/dependency_memory/results"/repeat.PARENT,fixture=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def folder(self,name):
        path=Path(self.temp.name)/name
        shutil.copytree(self.prepared,path)
        return path

    def test_all_original_failures_and_balanced_repeats(self):
        m=self.manifest
        self.assertEqual((m["unique_tasks"],m["task_count"],m["max_calls"]),(17,102,204))
        self.assertEqual(len({t["id"] for t in m["tasks"]}),102)
        for identity,b in m["baselines"].items():
            ts=[t for t in m["tasks"] if t["original_task_id"]==identity]
            self.assertEqual([t["repetition"] for t in ts],list(range(1,7)))
            self.assertEqual(sum(t["first_arm"]=="keep" for t in ts),3)
            self.assertTrue(all(t["prompt"]==b["task"]["prompt"] for t in ts))
        self.assertEqual(runner.read(self.prepared/"pre_live_audit.json")["tasks_checked"],17)

    def test_actor_sees_only_the_original_failed_attempt(self):
        m=self.manifest
        for t in m["tasks"]:
            failed=m["baselines"][t["original_task_id"]]["initial"]["text"]
            keep=strict_loads(math_tasks.render(t,"keep",failed))
            remove=strict_loads(math_tasks.render(t,"remove",failed))
            self.assertEqual(keep.pop("failed_attempt"),failed)
            self.assertIsNone(remove.pop("failed_attempt"))
            self.assertEqual(keep,remove)
            self.assertNotIn("repetition",keep)

    def test_historical_context_is_not_a_new_admission_or_charge(self):
        view=runner.view(self.prepared)
        self.assertEqual(view["analysis"]["known_calls"],0)
        self.assertEqual(view["analysis"]["initial_known"],0)
        self.assertEqual(view["analysis"]["usage"]["input_tokens"],0)
        self.assertEqual(view["analysis"]["comparison"]["eligible"],102)
        self.assertIsNone(view["analysis"]["comparison"]["exact_discordance_p"])
        self.assertTrue(all(t["steps"]["initial"]["historical"] for t in view["tasks"]))
        self.assertEqual(runner.receipts(self.prepared),{})

    def test_complete_collection_accounting_independent_grades_and_no_restart(self):
        folder=self.folder("complete")
        with contextlib.redirect_stdout(io.StringIO()):
            result=repeat.run(folder,Synthetic(self.manifest))
        self.assertEqual((result["admitted_calls"],result["known_calls"]),(204,204))
        self.assertEqual(result["usage"],dict(input_tokens=2040,cached_input=408,output=1020,reasoning=612))
        self.assertEqual(result["arms"]["keep"]["correct"],68)
        self.assertEqual(result["arms"]["remove"]["correct"],34)
        self.assertEqual(result["by_family"]["necklaces"]["unique_tasks"],3)
        self.assertEqual(result["by_family"]["subsets"]["eligible"],84)
        self.assertEqual(repeat.verify(folder)["admissions_reconciled"],204)
        self.assertEqual(repeat.audit(folder)["received_grades_checked"],204)
        self.assertFalse(any(c["stage"]=="initial" for c in runner.receipts(folder).values()))
        with self.assertRaisesRegex(ValueError,"already started"):
            repeat.run(folder,Synthetic(self.manifest))

    def test_recoverable_unknown_continues_without_retry(self):
        folder=self.folder("gaps")
        class Missing(Synthetic):
            missing=False
            def generate(self,text):
                with self.lock:
                    first=not self.missing
                    self.missing=True
                if first:
                    raise client.ProtocolError(wire(dict(reason_code="rpc_error",rpc_method="account/read",rpc_numeric_code=-32603,observation={})))
                return super().generate(text)
        with contextlib.redirect_stdout(io.StringIO()):
            result=repeat.run(folder,Missing(self.manifest))
        self.assertEqual(result["known_calls"],203)
        self.assertEqual(result["paired"]["incomplete"],1)
        self.assertEqual(repeat.verify(folder)["admissions_reconciled"],204)
        self.assertEqual(runner.view(folder)["status"],"completed_with_gaps")

    def test_fatal_unknown_stops_and_preserves_unsent_work(self):
        folder=self.folder("stopped")
        class Fatal:
            def generate(self,text):
                raise ValueError("Private error text")
        with contextlib.redirect_stdout(io.StringIO()):
            result=repeat.run(folder,Fatal())
        self.assertEqual(result["admitted_calls"],4)
        self.assertEqual(result["unknown_calls"],4)
        self.assertEqual(result["comparison"]["complete_pairs"],0)
        self.assertEqual(result["remove_minus_keep_bounds"],[-1,1])
        self.assertEqual(repeat.verify(folder)["admissions_reconciled"],4)
        self.assertNotIn("Private error",wire(runner.receipts(folder)))

    def test_historical_receipt_tampering_is_rejected(self):
        m=copy.deepcopy(self.manifest)
        next(iter(m["baselines"].values()))["initial"]["text"]="modified"
        with self.assertRaisesRegex(ValueError,"Historical initial changed"):
            repeat.verify_baselines(m)


if __name__=="__main__":
    unittest.main()

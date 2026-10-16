import contextlib
import io
import shutil
import tempfile
import threading
import time
from pathlib import Path
import unittest

from . import tasks, batch, analysis
from ..inspectable_repair import runner, math_tasks, math_audit, client
from ..rollback_pilot.records import wire


class BatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.prepared = Path(cls.temp.name)/"prepared"
        cls.manifest = batch.prepare(cls.prepared,fixture=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def copy(self,name):
        path = Path(self.temp.name)/name
        shutil.copytree(self.prepared,path)
        return path

    def test_unique_balanced_unseen_prompts_and_independent_answers(self):
        cohort = self.manifest["tasks"]
        self.assertEqual(cohort,tasks.generate())
        self.assertEqual(len({t["prompt"] for t in cohort}),120)
        self.assertFalse({t["prompt"] for t in cohort} & {t["prompt"] for t in math_tasks.generate()})
        for family in tasks.FAMILIES:
            for level in tasks.LEVELS:
                cell = [t for t in cohort if t["family"] == family and t["level"] == level]
                self.assertEqual(len(cell),10)
                self.assertEqual(sum(t["first_arm"] == "keep" for t in cell),5)
        audited = runner.read(self.prepared/"pre_live_audit.json")
        self.assertEqual(audited["tasks_checked"],120)
        for task,row in zip(cohort,audited["tasks"]):
            self.assertEqual(task["id"],row["task_id"])
            self.assertEqual(tasks.oracle(task)[0],row["expected"])

    def test_all_360_fixture_receipts_and_concurrency(self):
        folder = self.copy("complete")
        class Observed(runner.FixtureTransport):
            lock = threading.Lock()
            active = maximum = 0
            def generate(self,text):
                with self.lock:
                    self.active += 1
                    self.maximum = max(self.maximum,self.active)
                time.sleep(.005)
                try:
                    return super().generate(text)
                finally:
                    with self.lock:
                        self.active -= 1
        transport = Observed(self.manifest["tasks"])
        with contextlib.redirect_stdout(io.StringIO()):
            result = batch.run(folder,transport)
        self.assertEqual(result["admitted_calls"],360)
        self.assertEqual(result["paired"],dict(keep_wins=30,remove_wins=30,both_correct=60,both_wrong=0,incomplete=0))
        self.assertLessEqual(transport.maximum,4)
        self.assertGreater(transport.maximum,1)
        self.assertEqual(batch.verify(folder)["received_regraded"],360)
        self.assertEqual(math_audit.audit(folder)["received_grades_checked"],360)
        self.assertEqual(result["comparison"]["remove_minus_keep"],0)
        with self.assertRaisesRegex(ValueError,"already started"):
            batch.run(folder,transport)

    def test_recoverable_unknown_never_retried_and_other_arm_continues(self):
        folder = self.copy("gaps")
        target = self.manifest["tasks"][0]
        class Missing(runner.FixtureTransport):
            count = 0
            def generate(self,text):
                if text == tasks.render(target,target["first_arm"],wire({"answer":tasks.fixture_answer(target,False,False),"explanation":"Scripted math software fixture; not a model response."})):
                    self.count += 1
                    raise client.ProtocolError(wire(dict(reason_code="rpc_error",rpc_method="account/read",rpc_numeric_code=-32603,observation={})))
                return super().generate(text)
        transport = Missing(self.manifest["tasks"])
        with contextlib.redirect_stdout(io.StringIO()):
            result = batch.run(folder,transport)
        self.assertEqual(transport.count,1)
        self.assertEqual(result["known_calls"],359)
        self.assertEqual(result["paired"]["incomplete"],1)
        self.assertEqual(runner.view(folder)["status"],"completed_with_gaps")
        self.assertEqual(batch.verify(folder)["admissions_reconciled"],360)

    def test_fatal_unknown_stops_new_admissions_and_drains(self):
        folder = self.copy("fatal")
        class Fatal:
            def generate(self,text):
                raise ValueError("Do not disclose private error text")
        with contextlib.redirect_stdout(io.StringIO()):
            result = batch.run(folder,Fatal())
        self.assertEqual(result["admitted_calls"],4)
        self.assertEqual(result["unknown_calls"],4)
        self.assertEqual(runner.view(folder)["status"],"stopped")
        self.assertNotIn("private error",wire(runner.receipts(folder)))
        self.assertEqual(batch.verify(folder)["admissions_reconciled"],4)

    def test_unknown_threshold_is_bounded(self):
        folder = self.copy("threshold")
        class Missing:
            def generate(self,text):
                raise client.ProtocolError(wire(dict(reason_code="rpc_error",rpc_method="account/read",rpc_numeric_code=-32603,observation={})))
        with contextlib.redirect_stdout(io.StringIO()):
            result = batch.run(folder,Missing())
        self.assertTrue(10 <= result["unknown_calls"] <= 13)
        self.assertEqual(runner.view(folder)["status"],"stopped")
        self.assertEqual(result["eligible"],0)

    def test_exact_paired_statistics_and_missing_bounds(self):
        manifest = {"tasks":[{"id":str(i)} for i in range(8)],"task_count":8}
        calls = {}
        for i in range(8):
            calls[f"{i}--initial"] = {"status":"received","grade":{"status":"incorrect","answer":"0","correct":False}}
            for arm in ("keep","remove"):
                calls[f"{i}--{arm}"] = {"status":"received","grade":{"correct":arm == "remove","answer":"1"}}
        result = analysis.comparison(manifest,calls)
        self.assertEqual(result["remove_minus_keep"],1)
        self.assertEqual(result["exact_discordance_p"],1/128)
        del calls["0--remove"]
        self.assertEqual(analysis.comparison(manifest,calls)["complete_pairs"],7)
        self.assertEqual(runner.analyze(manifest,calls,[])["remove_minus_keep_bounds"],[7/8,1])
        self.assertIsNone(analysis.comparison({"tasks":[]},{})["exact_discordance_p"])

    def test_keep_and_remove_only_differ_in_failed_attempt(self):
        for task in self.manifest["tasks"]:
            from ..rollback_pilot.records import strict_loads
            keep = strict_loads(tasks.render(task,"keep","FAILED"))
            remove = strict_loads(tasks.render(task,"remove","FAILED"))
            self.assertEqual(keep.pop("failed_attempt"),"FAILED")
            self.assertIsNone(remove.pop("failed_attempt"))
            self.assertEqual(keep,remove)


if __name__ == "__main__":
    unittest.main()

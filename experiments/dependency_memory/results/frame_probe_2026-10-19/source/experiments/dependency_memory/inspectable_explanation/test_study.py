"""Independent counting, information-boundary and accounting invariants."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, product
from math import comb
from pathlib import Path
import tempfile
import unittest

from . import tasks, analysis, study
from ..inspectable_repair import runner, client
from ..rollback_pilot.records import wire, strict_loads


class DesignTests(unittest.TestCase):
    def test_compressed_coordinates_against_direct_original_subsets(self):
        for n,k,m in ((10,4,5),(12,4,7),(15,5,9),(20,6,11)):
            expected=Counter(sum(s)%m for s in combinations(range(1,n+1),k) if all(b-a>1 for a,b in zip(s,s[1:])))
            for residue in range(m):
                prompt=f"How many {k}-element subsets S of {{1,2,...,{n}}}? The sum is congruent to {residue} modulo {m}."
                answer,cert=tasks.independent(prompt)
                self.assertEqual(answer,str(expected[residue]))
                self.assertEqual(cert["total"],comb(n-k+1,k))

    def test_allocation_unique_stratified_and_balanced(self):
        cohort=tasks.generate()
        self.assertEqual(len(cohort),240)
        self.assertEqual(len({t["prompt"] for t in cohort}),240)
        self.assertEqual(Counter(t["phase"] for t in cohort),{"discovery":60,"confirmation":180})
        for phase,n in (("discovery",20),("confirmation",60)):
            for level in (1,2,3):
                cell=[t for t in cohort if (t["phase"],t["level"])==(phase,level)]
                self.assertEqual(len(cell),n)
                for position in range(4):
                    self.assertEqual(Counter(t["arm_order"][position] for t in cell),{arm:n//4 for arm in tasks.ARMS})
        excluded={t["prompt"] for t in cohort[:7]}
        self.assertFalse(excluded & {t["prompt"] for t in tasks.generate(excluded)})

    def test_only_two_visible_fields_change_and_no_evaluator_enters(self):
        task=tasks.generate()[0]
        failed=wire({"answer":"987654321","explanation":"A deliberately wrong derivation, including 987654321."})
        bodies={arm:strict_loads(tasks.render(task,arm,failed)) for arm in tasks.ARMS}
        for arm,body in bodies.items():
            self.assertEqual(set(body),{"instruction","task","feedback","failed_attempt"})
            partial=body.pop("failed_attempt")
            self.assertEqual(partial["answer"],"987654321" if arm in ("keep","answer_only") else None)
            self.assertEqual(partial["explanation"],strict_loads(failed)["explanation"] if arm in ("keep","explanation_only") else None)
        self.assertTrue(all(body==bodies["keep"] for body in bodies.values()))

    def test_exact_test_matches_coin_string_enumeration(self):
        for d in range(9):
            for wins in range(d+1):
                threshold=min(wins,d-wins)
                tail=sum(sum(bits)<=threshold for bits in product((0,1),repeat=d))
                self.assertEqual(analysis.exact(wins,d-wins),min(1.,2*tail/2**d))
        self.assertEqual(analysis.holm([.01,.04,.03,.2]),[.04,.09,.09,.2])

    def test_missing_completion_p_is_maximum_over_all_assignments(self):
        cohort=[{"id":str(i)} for i in range(4)]
        calls={}
        fixed=[(1,0),(1,None),(None,0),(None,None)]
        for t,(x,y) in zip(cohort,fixed):
            for arm,value in (("a",x),("b",y)):
                if value is not None:
                    calls[t["id"]+"--"+arm]={"status":"received","grade":{"correct":bool(value)}}
        actual=analysis.contrast(cohort,calls,"a","b")
        ps=[]
        effects=[]
        for replacement in product((0,1),repeat=4):
            it=iter(replacement)
            pairs=[(next(it) if x is None else x,next(it) if y is None else y) for x,y in fixed]
            a=sum(x==1 and y==0 for x,y in pairs)
            b=sum(x==0 and y==1 for x,y in pairs)
            ps.append(analysis.exact(a,b))
            effects.append(sum(x-y for x,y in pairs)/4)
        self.assertEqual(actual["conservative_p"],max(ps))
        self.assertEqual(actual["completion_bounds"],[min(effects),max(effects)])


class CollectionTests(unittest.TestCase):
    def test_durable_four_arm_collection_unknown_and_no_restart(self):
        with tempfile.TemporaryDirectory(dir=runner.ROOT/"tmp") as temp:
            folder=Path(temp)/"fixture"
            manifest=study.prepare(folder,fixture=True)
            task_by_prompt={t["prompt"]:t for t in manifest["tasks"]}
            unknown_prompt=manifest["tasks"][0]["prompt"]
            class Fake:
                def generate(self,text):
                    body=strict_loads(text)
                    if body["task"]==unknown_prompt and "feedback" not in body:
                        raise client.ProtocolError(wire({"reason_code":"rpc_error","rpc_method":"account/read","rpc_numeric_code":-32603,"observation":{}}))
                    expected=int(tasks.oracle(task_by_prompt[body["task"]])[0])
                    answer=expected+1 if "feedback" not in body else expected
                    return {"text":wire({"answer":str(answer),"explanation":"Synthetic fixture."}),"usage":{},"metadata":{}}
            with redirect_stdout(StringIO()):
                result=study.run(folder,Fake())
            self.assertEqual(result["admissions"],1196)
            self.assertEqual(result["known_calls"],1195)
            self.assertEqual(result["unknown_calls"],1)
            checked=study.verify(folder)
            self.assertTrue(checked["passed"])
            self.assertLessEqual(checked["peak_in_flight"],8)
            with self.assertRaises(ValueError):
                study.run(folder,Fake())
            receipt=next((folder/"calls").glob("*.json"))
            receipt.write_text(receipt.read_text(encoding="utf-8")+" ",encoding="utf-8")
            with self.assertRaises(ValueError):
                study.verify(folder)


if __name__=="__main__":
    unittest.main()

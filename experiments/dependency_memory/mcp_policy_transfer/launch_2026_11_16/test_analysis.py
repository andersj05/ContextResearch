import copy
import json
from pathlib import Path
import unittest
from .analysis import analyze


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.schedule = json.loads((Path(__file__).parent.parent/'design_2026-11-16/SCHEDULE.json').read_text())['identities']
        self.records = [dict(identity=s['identity'], grade_known=True, usage_known=True,
            source_access_ok=True, journal_ok=True, replay_ok=True, passed=True,
            tokens=1000, elapsed_ms=1000, support_selected=s['arm']=='bundle') for s in self.schedule]

    def result(self): return analyze(self.schedule, self.records)

    def quality_fixture(self, same_repo=False):
        tasks = ['markdown-1678', 'markdown-1677' if same_repo else 'humanize-465']
        for s, r in zip(self.schedule, self.records):
            if s['task'] in tasks and s['repeat']==1 and s['arm'] in ('native','reader'):
                r['passed'] = False

    def test_tie_is_not_success(self): self.assertFalse(self.result()['joint_primary_gate'])
    def test_quality_across_repositories(self):
        self.quality_fixture(); self.assertTrue(self.result()['continue_selector_replication'])
    def test_one_repository_is_insufficient(self):
        self.quality_fixture(True); self.assertFalse(self.result()['joint_primary_gate'])
    def test_exact_efficiency_boundary(self):
        for s,r in zip(self.schedule,self.records):
            if s['arm']=='bundle': r['tokens']=850; r['elapsed_ms']=1100
        self.assertTrue(self.result()['joint_primary_gate'])
        next(r for s,r in zip(self.schedule,self.records) if s['arm']=='bundle')['tokens']+=1
        self.assertFalse(self.result()['joint_primary_gate'])
    def test_quality_time_boundary(self):
        self.quality_fixture()
        for s,r in zip(self.schedule,self.records):
            if s['arm']=='bundle': r['tokens']=1100; r['elapsed_ms']=1100
        self.assertTrue(self.result()['joint_primary_gate'])
        next(r for s,r in zip(self.schedule,self.records) if s['arm']=='bundle')['elapsed_ms']+=1
        self.assertFalse(self.result()['joint_primary_gate'])
    def test_missing_usage_cannot_pass(self):
        self.quality_fixture(); self.records[0]['usage_known']=False; self.records[0]['tokens']=None
        self.assertIsNone(self.result()['joint_primary_gate'])
    def test_unadmitted_is_unknown(self):
        self.records.pop(); result=self.result(); self.assertFalse(result['assessable'])
        self.assertEqual(sum(a['unknown_grades'] for a in result['arms'].values()),1)
    def test_no_journal_blocks_gate(self):
        self.quality_fixture(); self.records[0]['journal_ok']=False
        self.assertIsNone(self.result()['joint_primary_gate'])
    def test_duplicate_rejected(self):
        self.records.append(self.records[0])
        with self.assertRaises(ValueError): self.result()
    def test_no_selector_attribution(self):
        self.quality_fixture()
        for r in self.records: r['support_selected']=False
        self.assertTrue(self.result()['joint_primary_gate']); self.assertFalse(self.result()['continue_selector_replication'])
    def test_cost_contrast_cannot_rescue(self):
        for s,r in zip(self.schedule,self.records):
            if s['arm']=='cost': r['tokens']=3000
        self.assertTrue(self.result()['comparisons']['bundle_vs_cost']['efficiency'])
        self.assertFalse(self.result()['joint_primary_gate'])
    def test_reversal_disqualifies_quality(self):
        self.quality_fixture()
        for s,r in zip(self.schedule,self.records):
            if s['task']=='boltons-475' and s['arm']=='bundle': r['passed']=False
            if s['task']=='cachetools-441' and s['arm'] in ('native','reader'): r['passed']=False
        self.assertFalse(self.result()['joint_primary_gate'])
    def test_mixed_routes_do_not_pass(self):
        self.quality_fixture()
        for s,r in zip(self.schedule,self.records):
            if s['arm']=='native': r['passed']=True; r['tokens']=2000
        result=self.result()
        self.assertTrue(result['comparisons']['bundle_vs_native']['efficiency'])
        self.assertTrue(result['comparisons']['bundle_vs_reader']['quality'])
        self.assertFalse(result['joint_primary_gate'])


if __name__ == '__main__': unittest.main()

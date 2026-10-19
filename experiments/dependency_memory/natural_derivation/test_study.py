from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations,combinations_with_replacement
from pathlib import Path
import re
import tempfile
import unittest

from . import tasks,screen,study
from ..inspectable_repair import runner,client
from ..rollback_pilot.records import wire,strict_loads


class ScreenTests(unittest.TestCase):
    def setUp(self):self.task={'data':{'n':11,'k':4,'modulus':6,'residue':4}}

    def test_saved_natural_multiset_error_gets_only_local_nonnumeric_edit(self):
        p=runner.ROOT/'experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/calls/subsets-L1-01--initial.json'
        original=strict_loads(runner.read(p)['text'])['explanation']
        decision=screen.inspect(self.task,original)
        self.assertTrue(decision['eligible'])
        self.assertEqual(decision['edited'],original.replace('multisets','subsets').replace('multiset','subset'))
        self.assertEqual(re.findall(r'\d+',original),re.findall(r'\d+',decision['edited']))
        self.assertTrue(decision['changed_spans'])

    def test_negation_and_legitimate_two_step_transforms_are_not_forced_into_targets(self):
        for text in ('Let y_i=x_i-2(i-1). Count multisets.',
                     'Let y_i=x_i-(i-1)*2. Count multisets.',
                     'Let y_i=x_i-(i-1) mod 6. Count multisets.',
                     'Let y_i=x_i-(i-1). These are strictly increasing, not multisets.',
                     'A dynamic program tracks whether the previous value was chosen.',
                     'Counting multisets gives 57.'):
            self.assertFalse(screen.inspect(self.task,text)['eligible'],text)

    def test_explicit_formula_and_chain_repaired_without_changing_source_order(self):
        text='Write x_1 < x_2 < x_3 < x_4, set y_i=x_i-(i-1). Then y_1 <= y_2 <= y_3 <= y_4 are weakly increasing multisets in 1..8; their count is 57.'
        d=screen.inspect(self.task,text)
        self.assertTrue(d['eligible'])
        self.assertIn('x_1 < x_2 < x_3 < x_4',d['edited'])
        self.assertIn('y_1 < y_2 < y_3 < y_4',d['edited'])
        self.assertIn('strictly increasing subsets',d['edited'])
        self.assertEqual(re.findall(r'\d+',text),re.findall(r'\d+',d['edited']))

    def test_local_certificate_against_original_coordinate_constraints(self):
        n,k=9,3
        strict={tuple(y+i for i,y in enumerate(s)) for s in combinations(range(1,n-k+2),k)}
        original={s for s in combinations(range(1,n+1),k) if all(b-a>1 for a,b in zip(s,s[1:]))}
        weak={tuple(y+i for i,y in enumerate(s)) for s in combinations_with_replacement(range(1,n-k+2),k)}
        self.assertEqual(strict,original)
        self.assertTrue(strict<weak)
        self.assertTrue(any(any(b-a==1 for a,b in zip(s,s[1:])) for s in weak-original))


class DesignTests(unittest.TestCase):
    def test_fresh_cohort_and_balanced_preassigned_orders(self):
        c=tasks.generate(set())
        self.assertEqual(len(c),768);self.assertEqual(len({t['prompt'] for t in c}),768)
        self.assertEqual(Counter(t['level'] for t in c),{1:256,2:256,3:256})
        for level in (1,2,3):
            for pos in range(4):self.assertEqual(Counter(t['arm_order'][pos] for t in c if t['level']==level),{a:64 for a in tasks.ARMS})
        excluded={t['prompt'] for t in c[:40]}
        self.assertFalse(excluded&{t['prompt'] for t in tasks.generate(excluded)})

    def test_actual_wrong_answer_and_all_other_facts_are_held_fixed(self):
        t=tasks.generate(set())[0]
        explanation='Set y_i=x_i-(i-1). Count weakly increasing multisets.'
        initial={'text':wire({'answer':'987654321','explanation':explanation})}
        decision=screen.inspect(t,explanation)
        keep,fixed=[strict_loads(tasks.render(t,a,initial,decision)) for a in ('keep','frame_fixed')]
        k=keep.pop('failed_attempt');f=fixed.pop('failed_attempt')
        self.assertEqual(keep,fixed);self.assertEqual(k['answer'],f['answer'])
        self.assertEqual(k['explanation'],explanation);self.assertEqual(f['explanation'],decision['edited'])
        self.assertEqual(set(keep),{'instruction','task','feedback'})
        self.assertNotIn('failed_attempt',strict_loads(tasks.render(t,'initial')))


class CollectionTests(unittest.TestCase):
    def test_two_frozen_phases_no_initial_retry_and_all_mistakes_retained(self):
        with tempfile.TemporaryDirectory(dir=runner.ROOT/'tmp') as temp:
            base=Path(temp);initials=base/'initials';repairs=base/'repairs'
            m=study.prepare_initials(initials,fixture=True)
            target=m['tasks'][0];missing=m['tasks'][1]
            lookup={t['prompt']:t for t in m['tasks']}
            class FakeInitial:
                def generate(self,text):
                    b=strict_loads(text);t=lookup[b['task']]
                    assert 'failed_attempt' not in b and 'feedback' not in b
                    if t['id']==missing['id']:
                        raise client.ProtocolError(wire({'reason_code':'rpc_error','rpc_method':'account/read','rpc_numeric_code':-32603,'observation':{}}))
                    expected=tasks.oracle(t)[0]
                    if t['id']==target['id']:
                        return {'text':wire({'answer':str(int(expected)+1),'explanation':'Set y_i=x_i-(i-1). Count weakly increasing multisets.'}),'metadata':{},'usage':{}}
                    return {'text':wire({'answer':expected,'explanation':'Synthetic fixture.'}),'metadata':{},'usage':{}}
            with redirect_stdout(StringIO()):first=study.run(initials,FakeInitial())
            self.assertEqual(first['admissions'],768);self.assertEqual(first['unknown_calls'],1)
            self.assertEqual(first['natural_failures'],1)
            child=study.prepare_repairs(repairs,initials,fixture=True)
            self.assertEqual(child['max_calls'],4);self.assertEqual(list(child['decisions']),[target['id']])
            class FakeRepair:
                def generate(self,text):
                    b=strict_loads(text);t=lookup[b['task']]
                    assert t['id']==target['id']
                    return {'text':wire({'answer':tasks.oracle(t)[0],'explanation':'Synthetic correction.'}),'metadata':{},'usage':{}}
            with redirect_stdout(StringIO()):second=study.run(repairs,FakeRepair())
            self.assertEqual(second['admissions'],4);self.assertEqual(second['targeted_errors'],1)
            self.assertFalse(second['primary']['replication_candidate'])
            self.assertEqual(second['primary']['interpretation'],'insufficient_certified_pairs')
            self.assertTrue(study.verify(repairs)['passed'])
            self.assertEqual(runner.receipts(initials)[missing['id']+'--initial']['status'],'unknown')
            self.assertFalse(set(runner.receipts(initials))&set(runner.receipts(repairs)))
            self.assertFalse((repairs/'progress.json').exists())
            with self.assertRaises(ValueError):study.run(initials,FakeInitial())
            with self.assertRaises(ValueError):study.run(repairs,FakeRepair())


if __name__=='__main__':unittest.main()

import ast
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import threading
import unittest

from . import selector,tasks,analysis,study
from .runtime import batches,ContextRuntime
from ..rollback_patch_v9.runtime import MAX_SUITE_INPUT_BYTES
from ..inspectable_repair import runner,client
from ..rollback_pilot.records import digest,wire


def reference_patch(t):
    tree=ast.parse(t['reference_source'])
    code='\n\n'.join(ast.get_source_segment(t['reference_source'],n) for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in t['editable_names'])
    return wire({'answer':code,'explanation':'Synthetic source-assembly fixture, not a model observation.'})


class SelectionTests(unittest.TestCase):
    def test_transitive_cycles_literals_imports_and_original_order(self):
        source='import math\nC=3\ndef root(x):\n    return helper(x)+C\ndef unrelated(x):\n    return x*99\ndef helper(x):\n    return root(x-1) if x else math.floor(0)\n'
        saved=selector.index(source);out=selector.select(saved,source,['root'])
        self.assertEqual(out['selected_names'],['helper','root'])
        self.assertNotIn('def unrelated',out['text']);self.assertIn('import math',out['text']);self.assertIn('C=3',out['text'])
        self.assertLess(out['text'].index('def root'),out['text'].index('def helper'))
        self.assertNotIn(source,json.dumps(saved))

    def test_revision_and_dynamic_uncertainty_return_full_current_source(self):
        source='def root(x):\n    return globals()[x](1)\ndef hidden(x):\n    return x+1\n'
        saved=selector.index(source)
        self.assertEqual(selector.select(saved,source,['root'])['text'],source)
        self.assertEqual(selector.select(saved,source,['root'])['fallback_reason'],'dynamic_lookup')
        current=source+'\ndef later(x):\n    return 77\n'
        self.assertEqual(selector.select(saved,current,['hidden'])['text'],current)
        self.assertEqual(selector.select(saved,current,['hidden'])['fallback_reason'],'source_revision_changed')

    def test_unsupported_initialization_and_missing_root_are_not_silently_trimmed(self):
        for source in ('X=configure()\ndef root():\n    return X\n','from mystery import *\ndef root():\n    return hidden.x\n','@register\ndef root():\n    return 1\n'):
            out=selector.select(selector.index(source),source,['root']);self.assertEqual(out['text'],source);self.assertTrue(out['fallback_reason'])
        source='def good():\n    return 1\n'
        self.assertEqual(selector.select(selector.index(source),source,['absent'])['text'],source)

    def test_imports_initialization_and_their_local_dependencies_are_preserved(self):
        source='from . import helpers\ndef setup():\n    return helpers.settings()\nSTATE=setup()\ndef root(x):\n    return x+STATE\ndef unused(x):\n    return x*9\n'
        out=selector.select(selector.index(source),source,['root'])
        self.assertIsNone(out['fallback_reason']);self.assertIn('from . import helpers',out['text'])
        self.assertIn('def setup',out['text']);self.assertIn('STATE=setup()',out['text'])
        self.assertNotIn('def unused',out['text'])


class DesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.cohort=tasks.generate('calibration')

    def test_actual_inputs_differ_only_in_source_and_exclude_evaluator_secrets(self):
        for t in self.cohort:
            f,s=[json.loads(tasks.render(t,a)) for a in tasks.ARMS]
            f.pop('rules.py');s.pop('rules.py');self.assertEqual(f,s)
            self.assertLessEqual(len(tasks.render(t,'full').encode()),32768)
            clone={**t,'reference_source':'SECRET_REF','tests':[{'expected':'SECRET_TEST'}]}
            self.assertNotIn('SECRET_',tasks.render(clone,'slice'))

    def test_fallback_cases_and_named_targets_use_the_same_target_independent_index(self):
        self.assertEqual(len(self.cohort),16)
        self.assertEqual(sum(t['dynamic'] for t in self.cohort),4)
        for t in self.cohort:
            self.assertEqual(bool(t['selection']['fallback_reason']),t['dynamic'])
            before=json.dumps(t['index'],sort_keys=True)
            for root in ('feature_01','feature_06'):selector.select(t['index'],t['source'],[root])
            self.assertEqual(before,json.dumps(t['index'],sort_keys=True))
            if t['dynamic']:self.assertEqual(t['selection']['text'],t['source'])

    def test_patch_reconstruction_is_reference_equivalent_without_touching_other_features(self):
        for t in self.cohort:
            result=tasks.candidate(t,reference_patch(t))
            source=next(f['text'] for f in result['files'] if f['path']=='rules.py')
            self.assertEqual(ast.dump(ast.parse(source),include_attributes=False),ast.dump(ast.parse(t['reference_source']),include_attributes=False))
            original={n.name:ast.get_source_segment(t['source'],n) for n in ast.parse(t['source']).body if isinstance(n,ast.FunctionDef)}
            modified={n.name:ast.get_source_segment(source,n) for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
            self.assertTrue(all(original[k]==modified[k] for k in original if k not in t['editable_names']))

    def test_patch_parser_rejects_unrelated_definitions_imports_args_and_duplicate_names(self):
        t=self.cohort[0];name=t['editable_names'][0]
        for text in ('import os\n', 'def unrelated():\n    return 1\n',f'def {name}(x):\n    return x\n',f'def {name}():\n    return 1\ndef {name}():\n    return 2\n'):
            with self.assertRaises((ValueError,SyntaxError)):tasks.candidate(t,wire({'answer':text,'explanation':'fixture'}))

    def test_fixture_scheduler_keeps_unknowns_and_never_resends_started_phase(self):
        cohort=self.cohort[:2]
        with tempfile.TemporaryDirectory(dir=runner.ROOT/'tmp') as temporary:
            folder=Path(temporary);m={'evidence_kind':'fixture','model':client.MODEL,'effort':client.EFFORT,
                'tasks':cohort,'tasks_sha256':digest(wire(cohort)),'source_bindings':{},'preflight':{}}
            runner.write_new(folder/'manifest.json',m)
            runner.write_new(folder/'manifest.sha256.json',{'sha256':digest((folder/'manifest.json').read_bytes())})
            runner.write_new(folder/'pre_live_validation.json',{'passed':True,'new_model_calls':0})
            lookup={tasks.render(t,a):t for t in cohort for a in tasks.ARMS};seen=[];lock=threading.Lock()
            class Fake:
                def generate(self,text):
                    with lock:seen.append(text);first=len(seen)==1
                    if first:raise client.ProtocolError(wire({'reason_code':'rpc_error','rpc_method':'account/read','rpc_numeric_code':-32603,'observation':{}}))
                    return {'text':reference_patch(lookup[text]),'metadata':{},'usage':{'input_tokens':10,'cached_input':2,'output':8,'reasoning':7}}
            class Runtime:
                def audit(self):return {'fixture':True}
                def check(self,*a,**kw):return {'score':1,'disposition':'correct'}
            with redirect_stdout(StringIO()):out=study.run(folder,'calibration',Fake(),Runtime())
            self.assertEqual(out['admissions'],4);self.assertEqual(out['received'],3);self.assertEqual(out['unknown'],1)
            self.assertEqual(out['complete_metered_pairs'],1);self.assertFalse(out['gate_passed'])
            self.assertTrue(study.verify(folder,'calibration')['passed'])
            with self.assertRaises(ValueError):study.run(folder,'calibration',Fake(),Runtime())
            with self.assertRaises((ValueError,FileNotFoundError)):study.run(folder,'confirmation',Fake(),Runtime())


class AnalysisTests(unittest.TestCase):
    def test_harm_bound_matches_zero_event_closed_form_and_increases_with_failures(self):
        self.assertAlmostEqual(analysis.harm_upper(0,128),1-.05**(1/128),places=13)
        self.assertLess(analysis.harm_upper(2,128),.05)
        self.assertGreater(analysis.harm_upper(3,128),.05)
        self.assertEqual(analysis.harm_upper(128,128),1.)

    def test_missing_score_and_unmetered_request_cannot_pass_utility_gate(self):
        cohort=[{'id':'t'}];calls={'t--full':{'status':'received','grade':{'score':1,'disposition':'correct'},'usage':dict(input_tokens=10,cached_input=0,output=10,reasoning=0)},'t--slice':{'status':'unknown'}}
        out=analysis.summarize(cohort,calls,'confirmation')
        self.assertFalse(out['gate_passed']);self.assertEqual(out['score_completion_bounds'],[-1.,0.])
        self.assertIsNone(out['aggregate_total_token_ratio']);self.assertEqual(out['complete_metered_pairs'],0)

    def test_discarding_cheap_cached_tokens_cannot_by_itself_pass_confirmation(self):
        cohort=[{'id':str(i)} for i in range(128)];calls={}
        for t in cohort:
            for a,input_tokens,cached in (('full',100,99),('slice',50,0)):
                calls[t['id']+'--'+a]={'status':'received','grade':{'score':1,'disposition':'correct'},
                    'usage':dict(input_tokens=input_tokens,cached_input=cached,output=100,reasoning=90)}
        out=analysis.summarize(cohort,calls,'confirmation')
        self.assertEqual(out['aggregate_total_token_ratio'],.75)
        self.assertGreater(out['aggregate_uncached_input_plus_output_ratio'],1.)
        self.assertFalse(out['gate_passed'])


class BatchTests(unittest.TestCase):
    def test_oversized_suite_keeps_order_and_every_check_with_bounded_inputs(self):
        tests=[{'id':str(i),'input':{'text':'x'*50000},'expected':i} for i in range(3)]
        groups=batches(tests)
        self.assertEqual([t for g in groups for t in g],tests)
        self.assertEqual(len(groups),2)
        self.assertTrue(all(len(wire({'cases':[t['input'] for t in g]}).encode())<=MAX_SUITE_INPUT_BYTES for g in groups))
        with self.assertRaises(ValueError):batches([{'input':'x'*(MAX_SUITE_INPUT_BYTES+1)}])

    def test_later_group_failure_cannot_be_hidden_by_an_earlier_pass(self):
        tests=[{'id':str(i),'input':{'text':'x'*50000},'expected':i} for i in range(3)]
        class Fake:
            def check(self,candidate,group,public=False):
                score=int(group[0]['id']!='2')
                return {'score':score,'disposition':'correct' if score else 'test_failure','test_count':len(group),'passed_count':len(group)*score}
        r=ContextRuntime(Fake()).check({'fixture':True},tests)
        self.assertEqual(r['score'],0);self.assertEqual(r['test_count'],3);self.assertEqual(r['passed_count'],2)
        self.assertEqual(r['batches'],2)


if __name__=='__main__':unittest.main()

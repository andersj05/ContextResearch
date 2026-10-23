import ast
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import tasks,study
from .runtime import groups,Runtime
from ..inspectable_repair import runner,client
from ..rollback_pilot.records import wire


def fixture():
    t={'id':'fixture-repository','file':'fixture.py','root':'target','requirements':'Return x+1',
        'source':'def target(x=0):\n    return x-1\n\ndef other():\n    return 7\n',
        'reference_source':'PRIVATE_REFERENCE','engine':'def solve(x):\n    return x\n',
        'selection':{'text':'def target(x=0):\n    return x-1\n'},'arm_order':['full','slice'],
        'tests':[{'id':'public-01','input':{'function':'target','args':[1]},'expected':{'return':2}}]}
    meta={'requested_model':client.MODEL,'session_model':client.MODEL,'effort':client.EFFORT,
        'mcp_inventory':{'complete_inventory':True,'tool_count':0,'resource_count':0,'resource_template_count':0},
        'protocol_observation':{'item_counts':{'userMessage':1,'agentMessage':1}}}
    response={'text':wire({'answer':'def target(x=0):\n    return x+1\n','explanation':'OLD_EXPLANATION'}),
        'metadata':meta,'usage':{'input_tokens':100,'cached_input':20,'output':10,'reasoning':2}}
    m={'evidence_kind':'fixture','model':client.MODEL,'effort':client.EFFORT,'tasks':[t],'max_calls':6,'preflight':{}}
    return t,response,m


class RepositoryTests(unittest.TestCase):
    def test_grouping_keeps_every_case_in_order_with_eight_case_ceiling(self):
        cases=[{'id':str(i),'input':{'i':i},'expected':i} for i in range(30)]
        chunks=groups(cases)
        self.assertEqual([len(c) for c in chunks],[8,8,8,6])
        self.assertEqual([c for group in chunks for c in group],cases)

    def test_exact_32_mutations_change_only_one_real_function(self):
        self.assertEqual(len(tasks.SPECS),32);self.assertEqual(len({v[0] for v in tasks.SPECS}),7)
        for file,root,old,new,_ in tasks.SPECS:
            original,bad,_=tasks.source_parts(file,root,old,new)
            a={n.name:ast.get_source_segment(original,n) for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)}
            b={n.name:ast.get_source_segment(bad,n) for n in ast.parse(bad).body if isinstance(n,ast.FunctionDef)}
            self.assertEqual(set(a),set(b));self.assertNotEqual(a[root],b[root])
            self.assertTrue(all(a[k]==b[k] for k in a if k!=root))
            self.assertEqual(len(tasks.case_inputs(file,root)),24)

    def test_masks_differ_only_in_source_and_never_leak_reference_or_mutation(self):
        t,_,_=fixture();a,b=[tasks.strict_loads(tasks.render(t,arm)) for arm in ('full','slice')]
        a.pop('source.py');b.pop('source.py');self.assertEqual(a,b)
        clone={**t,'reference_source':'OTHER_SECRET','mutation':{'before':'SECRET'},'tests':[t['tests'][0],{'expected':'PRIVATE_TEST'}]}
        self.assertEqual(tasks.render(t,'slice'),tasks.render(clone,'slice'))

    def test_signature_parser_accepts_annotation_omission_and_preserves_other_code(self):
        t,response,_=fixture();current=tasks.artifact(t)
        result=tasks.candidate(t,current,response['text']);self.assertIn('def other():\n    return 7',tasks.rules(result))
        for code in ('def target(x=1):\n    return x\n','def target(y=0):\n    return y\n','def other():\n    return 9\n','@wrap\ndef target(x=0):\n    return x\n'):
            with self.assertRaises(ValueError):tasks.candidate(t,current,wire({'answer':code,'explanation':''}))

    def test_json_difference_distinguishes_bool_from_equal_integer(self):
        diff=tasks.first_difference({'x':[True]}, {'x':[1]})
        self.assertEqual(diff['path'],['x',0]);self.assertIs(diff['expected'],True);self.assertIs(type(diff['observed']),int)
        bounded=tasks.first_difference('x'*3000,None)
        self.assertIn('sha256',bounded['expected'])

    def test_recovery_context_uses_current_source_and_only_public_counterexample(self):
        t,response,_=fixture();current=tasks.candidate(t,tasks.artifact(t),response['text'])
        public={'status':'public_mismatch','disposition':'test_failure','check_id':'public-01','input':{'function':'target','args':[1]},'expected':{'return':2},'observed':{'return':0},'private_secret':'CANARY'}
        text=tasks.render(t,'slice',2,current,public)
        self.assertIn('return x+1',text);self.assertNotIn('CANARY',text);self.assertNotIn('OLD_EXPLANATION',text)
        self.assertNotIn('PRIVATE_REFERENCE',text)

    def test_cached_prefix_cannot_fake_uncached_cost_gate(self):
        cohort=[{'id':str(i),'file':'same-related-file.py'} for i in range(32)];calls={}
        for t in cohort:
            for arm in ('full','slice'):
                c={'task_id':t['id'],'arm':arm,'step':1,'status':'received','artifact_accepted':True,'public':{'score':1},'grade':{'score':1},'generation_seconds':1,
                    'usage':{'input_tokens':1000 if arm=='full' else 800,'cached_input':900 if arm=='full' else 0,'output':0,'reasoning':0}}
                calls[t['id']+arm]=c
        out=study.summarize({'tasks':cohort,'max_calls':192},calls)
        self.assertAlmostEqual(out['aggregate_total_token_ratio'],.8)
        self.assertEqual(out['aggregate_uncached_input_plus_output_ratio'],8)
        self.assertFalse(out['candidate_gate_passed'])
        calls['0slice']={'task_id':'0','arm':'slice','step':1,'status':'unknown','generation_seconds':1}
        out=study.summarize({'tasks':cohort,'max_calls':192},calls);self.assertIsNone(out['aggregate_total_token_ratio'])

    def exercise(self,unknown=False):
        t,response,m=fixture()
        class Transport:
            def __init__(self):self.count=0
            def generate(self,request):
                self.count+=1
                if unknown:raise RuntimeError('Fixture halt')
                return deepcopy(response)
        class Public:
            def audit(self):return {'fixture':True}
            def check(self,*args,**kwargs):return {'score':1,'disposition':'correct'}
        class Private:
            def audit(self):return {'fixture':True}
            def check(self,*args,**kwargs):return {'score':0,'disposition':'fixture_private_fail'}
        with tempfile.TemporaryDirectory(dir=runner.ROOT/'tmp') as temp:
            folder=Path(temp);runner.write_new(folder/'pre_live_validation.json',{'passed':True});transport=Transport()
            with patch.object(runner,'check_bundle',return_value=m):
                result=study.run(folder,transport=transport,public_runtime=Public(),private_runtime=Private())
                audit=study.verify(folder)
                with self.assertRaisesRegex(ValueError,'cannot restart'):study.run(folder,transport=transport,public_runtime=Public(),private_runtime=Private())
            return result,audit,transport.count

    def test_public_pass_stops_even_when_private_score_is_zero(self):
        out,audit,count=self.exercise();self.assertEqual(count,2)
        self.assertEqual(audit['admissions'],2);self.assertEqual(out['correct'],{'full':0,'slice':0})

    def test_unknown_halts_without_retry_or_fabricated_cost(self):
        out,audit,count=self.exercise(unknown=True);self.assertEqual(count,1)
        self.assertEqual(audit['admissions'],1);self.assertEqual(out['unknown'],1)
        self.assertIsNone(out['aggregate_total_token_ratio'])


if __name__=='__main__':unittest.main()

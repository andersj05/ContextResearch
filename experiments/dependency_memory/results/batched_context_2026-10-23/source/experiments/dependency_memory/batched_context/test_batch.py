from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import planner,tasks,study
from ..inspectable_repair import runner,client
from ..rollback_pilot.records import wire


def fixture():
    source='def f(x=0):\n    return x-1\n\ndef g(x=0):\n    return x-2\n\ndef other():\n    return 7\n'
    members=[{'id':'old-'+r,'root':r,'requirements':'Fix '+r,'engine':'def solve(x):\n    return x\n','tests':[{'id':'public-01','input':{'function':r,'args':[1]},'expected':{'return':2}}]} for r in ('f','g')]
    job={'id':'fixture-batch','file':'fixture.py','members':members,'roots':['f','g'],'source':source,'reference_source':'PRIVATE_REFERENCE','engine':members[0]['engine'],
        'selection':{'text':source[:source.index('def other')]},'arm_order':list(tasks.ARMS)}
    m={'evidence_kind':'fixture','model':client.MODEL,'effort':client.EFFORT,'tasks':[job],'max_calls':12,'preflight':{}}
    meta={'requested_model':client.MODEL,'session_model':client.MODEL,'effort':client.EFFORT,
        'mcp_inventory':{'complete_inventory':True,'tool_count':0,'resource_count':0,'resource_template_count':0},
        'protocol_observation':{'item_counts':{'userMessage':1,'agentMessage':1}}}
    return job,m,meta


class BatchTests(unittest.TestCase):
    def test_matching_covers_roots_and_never_pairs_a_transitive_dependency(self):
        source='def a():\n    return b()\ndef b():\n    return 1\ndef c():\n    return 2\ndef d():\n    return 3\n'
        out=planner.plan(source,['a','b','c','d'])
        self.assertEqual(len(out['groups']),2)
        self.assertEqual(sorted(r for group in out['groups'] for r in group),['a','b','c','d'])
        self.assertNotIn(['a','b'],out['groups'])
        self.assertEqual(out,planner.plan(source,['d','c','b','a']))

    def test_dynamic_and_unknown_roots_remain_singletons(self):
        source='A=3\ndef a():\n    return globals()["A"]\ndef b():\n    return 1\n'
        self.assertEqual(planner.plan(source,['a','b'])['groups'],[['a'],['b']])
        self.assertEqual(planner.plan(source,['missing','b'])['groups'],[['b'],['missing']])

    def test_initial_batch_inputs_differ_only_in_source(self):
        job,_,_=fixture();project=tasks.artifact(job)
        a,b=[tasks.strict_loads(tasks.render(job,arm,job['roots'],1,project,None)) for arm in ('batch_full','batch_slice')]
        a.pop('source.py');b.pop('source.py');self.assertEqual(a,b)
        clone=deepcopy(job);clone['reference_source']='NEW_PRIVATE_REFERENCE'
        for member in clone['members']:member['tests']+=[{'expected':'PRIVATE_RESERVED'}]*29
        self.assertEqual(tasks.render(job,'batch_slice',job['roots'],1,project,None),tasks.render(clone,'batch_slice',job['roots'],1,project,None))

    def test_multifunction_patch_is_atomic_and_preserves_untouched_definitions(self):
        job,_,_=fixture();project=tasks.artifact(job)
        code='def f(x=0):\n    return x+1\n\ndef g(x=0):\n    return x*2\n'
        result=tasks.candidate(job,project,wire({'answer':code,'explanation':''}),['f','g'])
        self.assertIn('return x+1',tasks.rules(result));self.assertIn('return x*2',tasks.rules(result));self.assertIn('def other():\n    return 7',tasks.rules(result))
        with self.assertRaises(ValueError):tasks.candidate(job,project,wire({'answer':code.replace('def g(x=0)','def g(y=0)'),'explanation':''}),['f','g'])
        self.assertEqual(tasks.rules(project),job['source'])
        with self.assertRaises(ValueError):tasks.candidate(job,project,wire({'answer':code,'explanation':''}),['f'])

    def test_real_fixed_benchmark_preserves_every_member_once(self):
        jobs=tasks.generate();ids=[m['id'] for j in jobs for m in j['members']]
        self.assertEqual(len(jobs),20);self.assertEqual(len(ids),32);self.assertEqual(len(set(ids)),32)
        self.assertEqual(sum(len(j['members'])==2 for j in jobs),12)
        self.assertEqual(3*(len(ids)+2*len(jobs)),216)

    def exercise(self,unknown=False):
        job,m,meta=fixture()
        class Transport:
            def __init__(self):self.count=0
            def generate(self,request):
                self.count+=1
                if unknown:raise RuntimeError('Fixture halt')
                names=tasks.strict_loads(request)['editable_names']
                code='\n\n'.join('def '+r+'(x=0):\n    return x+1\n' for r in names)
                return {'text':wire({'answer':code,'explanation':'fixture'}),'metadata':meta,'usage':{'input_tokens':100,'cached_input':20,'output':10,'reasoning':2}}
        class Runtime:
            def audit(self):return {'fixture':True}
            def check(self,artifact,tests,*,public=False):
                return {'score':1 if public else 0,'disposition':'correct' if public else 'fixture_private_failure','test_count':len(tests),'passed_count':len(tests) if public else 0}
        with tempfile.TemporaryDirectory(dir=runner.ROOT/'tmp') as temp:
            folder=Path(temp);runner.write_new(folder/'pre_live_validation.json',{'passed':True});transport=Transport()
            with patch.object(runner,'check_bundle',return_value=m):
                out=study.run(folder,transport=transport,runtime=Runtime());audit=study.verify(folder)
                with self.assertRaisesRegex(ValueError,'cannot restart'):study.run(folder,transport=transport,runtime=Runtime())
            return out,audit,transport.count

    def test_serial_two_calls_and_joint_one_call_each_follow_public_scores_only(self):
        out,audit,count=self.exercise();self.assertEqual(count,4);self.assertEqual(audit['admissions'],4)
        self.assertEqual(out['correct_members'],{a:0 for a in tasks.ARMS})
        self.assertEqual(len(out['planned_call_dispositions']),12)

    def test_unknown_halts_and_cannot_be_given_a_free_cost(self):
        out,audit,count=self.exercise(unknown=True);self.assertEqual(count,1);self.assertEqual(audit['admissions'],1)
        self.assertEqual(out['unknown'],1);self.assertIsNone(out['contrasts']['combined_vs_serial']['aggregate_total_token_ratio'])

    def test_cache_only_improvement_cannot_pass(self):
        jobs=[];calls={};ends={};index=0
        for j in range(20):
            members=[{'id':str(index+i)} for i in range(2 if j<12 else 1)];index+=len(members)
            job={'id':str(j),'file':'related.py','roots':[m['id'] for m in members],'members':members};jobs.append(job)
            for arm in tasks.ARMS:
                n=len(members) if arm=='serial_full' else 1
                for i in range(n):
                    calls[str(j)+arm+str(i)]={'job_id':str(j),'arm':arm,'status':'received','artifact_accepted':True,'generation_seconds':1,
                        'usage':{'input_tokens':1000 if arm=='serial_full' else (1300 if len(members)==2 else 800),'cached_input':900 if arm=='serial_full' else 0,'output':0,'reasoning':0}}
                ends[str(j)+'--'+arm]={'member_grades':{m['id']:{'score':1} for m in members},'terminal_grading_seconds':0,'stages':[]}
        out=study.summarize({'tasks':jobs,'max_calls':216},calls,ends)
        self.assertLess(out['contrasts']['combined_vs_serial']['aggregate_total_token_ratio'],.75)
        self.assertGreater(out['contrasts']['combined_vs_serial']['aggregate_uncached_input_plus_output_ratio'],1)
        self.assertFalse(out['candidate_gate_passed'])
        for c in calls.values():c['usage']['cached_input']=0
        self.assertTrue(study.summarize({'tasks':jobs,'max_calls':216},calls,ends)['candidate_gate_passed'])


if __name__=='__main__':unittest.main()

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import probe
from ..inspectable_repair import runner, client
from ..rollback_pilot.records import wire


def fixture():
    source='def _build_one():\n    return lambda data: 0\n\ndef _build_two():\n    return lambda data: 0\n'
    task={'id':'fixture','source':source,'engine':'def solve(data):\n    return data\n',
        'editable_names':['_build_one','_build_two'],'contracts':{'one':'Return one','two':'Return two'},
        'public_examples':[{'input':0,'expected':1}], 'tests':[{'id':'public-01','input':{},'expected':{}}],
        'reference_source':'PRIVATE_REFERENCE','oracle_components':'PRIVATE_ORACLE'}
    response=wire({'answer':'def _build_one():\n    return lambda data: 1\n','explanation':'EXPLANATION_CANARY'})
    meta={'requested_model':client.MODEL,'session_model':client.MODEL,'effort':client.EFFORT,
        'mcp_inventory':{'complete_inventory':True,'tool_count':0,'resource_count':0,'resource_template_count':0},
        'protocol_observation':{'item_counts':{'userMessage':1,'agentMessage':1}}}
    base={'status':'received','text':response,'grade':{'score':0},
        'usage':{'input_tokens':100,'cached_input':20,'output':10,'reasoning':2},'metadata':meta}
    public={'score':0,'status':'public_mismatch','disposition':'test_failure','check_id':'public-01',
        'input':{'one':4,'two':7},'expected':{'one':1,'two':2},'observed':{'one':0,'two':2},'detail':'Public mismatch'}
    rows=[{'id':'fixture--'+a,'task_id':'fixture','arm':a,'public':deepcopy(public)} for a in ('full','slice')]
    m={'evidence_kind':'fixture','model':client.MODEL,'effort':client.EFFORT,'tasks':rows,
        'eligible_order':[r['id'] for r in rows],'max_calls':4,'preflight':{}}
    prefix={r['id']:{**deepcopy(base),'arm':r['arm']} for r in rows}
    return task,base,public,m,prefix


class RecoveryTests(unittest.TestCase):
    def test_feedback_is_exact_first_public_feature_and_masks_other_data(self):
        _,_,public,_,_=fixture();public['private_canary']='SECRET';before=deepcopy(public)
        projected=probe.feedback(public)
        self.assertEqual(projected,{'status':'public_mismatch','disposition':'test_failure','check_id':'public-01',
            'feature':'one','input':4,'expected':1,'observed':0})
        self.assertEqual(public,before)

    def test_request_uses_current_artifact_and_is_invariant_to_private_data(self):
        task,base,public,_,_=fixture();artifact=probe.parent_tasks.candidate(task,base['text'])
        request=probe.render(task,artifact,public)
        self.assertIn('return lambda data: 1',request)
        for marker in ('PRIVATE_REFERENCE','PRIVATE_ORACLE','EXPLANATION_CANARY'):self.assertNotIn(marker,request)
        changed={**task,'tests':['UNRELATED_PRIVATE_DATA'],'reference_source':'OTHER_REF','oracle_components':{}}
        self.assertEqual(request,probe.render(changed,artifact,public))

    def test_second_patch_keeps_prior_partial_fix_and_rejects_foreign_changes(self):
        task,base,_,_,_=fixture();first=probe.parent_tasks.candidate(task,base['text'])
        second=probe.accepted(task,first,wire({'answer':'def _build_two():\n    return lambda data: 2\n','explanation':'fixture'}))
        self.assertIn('return lambda data: 1',probe.rules(second));self.assertIn('return lambda data: 2',probe.rules(second))
        with self.assertRaises(ValueError):probe.accepted(task,first,wire({'answer':'def foreign():\n    return 9\n','explanation':''}))

    def test_all_prefix_costs_count_and_unknown_cost_is_not_a_free_zero(self):
        _,base,_,m,prefix=fixture();m['eligible_order']=[]
        a=probe.summarize(m,prefix,{})
        self.assertEqual(a['known_total_tokens_including_prefix'],{'full':110,'slice':110})
        unknown={'trajectory':'fixture--slice','arm':'slice','step':2,'status':'unknown','generation_seconds':1}
        b=probe.summarize(m,prefix,{'unknown':unknown})
        self.assertEqual(b['prefix_plus_new_admissions'],3)
        self.assertIsNone(b['aggregate_total_token_ratio']);self.assertFalse(b['all_token_costs_known'])
        self.assertEqual(b['paired_cells']['incomplete'],1)

    def exercise(self,public_scores,private_scores,unknown=False):
        task,base,public,m,prefix=fixture();m['eligible_order']=['fixture--full']
        class Transport:
            def __init__(self):self.count=0
            def generate(self,request):
                self.count+=1
                if unknown:raise RuntimeError('Fixture transport halt')
                return {k:deepcopy(base[k]) for k in ('text','usage','metadata')}
        class Public:
            def audit(self):return {'fixture':True}
            def check(self,artifact,tests,*,public=True):
                score=public_scores.pop(0)
                return {**deepcopy(fixture()[2]),'score':score}
        class Private:
            def audit(self):return {'fixture':True}
            def check(self,artifact,tests,*,public=False):return {'score':private_scores.pop(0)}
        with tempfile.TemporaryDirectory(dir=runner.ROOT/'tmp') as temp:
            folder=Path(temp);runner.write_new(folder/'pre_live_validation.json',{'passed':True})
            transport=Transport()
            with patch.object(probe,'bindings',return_value=(m,{'fixture':task},prefix)):
                result=probe.run(folder,transport=transport,public_runtime=Public(),private_runtime=Private())
                checked=probe.verify(folder)
                with self.assertRaisesRegex(ValueError,'cannot restart'):
                    probe.run(folder,transport=transport,public_runtime=Public(),private_runtime=Private())
            self.assertEqual(checked['admissions'],transport.count)
            return result,transport.count

    def test_private_success_cannot_stop_public_failure_and_public_pass_stops_private_failure(self):
        result,count=self.exercise([0,1],[1,0])
        self.assertEqual(count,2)
        self.assertEqual(result['terminal_correct']['full'],0)
        self.assertEqual(result['prefix_plus_new_admissions'],4)

    def test_public_pass_stops_immediately_even_if_private_grade_fails(self):
        result,count=self.exercise([1],[0]);self.assertEqual(count,1)
        self.assertEqual(result['terminal_correct']['full'],0)

    def test_unknown_is_preserved_without_resending_or_invented_grade(self):
        result,count=self.exercise([],[],unknown=True)
        self.assertEqual(count,1);self.assertEqual(result['new_unknown'],1)
        self.assertIsNone(result['aggregate_total_token_ratio'])


if __name__=='__main__':unittest.main()

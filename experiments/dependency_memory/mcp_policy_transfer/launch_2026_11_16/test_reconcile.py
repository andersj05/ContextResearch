import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from . import reconcile
from ...navigation_mcp.telemetry import Journal


class ReconciliationTests(unittest.TestCase):
    def fixture(self,root,arm='native',events=(),unsupported=()):
        out=root/'output';out.mkdir();journals=root/'journals';journals.mkdir()
        (out/'record.json').write_text(json.dumps({'elapsed_ms':100,'timed_out':False,'exit_code':0,'native':{
            'usage':{'input_tokens':10,'output_tokens':2},'malformed':[],'completed_turns':1,'unsupported_items':list(unsupported)}}))
        (out/'changes.json').write_text('[]')
        (out/'events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
        return {'identity':'authored','task':'authored','arm':arm,'journals':str(journals)},out

    def run_reconcile(self,root,spec,out):
        with patch.object(reconcile,'RUN',root),patch.object(reconcile,'grade',return_value={'known':True,'passed':True,'cases':[['case','passed']]}):
            return reconcile.reconcile(spec,out,True)

    def test_native_nonuse_is_valid_but_web_access_is_not(self):
        for unsupported,allowed in (([],True),(['web_search'],False)):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d);spec,out=self.fixture(root,unsupported=unsupported)
                result=self.run_reconcile(root,spec,out)
                self.assertTrue(result['journal_ok']);self.assertEqual(result['source_access_ok'],allowed)
                self.assertEqual(result['tokens'],12)

    def test_recorded_backend_error_matches_delivery_and_tampering_fails(self):
        class Backend:
            def code_read(self,*args):raise ValueError('unknown authored identifier')
        for message,valid in (('unknown authored identifier',True),('different error',False)):
            with tempfile.TemporaryDirectory() as d:
                root=Path(d)
                event={'type':'item.completed','item':{'type':'mcp_tool_call','server':'source_navigation','tool':'code_read',
                    'result':{'isError':True,'content':[{'type':'text','text':'Error executing tool code_read: '+message}]}}}
                spec,out=self.fixture(root,'reader',[event],['mcp_tool_call'])
                with Journal(Path(spec['journals'])/'authored.jsonl',{}) as journal:
                    with self.assertRaises(ValueError):journal.invoke(Backend(),'code_read',['bad'],{})
                result=self.run_reconcile(root,spec,out)
                self.assertEqual(result['journal_ok'],valid);self.assertEqual(result['helper_response_bytes'],0)


if __name__=='__main__':unittest.main()

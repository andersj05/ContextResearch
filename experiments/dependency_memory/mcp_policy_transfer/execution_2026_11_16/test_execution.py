import json,unittest
from .adopt import excluded,NOTICE
from .run import ordinary_terminal
from ..compatibility_2026_11_16.prepare import corrected
from ..launch_2026_11_16.tasks import COHORT,OLD,prompt


class ExecutionTests(unittest.TestCase):
    def test_exclusions_are_exact_fixed_public_cases_and_never_trusted_filter(self):
        for task in COHORT:
            if not task['identity'].startswith('boltons'):continue
            cases=json.loads((OLD/'qualification'/(task['control_prefix']+'-public')/'cases.json').read_text())['cases']
            removed=[r['name'] for r in cases if excluded(r['name'])]
            self.assertEqual(len(removed),12)
            self.assertEqual(sum(n.endswith('::test_wraps_async') for n in removed),1)
            self.assertTrue(all('socketutils' in n or n.endswith('::test_wraps_async') for n in removed))
    def test_helper_prompts_have_identical_disclosure(self):
        for task in ('boltons-475','boltons-474'):
            texts=[prompt(task,a,'C:/python.exe').replace('The trusted evaluation',NOTICE+'\nThe trusted evaluation') for a in ('reader','cost','bundle')]
            self.assertEqual(len(set(texts)),1);self.assertEqual(texts[0].count(NOTICE),1)
    def test_disabled_tables_receive_transport_without_enabling_or_changing_source(self):
        result=corrected(['mcp_servers.old.enabled=false','mcp_servers.source_navigation={command="real",enabled=true}','features.apps=false'])
        self.assertIn('features.apps=false',result)
        self.assertTrue(any(s.startswith('mcp_servers.old=') and 'unused-disabled-pilot-server' in s and 'false' in s for s in result))
        self.assertTrue(any(s.startswith('mcp_servers.source_navigation=') and 'real' in s for s in result))
    def test_bootstrap_failure_stops_but_enforced_timeout_can_continue(self):
        r={'failure':None,'timed_out':False,'exit_code':1,'native':{'completed_turns':0}}
        self.assertFalse(ordinary_terminal(r));r['timed_out']=True;self.assertTrue(ordinary_terminal(r))
        r['failure']={'type':'OSError'};self.assertFalse(ordinary_terminal(r))
    def test_native_completion_is_separate_from_repair_correctness(self):
        self.assertTrue(ordinary_terminal({'failure':None,'timed_out':False,'exit_code':0,'native':{'completed_turns':1},'passed':False}))


if __name__=='__main__':unittest.main()

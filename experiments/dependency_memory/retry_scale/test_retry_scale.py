import unittest

from .ci_analysis import job_times, valid_pair
from .next_check import choose_tests, uniform_probability
from .traces import analyze, classify_call, classify_result, solely_test
from .track import encode
from .track_analysis import contract
import json


class BoundaryTests(unittest.TestCase):
    def test_frozen_science_records_reconcile_without_a_live_service(self):
        from .verify import verify
        summary=verify()
        self.assertEqual(summary['native_sessions'],128+27+14+2)
        self.assertEqual(summary['trajectories'],4*256)

    def test_previous_errors_can_cover_two_disjoint_proposals(self):
        methods=['a','b','c']
        self.assertEqual(choose_tests(methods,[{'c','b'},{'c'},{'a'}],2),['c','a'])
        self.assertEqual(choose_tests(methods,[],2),['a','b'])
        self.assertAlmostEqual(float(uniform_probability(4,2,2)),5/6)

    def test_shell_compound_and_unavailable_output(self):
        self.assertFalse(solely_test('gofmt -w file.go && go test ./pkg'))
        self.assertFalse(solely_test('git stash && pytest'))
        self.assertTrue(solely_test('cd /repo && go test ./pkg 2>&1 | tail -30'))
        kind,info=classify_call(dict(input={'cmd':'cat > x <<EOF\nprint(1)\nEOF\npytest -q'}))
        self.assertEqual(kind,'test')
        self.assertTrue(info['mixed_write'])
        self.assertEqual(classify_result({'content':'testing: warning: no tests to run\nok pkg 0.01s [no tests to run]'})[0],'no_tests')
        self.assertEqual(classify_result({'content':'--- FAIL: TestCount (0.00s)'})[0],'test_failure')
        self.assertEqual(classify_result({'content':''})[0],'unknown')

    def test_concurrent_edit_prevents_unchanged_retry(self):
        events=[
            {'seq':1,'type':'tool_call','tool':'edit','tool_call_id':'e','input':{}},
            {'seq':2,'type':'tool_call','tool':'shell','tool_call_id':'a','input':{'cmd':'pytest'}},
            {'seq':3,'type':'tool_result','tool_call_id':'a','content':'1 failed in 0.01s'},
            {'seq':4,'type':'tool_result','tool_call_id':'e','content':'done'},
            {'seq':5,'type':'tool_call','tool':'shell','tool_call_id':'b','input':{'cmd':'pytest'}},
            {'seq':6,'type':'tool_result','tool_call_id':'b','content':'1 passed in 0.01s'}]
        row=dict(trajectory=json.dumps(dict(events=events)),trajectory_id='r',repo='p',instance_id='i',scaffold='s',model='m',resolved=True)
        result=analyze(row)['tests'][0]
        self.assertTrue(result['same']['overlap'])
        self.assertFalse(result['same']['read_only'])

    def test_same_ci_identity_and_executed_jobs(self):
        base=dict(id=3,head_sha='abc',workflow_id=9,status='completed',conclusion='success')
        report=dict(binding='matched',id=3,last=base,attempt1=dict(base,run_attempt=1),attempt2=dict(base,run_attempt=2))
        self.assertTrue(valid_pair(report))
        job=dict(id=6,run_id=3,run_attempt=2,head_sha='abc',conclusion='success',
                 started_at='2026-01-01T00:00:01Z',completed_at='2026-01-01T00:00:11Z')
        old=dict(job,id=5,run_attempt=1)
        both={'1':dict(complete=True,jobs=[old]),'2':dict(complete=True,jobs=[old,job])}
        self.assertEqual(job_times(report,both),dict(jobs=1,seconds=10,span=10))
        report['attempt2']['head_sha']='xyz'
        self.assertFalse(valid_pair(report))
        self.assertIsNone(job_times(report,both))

    def test_alternatives_respect_multiplicity_and_inner_order(self):
        row=dict(slug='dominoes',op='candidate',arguments=[encode(([(1,2),(1,2)],)),encode({})],
                 value=encode([(1,2),(2,1)]))
        self.assertEqual(contract(row)[0],'permitted')
        with self.assertRaises(AssertionError):
            contract(dict(row,value=encode([(1,1),(1,1)])))
        row=dict(slug='pythagorean-triplet',op='candidate',arguments=[encode((12,)),encode({})],value=encode([[3,4,5]]))
        self.assertEqual(contract(row)[0],'permitted')
        with self.assertRaises(AssertionError):
            contract(dict(row,value=encode([[4,3,5]])))


if __name__=='__main__':
    unittest.main()

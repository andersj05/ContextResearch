"""Scientific admission, access and independent-grading invariants."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from . import fresh_grade as grading
from . import fresh_workflow as workflow
from . import fresh_common as common


class FreshTests(unittest.TestCase):
    def setUp(self):
        parent=common.ROOT/'tmp';parent.mkdir(exist_ok=True)
        self.temporary=tempfile.TemporaryDirectory(prefix='fresh-runner-',dir=parent)
        self.root=Path(self.temporary.name).resolve();self.root.relative_to(parent.resolve())
        self.addCleanup(self.temporary.cleanup)

    def cohort(self):
        return [{'id':'case'+str(i),'repo':'repo/'+str(i//2),'pr':i,'prompt':'Repair '+str(i),
                 'regression_contract':['Preserve declared behavior'],'cross_definition':True,'relationship':'caller/callee'} for i in range(8)]

    def test_schedule_covers_exact_pairs_and_counterbalances_orders_with_identical_prompts(self):
        cohort=self.cohort();rows=workflow.build_schedule(cohort)
        expected={(task['id'],arm,repeat) for task in cohort for arm in ('reader','bundle') for repeat in (1,2)}
        self.assertEqual(len(rows),32)
        self.assertEqual({(r['task_id'],r['arm'],r['repeat']) for r in rows},expected)
        self.assertEqual(len({r['id'] for r in rows}),32)
        for task in cohort:
            group=[r for r in rows if r['task_id']==task['id']]
            self.assertEqual(len({r['prompt_sha256'] for r in group}),1)
            self.assertNotEqual(group[0]['arm'],group[2]['arm'])
        first=[r['task_id'] for r in rows[:16:2]]
        self.assertEqual(first,list(reversed([r['task_id'] for r in rows[16::2]])))

    def test_cohort_rejects_reused_tasks_duplicate_ids_and_missing_contracts(self):
        cohort=self.cohort();qualified={'passed':True,'tasks':[{'task_id':t['id'],'passed':True} for t in cohort]}
        workflow.validate_cohort(cohort,qualified,[])
        with self.assertRaises(ValueError):workflow.validate_cohort(cohort,qualified,[cohort[0]])
        for change in ({'id':cohort[1]['id']},{'prompt':''},{'regression_contract':[]}):
            edited=[{**cohort[0],**change}]+cohort[1:]
            with self.assertRaises(ValueError):workflow.validate_cohort(edited,qualified,[])
        with self.assertRaises(ValueError):workflow.validate_cohort(cohort,{'passed':True,'tasks':qualified['tasks'][:-1]},[])

    def test_wrong_repair_can_continue_but_accounting_access_or_helper_failure_cannot(self):
        good={'known_completion':True,'helper_unchanged':True,'success':False,'unsupported_items':[],'errors':[]}
        self.assertTrue(workflow.continuation_allowed(good))
        for key,value in [('known_completion',False),('helper_unchanged',False),('unsupported_items',['web_search']),('errors',['transport'])]:
            self.assertFalse(workflow.continuation_allowed({**good,key:value}))

    def test_production_replay_rejects_wrong_before_and_ignores_actor_tests(self):
        (self.root/'src/demo').mkdir(parents=True)
        source=self.root/'src/demo/value.py';source.write_text('value = 1\n',newline='\n')
        (self.root/'tests').mkdir();trusted=self.root/'tests/test_value.py';trusted.write_text('trusted\n')
        task={'production_roots':['src/demo']}
        changes=[{'path':'src/demo/value.py','before':'value = 1\n','after':'value = 2\n'},
                 {'path':'tests/test_value.py','before':'trusted\n','after':'weakened\n'}]
        self.assertEqual(grading.apply_changes(task,self.root,changes),['src/demo/value.py'])
        self.assertEqual(trusted.read_text(),'trusted\n')
        with self.assertRaises(ValueError):grading.apply_changes(task,self.root,changes)
        self.assertFalse(grading.production_path(task,'src/demo/../../../escape.py'))

    def test_source_origin_and_guarded_spawn_work_in_real_pytest_wrapper(self):
        (self.root/'demo').mkdir();(self.root/'demo/__init__.py').write_text('')
        (self.root/'pyproject.toml').write_text('[tool.pytest.ini_options]\naddopts=["--import-mode=importlib"]\n')
        task={'modules':['demo']}
        grading.install_test_wrapper(task,self.root)
        deps=self.root/'.context-tool/dependencies';deps.mkdir()
        (deps/'spawn_fixture.py').write_text('def double(value):\n    return value * 2\n')
        (self.root/'test_spawn.py').write_text('import multiprocessing\nfrom spawn_fixture import double\ndef test_spawn():\n    with multiprocessing.get_context("spawn").Pool(1) as pool:\n        assert pool.apply(double,(4,)) == 8\n')
        result=common.run([str(common.PYTHON),str(self.root/'.context-tool/test.py'),'-q','test_spawn.py'],self.root,60)
        self.assertEqual(result['exit_code'],0,result['stdout']+result['stderr'])
        self.assertFalse(result['timed_out'])
        self.assertIn('1 passed',result['stdout'])
        self.assertIn(str(self.root).replace('\\','\\\\'),result['stdout'])

    def test_project_collection_settings_are_preserved(self):
        (self.root/'pyproject.toml').write_text('[tool.pytest.ini_options]\nnorecursedirs="tests/typing"\nfilterwarnings=["error"]\nxfail_strict=true\n')
        grading.install_test_wrapper({'modules':['demo']},self.root)
        ini=(self.root/'.context-tool/pytest.ini').read_text()
        self.assertIn('norecursedirs = tests/typing',ini)
        self.assertIn('    error',ini)
        self.assertIn('xfail_strict = true',ini)
        self.assertNotIn('importlib',ini)

    def test_qualification_requires_target_failure_and_retained_public_cases(self):
        passing={'success':True,'counts':{'failure':0,'error':0},'cases':[{'name':'a','status':'passed'}],
                 'identity':'check','seconds':1,'timed_out':False}
        failing={**passing,'success':False,'counts':{'failure':1,'error':0}}
        records={'public':passing,'base':failing,'reference':passing}
        self.assertTrue(grading.assess({'id':'x'},records)['passed'])
        self.assertFalse(grading.assess({'id':'x'},{**records,'base':{**failing,'counts':{'failure':0,'error':1}}})['passed'])
        self.assertFalse(grading.assess({'id':'x'},{**records,'reference':{**passing,'cases':[]}})['passed'])

    def fake_process(self, event, timeout=False):
        class Process:
            pid,returncode=12345,0
            def __init__(process,*args,**kwargs):process.out=kwargs['stdout']
            def communicate(process,payload,timeout):
                process.out.write((json.dumps(event)+'\n').encode());process.out.flush()
                if timeout_fixture:raise subprocess.TimeoutExpired('offline fixture',timeout)
            def wait(process,timeout):process.returncode=-1;return -1
        timeout_fixture=timeout
        return Process

    def test_admitted_model_identity_is_never_launched_twice(self):
        event={'type':'turn.completed','usage':{'input_tokens':40,'cached_input_tokens':20,'output_tokens':5}}
        task={**self.cohort()[0],'modules':['demo']};destination=self.root/'episode'
        with patch.object(workflow.subprocess,'Popen',side_effect=self.fake_process(event)) as launch:
            result=workflow.execute({'id':'offline'},task,self.root,destination)
            self.assertTrue(result['known_completion']);self.assertEqual(result['usage']['total_tokens'],45)
            with self.assertRaises(FileExistsError):workflow.execute({'id':'offline'},task,self.root,destination)
            self.assertEqual(launch.call_count,1)

    def test_timeout_preserves_available_usage_and_blocks_completion(self):
        event={'type':'turn.completed','usage':{'input_tokens':40,'cached_input_tokens':20,'output_tokens':5}}
        with patch.object(workflow.subprocess,'Popen',side_effect=self.fake_process(event,True)),patch.object(workflow.subprocess,'run') as terminate:
            result=workflow.execute({'id':'offline'},{**self.cohort()[0],'modules':['demo']},self.root,self.root/'episode')
        self.assertTrue(result['timed_out']);self.assertFalse(result['known_completion'])
        self.assertEqual(result['usage']['total_tokens'],45)
        self.assertEqual(terminate.call_args.args[0],['taskkill','/PID','12345','/T','/F'])

    def test_git_trust_is_exact_normalized_and_research_source_is_denied(self):
        arguments=workflow.overrides(self.root,{'modules':['demo']})
        value=next(arg for arg in arguments if arg.startswith('shell_environment_policy.set.GIT_CONFIG_VALUE_0='))
        self.assertEqual(json.loads(value.split('=',1)[1]),self.root.as_posix())
        self.assertNotIn('*',value)
        profile=next(arg for arg in arguments if arg.startswith('permissions.decision-fresh='))
        self.assertIn(json.dumps(common.ROOT.as_posix())+'="deny"',profile)
        self.assertIn('network={enabled=false}',profile)

    def test_clock_aliases_only_cover_the_two_verified_parameter_shapes(self):
        task={'repo':'marshmallow-code/marshmallow'}
        prefix='tests.test_deserialization.TestFieldDeserialization::test_invalid_datetime_deserialization'
        first=grading.stable_case_name(task,prefix+'[23:36:39 2026-11-06]')
        self.assertEqual(first,grading.stable_case_name(task,prefix+'[00:01:02 2026-11-07]'))
        self.assertNotEqual(first,grading.stable_case_name(task,prefix+'[11-06-2026 23:36:39]'))
        ordinary=prefix+'[2018-01]'
        self.assertEqual(grading.stable_case_name(task,ordinary),ordinary)
        elsewhere='other::test_invalid_datetime_deserialization[23:36:39 2026-11-06]'
        self.assertEqual(grading.stable_case_name(task,elsewhere),elsewhere)


if __name__ == '__main__':
    unittest.main()

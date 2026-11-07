"""Independent allocation, baseline and analysis-gate invariants."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import tempfile

from .analyze import practical_gate
from .config import ROOT, PACKAGE, ARMS, RUN
from .grading import tasks, production_path, retained_case_aliases,validate
from .harness import build_schedule,install_tools,snapshot


class ProtocolTests(unittest.TestCase):
    def test_all_task_arm_repeat_identities_once_and_order_counterbalanced(self):
        cohort = [{'id': 'fixture' + str(i), 'prompt': 'Repair symptom ' + str(i)} for i in range(8)]
        schedule = build_schedule(cohort)
        expected = {(task['id'], arm, repeat) for task in cohort for arm in ARMS for repeat in (1, 2)}
        actual = [(r['task_id'], r['arm'], r['repeat']) for r in schedule]
        self.assertEqual(set(actual), expected)
        self.assertEqual(len(actual), 32)
        self.assertEqual(len({r['id'] for r in schedule}), 32)
        for task in cohort:
            first = [r['arm'] for r in schedule if r['task_id'] == task['id'] and r['repeat'] == 1]
            second = [r['arm'] for r in schedule if r['task_id'] == task['id'] and r['repeat'] == 2]
            self.assertEqual(first, list(reversed(second)))
            self.assertEqual(len({r['prompt_sha256'] for r in schedule if r['task_id'] == task['id']}), 1)

    def test_cohort_and_repositories_are_new_to_both_native_studies(self):
        old = []
        for package in ('codex_workflow', 'context_controller'):
            old.extend(json.loads((ROOT / 'experiments/dependency_memory' / package / 'tasks.json').read_text(encoding='utf-8')))
        fresh = tasks()
        self.assertEqual(len(fresh), 8)
        self.assertGreaterEqual(len({t['repo'] for t in fresh}), 3)
        self.assertFalse({(t['repo'], t['pr']) for t in old} & {(t['repo'], t['pr']) for t in fresh})
        self.assertFalse({t['repo'] for t in old} & {t['repo'] for t in fresh})

    def test_frozen_controller_precedes_task_search_and_is_unchanged(self):
        freeze = json.loads((PACKAGE / 'controller_freeze.json').read_text(encoding='utf-8'))
        self.assertIn('before fresh task', freeze['stage'])
        for relative, expected in freeze['files'].items():
            self.assertEqual(hashlib.sha256((ROOT / relative).read_bytes()).hexdigest(), expected, relative)

    def test_production_filter_cannot_accept_grader_or_traversal_edits(self):
        task = {'production_root': 'src/example'}
        for path in ('../src/example/a.py', 'src/example/tests/a.py', '/src/example/a.py', 'src/example_other/a.py', 'tests/test_a.py'):
            self.assertFalse(production_path(task, path))
        self.assertTrue(production_path(task, 'src/example/a.py'))

    def test_upstream_insertions_retain_parameter_values_and_case_coverage(self):
        by_id={t['id']:t for t in tasks()}
        for identity,count in (('new6',14),('new7',17)):
            aliases=retained_case_aliases(by_id[identity])
            self.assertEqual(len(aliases),count)
            self.assertEqual(len(set(aliases.values())),count)
            # Use independently captured pytest identities, not the formatter
            # used to construct the alias mapping.
            before=json.loads((RUN/'task_validation'/(identity+'-public_base.json')).read_text())
            after=json.loads((RUN/'task_validation'/(identity+'-heldout_reference.json')).read_text())
            old={r['name'] for r in before['cases']}
            new={r['name'] for r in after['cases']}
            self.assertTrue({aliases.get(name,name) for name in old}<=new)

    def test_actor_dependency_copy_excludes_the_evaluated_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for module in ('packaging','dateutil'):
                target=root/'runtime/Lib/site-packages'/module
                target.mkdir(parents=True)
                (target/'__init__.py').write_text('VALUE = 7\n')
            actor=root/'actor';(actor/'src/packaging').mkdir(parents=True)
            with patch('experiments.dependency_memory.context_controller_v2.harness.ACTORS',root):
                bindings=install_tools(actor,'reader',{'repo':'pypa/packaging'})
            self.assertFalse((actor/'.context-tool/dependencies/packaging').exists())
            self.assertEqual((actor/'.context-tool/dependencies/dateutil/__init__.py').read_text(),'VALUE = 7\n')
            self.assertIn('dependencies/dateutil/__init__.py',bindings)

    def test_partial_intake_recheck_preserves_all_other_task_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            cohort=[{'id':'fixture'+str(i)} for i in range(8)]
            prior=[{'task_id':t['id'],'valid':True,'untouched_marker':t['id']} for t in cohort]
            (root/'task_validation.json').write_text(json.dumps({'passed':True,'tasks':prior}))
            def fake_grade(task,**kwargs):
                success=kwargs.get('public',False) or kwargs.get('reference',False)
                return dict(success=success,counts={'passed':int(success),'failure':int(not success),'error':0,'skipped':0},
                            exit_code=0 if success else 1,seconds=0,
                            cases=[{'name':'fixture_test','status':'passed' if success else 'failure'}])
            with patch('experiments.dependency_memory.context_controller_v2.grading.RUN',root), \
                 patch('experiments.dependency_memory.context_controller_v2.grading.tasks',return_value=cohort), \
                 patch('experiments.dependency_memory.context_controller_v2.grading.grade',side_effect=fake_grade):
                self.assertTrue(validate(['fixture0']))
            saved=json.loads((root/'task_validation.json').read_text())
            self.assertTrue(saved['passed'])
            self.assertEqual(len(saved['tasks']),8)
            self.assertEqual(saved['tasks'][1:],prior[1:])

    def test_snapshot_preserves_source_and_excludes_generated_test_cache(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'src').mkdir();(root/'.hypothesis').mkdir()
            (root/'src/module.py').write_bytes(b'VALUE = 1\r\n')
            (root/'.hypothesis/cache.gz').write_bytes(b'\xff\xfe\x00')
            (root/'asset.bin').write_bytes(b'\xff\x00')
            saved=snapshot(root)
            self.assertEqual(saved['src/module.py'],'VALUE = 1\r\n')
            self.assertNotIn('.hypothesis/cache.gz',saved)
            self.assertEqual(saved['asset.bin'],{'binary_sha256':hashlib.sha256(b'\xff\x00').hexdigest()})


class GateTests(unittest.TestCase):
    def rows(self, baseline=1, treatment=1):
        return [{'reader_success': baseline, 'quality_success': treatment} for _ in range(8)]

    def test_efficiency_gate_keeps_failed_tasks_in_quality_comparison(self):
        rows = self.rows()
        self.assertTrue(practical_gate(rows, .85, 1.10, True, True)['met'])
        rows[0]['quality_success'] = 0
        self.assertFalse(practical_gate(rows, .5, .5, True, True)['met'])

    def test_quality_gate_needs_two_additional_passes_and_limited_resources(self):
        rows = self.rows()
        rows[0]['quality_success'] = 2
        self.assertFalse(practical_gate(rows, 1., 1., True, True)['met'])
        rows[1]['quality_success'] = 2
        self.assertTrue(practical_gate(rows, 1.10, 1.10, True, True)['quality_path'])
        self.assertFalse(practical_gate(rows, 1.11, 1., True, True)['met'])

    def test_aggregate_quality_gain_cannot_hide_two_to_zero_task_regression(self):
        rows = self.rows(0, 1)
        rows[0] = {'reader_success': 2, 'quality_success': 0}
        self.assertFalse(practical_gate(rows, .8, .8, True, True)['met'])

    def test_missing_accounting_or_integrity_failure_cannot_pass(self):
        for complete, integrity in ((False, True), (True, False), (False, False)):
            self.assertFalse(practical_gate(self.rows(0, 2), .5, .5, complete, integrity)['met'])


if __name__ == '__main__':
    unittest.main()

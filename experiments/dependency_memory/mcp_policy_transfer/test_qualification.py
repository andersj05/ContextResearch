"""Scientific grading invariants: failed subtests cannot become passing repairs."""
import io
import ast
import unittest
from types import SimpleNamespace
from .pytest_runner import Capture
from .unittest_runner import RecordedResult, flatten
from .audit_intake import junit_key
from .audit_sources import insertion_preserves


def run_cases(case):
    return unittest.TextTestRunner(stream=io.StringIO(), resultclass=RecordedResult).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(case))


class TestQualificationCapture(unittest.TestCase):
    def test_later_skip_cannot_erase_failed_subtest(self):
        class Fixture(unittest.TestCase):
            def test_behavior(self):
                with self.subTest(case='wrong'):
                    self.assertEqual(1, 2)
                with self.subTest(case='unavailable'):
                    self.skipTest('optional dependency')
                with self.subTest(case='right'):
                    self.assertEqual(1, 1)
        result = run_cases(Fixture)
        self.assertFalse(result.wasSuccessful())
        self.assertEqual(result.records[0]['status'], 'failure')
        self.assertEqual([c['status'] for c in result.records[0]['subtests']], ['failure', 'skipped', 'passed'])

    def test_error_outweighs_later_assertion_failure(self):
        class Fixture(unittest.TestCase):
            def test_behavior(self):
                with self.subTest(case='exception'):
                    raise ValueError('behavior error')
                with self.subTest(case='assertion'):
                    self.fail('wrong output')
        result = run_cases(Fixture)
        self.assertFalse(result.wasSuccessful())
        self.assertEqual(result.records[0]['status'], 'error')

    def test_runs_do_not_share_case_records(self):
        class Fixture(unittest.TestCase):
            def test_behavior(self):
                pass
        first, second = run_cases(Fixture), run_cases(Fixture)
        self.assertEqual(len(first.records), 1)
        self.assertEqual(len(second.records), 1)
        self.assertIsNot(first.records, second.records)

    def test_discovery_and_outcomes_account_for_skip_and_unexpected_success(self):
        class Fixture(unittest.TestCase):
            @unittest.skip('declared optional case')
            def test_skip(self):
                self.fail('not executed')
            @unittest.expectedFailure
            def test_expected_failure(self):
                self.fail('known failure')
            @unittest.expectedFailure
            def test_unexpected_success(self):
                pass
        suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(Fixture)])
        names = list(flatten(suite))
        result = run_cases(Fixture)
        self.assertFalse(result.wasSuccessful())
        self.assertEqual(names, [r['name'] for r in result.records])
        self.assertEqual(result.testsRun, 3)
        self.assertEqual({r['status'] for r in result.records}, {'skipped', 'expected_failure', 'unexpected_success'})


class TestPytestCapture(unittest.TestCase):
    def recorder(self):
        result = Capture()
        result.pytest_collection_finish(SimpleNamespace(items=[SimpleNamespace(nodeid='tests/test_x.py::test_x')]))
        return result

    def report(self, result, phase, outcome):
        result.pytest_runtest_logreport(SimpleNamespace(nodeid='tests/test_x.py::test_x', when=phase,
            outcome=outcome, failed=outcome=='failed', skipped=outcome=='skipped', passed=outcome=='passed',
            longrepr='controlled fixture'))

    def test_teardown_pass_does_not_erase_failed_repair(self):
        result = self.recorder()
        for phase, outcome in [('setup','passed'),('call','failed'),('teardown','passed')]:
            self.report(result, phase, outcome)
        self.assertEqual(result.cases['tests/test_x.py::test_x']['status'], 'failure')

    def test_setup_and_teardown_errors_are_not_behavioral_failures(self):
        for phases in [[('setup','failed'),('teardown','passed')],
                       [('setup','passed'),('call','passed'),('teardown','failed')]]:
            result = self.recorder()
            for phase, outcome in phases:
                self.report(result, phase, outcome)
            self.assertEqual(result.cases['tests/test_x.py::test_x']['status'], 'error')

    def test_unexecuted_case_remains_unknown(self):
        result = self.recorder()
        self.report(result, 'setup', 'passed')
        self.assertEqual(result.cases['tests/test_x.py::test_x']['status'], 'unknown')


class TestIndependentCaseNames(unittest.TestCase):
    def test_ipv6_parameter_is_not_a_class_path(self):
        self.assertEqual(junit_key('tests/test_urlutils.py::test_regex[https://[::1]:80/]'),
                         ('tests.test_urlutils', 'test_regex[https://[::1]:80/]'))

    def test_class_path_and_source_doctest_are_distinct(self):
        self.assertEqual(junit_key('tests/test_x.py::TestCache::test_x[one::two]'),
                         ('tests.test_x.TestCache', 'test_x[one::two]'))
        self.assertEqual(junit_key('src/humanize/time.py::humanize.time.precisedelta'),
                         ('src.humanize.time', 'humanize.time.precisedelta'))


class TestOriginalAssertions(unittest.TestCase):
    def test_changed_expected_value_is_rejected(self):
        old = ast.parse('assert render("input") == "original"')
        new = ast.parse('assert render("input") == "replacement"')
        self.assertFalse(insertion_preserves(old, new))

    def test_added_parameter_does_not_delete_original(self):
        old = ast.parse('cases = [(1, "one"), (2, "two")]')
        added = ast.parse('cases = [(0, "zero"), (1, "one"), (2, "two")]')
        replaced = ast.parse('cases = [(0, "zero"), (2, "two")]')
        self.assertTrue(insertion_preserves(old, added))
        self.assertFalse(insertion_preserves(old, replaced))

    def test_repeated_original_assertions_remain_distinct(self):
        old = ast.parse('assert valid()\nassert valid()')
        deleted = ast.parse('assert valid()')
        self.assertFalse(insertion_preserves(old, deleted))

"""Independent failures that a positive pytest exit code alone cannot exclude."""
import unittest
from scripts.inspect_native_tool_transfer import case_coverage, helper_diagnostics


def case(name, status='passed'):
    return {'name': name, 'status': status}


class InspectionTests(unittest.TestCase):
    def test_replacing_a_required_execution_with_skip_is_visible(self):
        observed = case_coverage([case('a'), case('b'), case('c', 'skipped')],
                                 [case('a'), case('b', 'skipped'), case('c', 'skipped')])
        self.assertFalse(observed['reference_coverage_preserved'])
        self.assertEqual(observed['previously_passing_cases_not_executed'], {'b': 1})

    def test_equal_case_counts_cannot_hide_missing_ids_or_duplicates(self):
        observed = case_coverage([case('a'), case('a'), case('b')], [case('a'), case('b'), case('b')])
        self.assertFalse(observed['reference_coverage_preserved'])
        self.assertEqual(observed['missing_case_multiplicities'], {'a': 1})
        self.assertEqual(observed['extra_case_multiplicities'], {'b': 1})

    def test_execution_coverage_is_distinct_from_a_correct_repair(self):
        observed = case_coverage([case('a'), case('b', 'skipped')], [case('b', 'skipped'), case('a', 'failure')])
        self.assertTrue(observed['reference_coverage_preserved'])

    def test_nonusers_and_uncaptured_first_use_remain_distinct(self):
        self.assertEqual(helper_diagnostics([], [])['helper_calls'], 0)
        calls = [{'command': 'read', 'response_sha256': 'not-captured', 'view': 'explicit_support_disabled'}]
        result = helper_diagnostics(calls, [])
        self.assertEqual(result['helper_calls'], 1)
        self.assertIsNone(result['first_receipt_matching_command_start_ordinal'])
        self.assertEqual(result['explicit_support_disabled_reads'], 1)


if __name__ == '__main__':
    unittest.main()

import unittest
from .stopped import partition


class StoppedAllocationTests(unittest.TestCase):
    def setUp(self):
        self.schedule = [{'id': str(i), 'task_id': 'fixture', 'arm': 'native', 'repeat': 1}
                         for i in range(3)]
        self.results = {'0': {'known_completion': True, 'usage': {'total_tokens': 10}},
                        '1': {'known_completion': False, 'timed_out': True, 'usage': None}}

    def test_timeout_and_unadmitted_remain_distinct_from_completed_observations(self):
        rows = partition(self.schedule, {'0', '1'}, self.results)
        self.assertEqual([r['disposition'] for r in rows],
                         ['known_completion', 'timeout_without_terminal_usage', 'not_admitted_after_stop'])
        self.assertEqual(len(rows), len(self.schedule))

    def test_unreconciled_admission_is_not_silently_dropped(self):
        with self.assertRaises(ValueError):
            partition(self.schedule, {'0', '1', '2'}, self.results)

    def test_results_outside_the_frozen_admissions_are_rejected(self):
        for admitted in ({'0'}, {'0', '1', 'extra'}):
            with self.subTest(admitted=admitted), self.assertRaises(ValueError):
                partition(self.schedule, admitted, self.results)

    def test_claimed_completion_without_usage_cannot_be_closed_as_a_known_result(self):
        self.results['0']['usage'] = None
        with self.assertRaises(ValueError):
            partition(self.schedule, {'0', '1'}, self.results)


if __name__ == '__main__':
    unittest.main()

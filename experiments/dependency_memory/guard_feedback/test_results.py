import unittest
from .common import OUT,read
from .verify import verify


class RecordedReviewTests(unittest.TestCase):
    def test_recorded_sessions_meet_information_contract_and_private_splits(self):
        summary=verify()
        self.assertEqual((summary['reviews'],summary['distinct_inputs']),(6,474))
        self.assertEqual(len(read(OUT/'allocations/final.json')['schedule']),3*46)
        self.assertEqual(summary['observed_threads'],read(OUT/'results.json')['cost']['all']['distinct_threads'])

    def test_declining_to_edit_a_clean_proposal_reconciles_paired_outcomes(self):
        data=read(OUT/'routing.json')
        for arm in data.values():
            self.assertEqual(arm['pairs'],arm['skip']+arm['calls_retained'])
            self.assertEqual(arm['selective_complete']-arm['all_final_complete'],
                             arm['regressions_avoided']-arm['fixes_forgone'])

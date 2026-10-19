from contextlib import redirect_stdout
from io import StringIO
from collections import Counter
from itertools import combinations_with_replacement
from pathlib import Path
import tempfile
import unittest

from . import frame_probe as probe, tasks
from ..inspectable_repair import runner, math_tasks
from ..rollback_pilot.records import wire, strict_loads


class FrameProbeTests(unittest.TestCase):
    def test_wrong_object_counts_and_minimal_record_intervention(self):
        cohort,_=probe.generate(set())
        self.assertEqual(len(cohort),48)
        for position in range(4):
            self.assertEqual(Counter(t['arm_order'][position] for t in cohort),{a:12 for a in probe.ARMS})
        for t in cohort:
            d=t['data'];n,m,r=d['n'],d['modulus'],d['residue']
            explicit=sum((sum(s)+6)%m==r for s in combinations_with_replacement(range(1,n-2),4))
            self.assertEqual(explicit,probe.weak_dp(n,4,m,r))
            self.assertNotEqual(str(explicit),tasks.independent(t['prompt'])[0])
            good,bad=[strict_loads(probe.render(t,a)) for a in ('correct_frame','wrong_frame')]
            good_record=good.pop('failed_attempt');bad_record=bad.pop('failed_attempt')
            self.assertEqual(good,bad)
            self.assertEqual(good_record['answer'],bad_record['answer'])
            self.assertEqual(good_record['explanation'].replace(' < y',' <= y').replace('distinct','repeated'),bad_record['explanation'])
        self.assertFalse({t['prompt'] for t in cohort}&{t['prompt'] for t in probe.generate({t['prompt'] for t in cohort})[0]})

    def test_all_192_durable_fixture_dispositions_and_no_restart(self):
        with tempfile.TemporaryDirectory(dir=runner.ROOT/'tmp') as temp:
            folder=Path(temp)/'frame-fixture'
            m=probe.prepare(folder,fixture=True)
            lookup={t['prompt']:t for t in m['tasks']}
            class Fake:
                def generate(self,request):
                    body=strict_loads(request);t=lookup[body['task']]
                    explanation=body['failed_attempt']['explanation'] or ''
                    answer=t['authored_wrong_answer'] if 'repeated transformed' in explanation else math_tasks.oracle(t)[0]
                    return {'text':wire({'answer':answer,'explanation':'Synthetic software fixture.'}),'metadata':{},'usage':{}}
            with redirect_stdout(StringIO()):result=probe.run(folder,Fake())
            self.assertEqual(result['admissions'],192)
            self.assertEqual(result['known_calls'],192)
            self.assertEqual(result['arms']['correct_frame']['correct'],48)
            self.assertEqual(result['arms']['wrong_frame']['correct'],0)
            self.assertTrue(result['primary']['candidate_effect'])
            self.assertEqual(probe.verify(folder)['received_regraded'],192)
            self.assertFalse((folder/'progress.json').exists())
            with self.assertRaises(ValueError):probe.run(folder,Fake())


if __name__=='__main__':unittest.main()

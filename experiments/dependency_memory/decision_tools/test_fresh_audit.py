"""Check that independent accounting rejects corrupted evidence and resumes safely."""
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest

from . import fresh_audit as audit


class FreshAuditTests(unittest.TestCase):
    def usage(self, **changes):
        return {'type':'turn.completed','usage':{
            'input_tokens':10,'cached_input_tokens':8,'output_tokens':3,**changes}}

    def test_missing_completion_or_counter_is_unknown_not_zero(self):
        self.assertIsNone(audit.independent_usage([{'type':'turn.started'}]))
        event=self.usage();del event['usage']['cached_input_tokens']
        self.assertIsNone(audit.independent_usage([event]))

    def test_cache_and_reasoning_counters_are_not_double_counted(self):
        result=audit.independent_usage([self.usage(reasoning_output_tokens=2),self.usage()])
        self.assertEqual(result['total_tokens'],26)
        self.assertEqual(result['uncached_input_plus_output'],10)
        self.assertEqual(result['reasoning_output_tokens'],2)

    def test_invalid_individual_counters_cannot_cancel_in_aggregate(self):
        for bad in ({'input_tokens':-1},{'output_tokens':True},
                    {'cached_input_tokens':11},{'reasoning_output_tokens':-1}):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                audit.independent_usage([self.usage(**bad),self.usage(input_tokens=100)])

    def packet(self):
        source=b'first\r\nsecond\nthird\n'
        return {'budget_bytes':4096,'snapshot_sha256':'snapshot',
                'items':[{'path':'source.py','source_sha256':hashlib.sha256(source).hexdigest(),
                          'start_line':2,'end_line':2,'text':'second\n'}]}, {'source.py':source}

    def receipt(self, packet):
        raw=audit.exposure.bundle.nav.encode(packet)
        return {'response_sha256':hashlib.sha256(raw).hexdigest(),'response_bytes':len(raw),
                'snapshot_sha256':'snapshot'}

    def test_exact_source_uses_raw_line_endings_and_rejects_rewritten_text(self):
        packet,sources=self.packet()
        audit.verify_packet(packet,self.receipt(packet),sources)
        packet['items'][0].update(start_line=1,end_line=1,text='first\n')
        with self.assertRaisesRegex(ValueError,'literal'):
            audit.verify_packet(packet,self.receipt(packet),sources)

    def test_packet_hash_budget_snapshot_source_hash_and_range_are_checked(self):
        original,sources=self.packet()
        bad=copy.deepcopy(original);bad['items'][0]['text']='rewritten'
        with self.assertRaisesRegex(ValueError,'receipt'):
            audit.verify_packet(bad,self.receipt(original),sources)
        for target,change,match in (
            ('packet',{'budget_bytes':1},'byte'),
            ('packet',{'snapshot_sha256':'other'},'snapshot'),
            ('item',{'source_sha256':'other'},'source hash'),
            ('item',{'start_line':0},'range')):
            packet=copy.deepcopy(original)
            (packet if target=='packet' else packet['items'][0]).update(change)
            with self.subTest(change=change),self.assertRaisesRegex(ValueError,match):
                audit.verify_packet(packet,self.receipt(packet),sources)

    def test_replay_resume_preserves_receipts_and_rejects_changed_outcomes(self):
        parent=audit.ROOT/'tmp';parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='fresh-audit-',dir=parent) as temporary:
            path=Path(temporary)/'receipt.json'
            entry={'id':'case','matched':False,'replay_grade_sha256':'old'}
            audit.retain_replay_receipt(path,entry);raw=path.read_bytes()
            audit.retain_replay_receipt(path,entry)
            self.assertEqual(path.read_bytes(),raw)
            with self.assertRaisesRegex(ValueError,'differs'):
                audit.retain_replay_receipt(path,{**entry,'matched':True})
            self.assertEqual(path.read_bytes(),raw)


if __name__=='__main__':
    unittest.main()

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import tempfile
import threading
import unittest

from . import continuation,study,tasks
from ..inspectable_repair import runner,client
from ..rollback_pilot.records import wire,strict_loads


class ContinuationTests(unittest.TestCase):
    def test_only_declared_collection_gaps_can_continue(self):
        c={'status':'unknown','error':{'error_type':'ProtocolError','reason_code':'appserver_timeout','observation':{'item_counts':{'userMessage':2,'reasoning':12},'server_error_codes':[]}}}
        self.assertTrue(continuation.gap_allowed(c))
        for change in ({'reason_code':'quota_exhausted'},
                       {'error_type':'ValueError'},
                       {'observation':{'item_counts':{'toolCall':1}}},
                       {'observation':{'item_counts':{'reasoning':1},'server_error_codes':[-1]}}):
            self.assertFalse(continuation.gap_allowed({**c,'error':{**c['error'],**change}}))

    def test_pending_plan_preserves_unknowns_and_within_task_order(self):
        m={'tasks':[{'id':'untouched'},{'id':'partial'},{'id':'done'}],
           'schedule':{i:['keep','answer_only','remove'] for i in ('untouched','partial','done')}}
        prior={'partial--keep':{'status':'unknown'},**{'done--'+a:{} for a in ('keep','answer_only','remove')}}
        order,schedule=continuation.pending_plan(m,prior)
        self.assertEqual(order,['partial','untouched'])
        self.assertEqual(schedule['partial'],['answer_only','remove'])
        self.assertNotIn('done',schedule)

    def test_completed_fixture_never_resends_and_preserves_independent_parent_evidence(self):
        with tempfile.TemporaryDirectory(dir=runner.ROOT/'tmp') as temp:
            base=Path(temp);first,repairs,resume=[base/n for n in ('initials','stopped','continuation')]
            m=study.prepare_initials(first,fixture=True);wrong={t['id'] for t in m['tasks'][:2]}
            lookup={t['prompt']:t for t in m['tasks']};target=m['tasks'][0]['id']
            class Initial:
                def generate(self,text):
                    t=lookup[strict_loads(text)['task']];answer=tasks.oracle(t)[0]
                    explanation='Set y_i=x_i-(i-1). Count multisets.' if t['id']==target else 'Synthetic fixture arithmetic.'
                    return {'text':wire({'answer':str(int(answer)+1) if t['id'] in wrong else answer,'explanation':explanation}),'metadata':{},'usage':{}}
            with redirect_stdout(StringIO()):study.run(first,Initial())
            study.prepare_repairs(repairs,first,fixture=True)
            class Stopped:
                def generate(self,text):
                    t=lookup[strict_loads(text)['task']]
                    if t['id']==target:raise client.ProtocolError(wire({'reason_code':'appserver_timeout','observation':{'item_counts':{'reasoning':1},'server_error_codes':[]}}))
                    return {'text':wire({'answer':tasks.oracle(t)[0],'explanation':'Synthetic reply.'}),'metadata':{},'usage':{}}
            with redirect_stdout(StringIO()):stopped=study.run(repairs,Stopped())
            self.assertEqual(stopped['admissions'],2);self.assertEqual(stopped['unknown_calls'],1)
            parent_bytes={p:p.read_bytes() for p in (repairs/'calls').glob('*.json')}
            cm=continuation.prepare(resume,repairs,fixture=True)
            self.assertEqual(cm['max_calls'],5);self.assertEqual(cm['original_max_calls'],7)
            lock=threading.Lock();seen=[]
            class Remaining:
                def generate(self,text):
                    b=strict_loads(text);t=lookup[b['task']]
                    self_outer.assertIn('failed_attempt',b)
                    with lock:
                        seen.append(text);is_first=len(seen)==1
                    if is_first:raise client.ProtocolError(wire({'reason_code':'appserver_timeout','observation':{'item_counts':{'reasoning':1},'server_error_codes':[]}}))
                    return {'text':wire({'answer':tasks.oracle(t)[0],'explanation':'Synthetic correction.'}),'metadata':{},'usage':{}}
            self_outer=self
            with redirect_stdout(StringIO()):out=continuation.run(resume,Remaining())
            self.assertEqual(out['admissions'],7);self.assertEqual(out['known_calls'],5);self.assertEqual(out['unknown_calls'],2)
            old,new=runner.receipts(repairs),runner.receipts(resume)
            self.assertFalse(set(old)&set(new));self.assertEqual(len(old)+len(new),7)
            self.assertTrue(continuation.verify(resume)['passed'])
            self.assertTrue(all(p.read_bytes()==value for p,value in parent_bytes.items()))
            with self.assertRaises(ValueError):continuation.run(resume,Remaining())
            with self.assertRaises(ValueError):continuation.prepare(base/'again',resume,fixture=True)
            path=next(iter(parent_bytes));path.write_bytes(parent_bytes[path]+b' ')
            with self.assertRaises(ValueError):continuation.verify(resume)

    def test_screen_false_positive_examples_have_independent_mathematical_witnesses(self):
        y=(1,2,4);offsets=tuple(value-index for index,value in enumerate(y,1))
        self.assertTrue(all(a<b for a,b in zip(y,y[1:])))
        self.assertTrue(all(a<=b for a,b in zip(offsets,offsets[1:])))
        self.assertFalse(all(a<b for a,b in zip(offsets,offsets[1:])))
        residues=[i%9 for i in range(1,12)]
        self.assertEqual(len(residues),11);self.assertEqual(len(set(residues)),9)
        self.assertEqual(residues.count(1),2);self.assertEqual(residues.count(2),2)


if __name__=='__main__':unittest.main()

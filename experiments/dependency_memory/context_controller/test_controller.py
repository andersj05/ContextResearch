"""Information-preservation and cost-policy checks on authored source."""
import copy
from pathlib import Path
import tempfile
import unittest
from . import controller as c


class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def make(self, text):
        (self.root/'logic.py').write_text(text, encoding='utf-8')
        return c.nav.Index(self.root)

    def test_reader_is_existing_reader(self):
        index = self.make('def helper():\n return 2\ndef entry():\n return helper()\n')
        got, _ = c.select(index, ['entry'], mode='reader')
        expected = c.nav.bounded(index.context(['entry'],depth=1,limit=12),12000)
        self.assertEqual(got, expected)

    def test_cheap_direct_support_is_batched(self):
        index = self.make('def helper():\n return 2\ndef entry():\n return helper()\n')
        packet, audit = c.select(index,['entry'])
        self.assertEqual(audit['view'],'batch')
        self.assertTrue(any('return 2' in x['text'] for x in packet['items']))

    def test_large_conditional_support_is_deferred(self):
        body=''.join(' value += '+str(i)+'\n' for i in range(80))
        index=self.make('def expensive():\n value=0\n'+body+' return value\ndef entry(flag):\n if flag:\n  return expensive()\n return 1\n')
        packet, audit=c.select(index,['entry'],overhead=0)
        self.assertEqual(audit['view'],'narrow')
        self.assertEqual(len(audit['deferred_support']),1)
        self.assertIn('if flag',packet['items'][0]['text'])

    def test_overhead_can_change_choice(self):
        index=self.make('def helper():\n return 2\ndef entry(flag):\n if flag:\n  return helper()\n return 1\n')
        _,low=c.select(index,['entry'],overhead=0)
        _,high=c.select(index,['entry'],overhead=100000)
        self.assertEqual(low['view'],'narrow')
        self.assertEqual(high['view'],'batch')

    def test_explicit_roots_are_kept(self):
        index=self.make('def left():\n return 1\ndef right():\n return 2\n')
        packet,audit=c.select(index,['left','right'])
        self.assertEqual({x['id'] for x in packet['items'] if x['role']=='requested'},set(audit['roots']))

    def test_class_body_does_not_repeat_member(self):
        index=self.make('class Box:\n def method(self):\n  return self.helper()\n def helper(self):\n  return 2\n')
        _,audit=c.select(index,['Box'])
        self.assertEqual(audit['candidates'],[])

    def test_changed_source_is_observed(self):
        first=self.make('def entry():\n return 1\n')
        a,_=c.select(first,['entry'])
        second=self.make('def entry():\n return 2\n')
        b,_=c.select(second,['entry'])
        self.assertNotEqual(a['snapshot_sha256'],b['snapshot_sha256'])
        self.assertIn('return 2',b['items'][0]['text'])

    def test_unicode_budget_and_continuation(self):
        index=self.make('def entry():\n'+''.join(' x = "'+('é'*15)+'"\n' for _ in range(100))+' return x\n')
        first,_=c.select(index,['entry'],max_bytes=3000)
        self.assertLessEqual(len(c.nav.encode(first)),3000)
        self.assertEqual(first['response_bytes'],len(c.nav.encode(first)))
        item=first['items'][0]
        self.assertIsNotNone(item['next_start_line'])
        nxt,_=c.select(index,['entry'],max_bytes=3000,start_line=item['next_start_line'])
        self.assertEqual(nxt['items'][0]['start_line'],item['next_start_line'])

    def test_no_source_execution(self):
        index=self.make('raise RuntimeError("must not execute")\ndef entry():\n return 1\n')
        packet,_=c.select(index,['entry'])
        self.assertIn('return 1',packet['items'][0]['text'])

    def test_batch_and_adaptive_share_pool(self):
        index=self.make('def h():\n return 1\ndef entry(x):\n if x:\n  return h()\n return 0\n')
        _,a=c.select(index,['entry'],mode='adaptive')
        _,b=c.select(index,['entry'],mode='batch')
        self.assertEqual(a['candidates'],b['candidates'])
        self.assertEqual(len(b['included_support']),1)

    def test_index_not_mutated(self):
        index=self.make('def h():\n return 1\ndef entry():\n return h()\n')
        original=copy.deepcopy(index.context(['entry']))
        c.select(index,['entry'])
        self.assertEqual(original,index.context(['entry']))

    def test_uncertain_dispatch_remains_visible(self):
        index=self.make('def entry(obj):\n return obj.unknown()\n')
        packet,_=c.select(index,['entry'])
        self.assertTrue(packet['unresolved_calls'])


if __name__=='__main__':
    unittest.main()

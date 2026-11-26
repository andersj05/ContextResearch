import unittest

from .analysis import decisions, score
from .common import OUT, cases, read
from .design import feedback
from .referee import failed, unpack


class GuardFeedbackTests(unittest.TestCase):
    def test_count_preservation_and_private_score_are_distinct(self):
        a,b={'a','b'},{'b','c'}
        self.assertEqual(decisions(a,b,True),{'counts':True,'strict':False,'preservation':False})
        self.assertEqual(decisions(set(),b,False),dict.fromkeys(('counts','strict','preservation'),False))
        s={'panel':['v'],'private':['p'],'challenge':['c'],'training':['m','extra']}
        self.assertTrue(score({'extra'},s,'m')['joint_pass'])
        self.assertFalse(score({'v'},s,'m')['joint_pass'])
        self.assertFalse(score({'c'},s,'m')['private_pass'])

    def test_patch_preserves_unedited_code_and_replaces_decorator(self):
        src='X = 2\n@staticmethod\ndef first(x):\n    return x\n\ndef second(x):\n    return 0\n'
        patch='PATCH\ndef second(x):\n    return 2*x\n\ndef first(x):\n    return x+1'
        new,kind=unpack(patch,src,src)
        self.assertEqual(kind,'patch')
        self.assertEqual(new,'X = 2\ndef first(x):\n    return x+1\n\ndef second(x):\n    return 2*x\n')
        self.assertRaises(ValueError,unpack,'PATCH\ndef other(): pass',src,src)

    def test_feedback_has_no_identity_content_without_a_real_transition(self):
        c={'repo':'a/b','slug':'b','target_name':'go','prompt_context':'brief','starter':'def go(x): return x\n','probes':[]}
        ref={'splits':{'panel':['r','q']}}
        mem={'text':'the common memory'}
        row={'old':['r'],'new':['r'],'gained':[],'lost':[],'memory_ok':True}
        texts=[feedback(c,ref,mem,row,c['starter'],arm) for arm in ('counts','change-counts','changed-inputs')]
        self.assertEqual(texts[1],texts[2])
        self.assertNotEqual(texts[0],texts[1])

    def test_outcome_comparison_distinguishes_boolean_and_integer(self):
        self.assertEqual(failed({'a':{'return':True}},{'a':{'return':1}}),{'a'})

    def test_frozen_inputs_partition_and_never_disclose_reserved_family(self):
        refs=read(OUT/'references.json.gz')
        cs=cases()
        self.assertEqual(len(cs),6)
        for slug,r in refs.items():
            expected={p['id'] for p in cs[slug]['probes']}
            split=r['splits']
            self.assertEqual(set.union(*(set(v) for v in split.values())),expected)
            self.assertEqual(sum(map(len,split.values())),len(expected))
            self.assertEqual(set(split['challenge']),{p['id'] for p in cs[slug]['probes'] if p['family']==r['reserved_family']})
            for v in ('training','panel','private'):
                self.assertTrue(set(split[v])&set(r['historical_errors']))
                self.assertTrue(set(split[v])-set(r['historical_errors']))

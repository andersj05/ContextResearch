import ast
import unittest
from . import selector


class LiteralSelectionTests(unittest.TestCase):
    def test_augmented_assignment_deletion_and_coassignment_keep_initial_state(self):
        for source in ('A=1\nA+=2\ndef root():\n    return 0\n','A=1\ndel A\ndef root():\n    return 0\n','A=B=1\ndef root():\n    return 0\n'):
            out=selector.select(selector.index(source),source,['root'])
            self.assertIn(source.splitlines()[0],out['text'])

    def test_function_and_literal_binding_name_collision_falls_back(self):
        source='A=1\ndef A():\n    return 0\ndef root():\n    return A()\n'
        out=selector.select(selector.index(source),source,['root'])
        self.assertEqual(out['text'],source);self.assertTrue(out['fallback_reason'])

    def test_unused_literal_constants_drop_but_required_helper_constants_stay(self):
        source='import json\nA={"x":[1,2]}\nUNUSED="large unrelated instructions"\ndef helper():\n    return A["x"]\ndef root():\n    return helper()\ndef other():\n    return UNUSED\n'
        out=selector.select(selector.index(source),source,['root'])
        self.assertNotIn('UNUSED',out['text']);self.assertIn('A={',out['text']);self.assertIn('def helper',out['text']);self.assertIn('import json',out['text'])
        self.assertEqual(out['selected_literal_bindings'],['A']);self.assertEqual(out['omitted_literal_bindings'],['UNUSED'])
        ast.parse(out['text'])

    def test_retained_initializers_pull_in_their_literal_and_function_dependencies(self):
        source='CONFIG={"v":7}\nUNUSED=[99]\ndef setup():\n    return CONFIG\nSTATE=setup()\ndef root():\n    return 1\n'
        out=selector.select(selector.index(source),source,['root'])
        for text in ('CONFIG=','def setup','STATE=setup()'):self.assertIn(text,out['text'])
        self.assertNotIn('UNUSED=',out['text'])

    def test_only_literal_uppercase_assignments_are_optional(self):
        source='plain=7\nANNOTATED: int=3\nMUTABLE=list()\nA=1+2\nLITERAL=[1,2]\ndef root():\n    return 0\n'
        out=selector.select(selector.index(source),source,['root'])
        for text in ('plain=7','ANNOTATED: int=3','MUTABLE=list()','A=1+2'):self.assertIn(text,out['text'])
        self.assertNotIn('LITERAL=',out['text'])

    def test_dynamic_lookup_revision_change_and_duplicate_constants_fall_back(self):
        for source in ('A=7\ndef root():\n    return globals()["A"]\n','A=1\nA=2\ndef root():\n    return A\n'):
            out=selector.select(selector.index(source),source,['root']);self.assertEqual(out['text'],source);self.assertTrue(out['fallback_reason'])
        source='A=1\ndef root():\n    return A\n';saved=selector.index(source)
        current=source+'\nOTHER=3\n';self.assertEqual(selector.select(saved,current,['root'])['text'],current)

    def test_unknown_roots_and_side_effecting_global_lookup_remain_full_source(self):
        source='A=1\ndef root():\n    return A\n'
        self.assertEqual(selector.select(selector.index(source),source,['missing'])['text'],source)
        source='A=globals()\ndef root():\n    return A\n'
        self.assertEqual(selector.select(selector.index(source),source,['root'])['text'],source)


if __name__=='__main__':unittest.main()

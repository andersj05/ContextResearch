"""Check treatment separation rather than expected repair outcomes."""
import contextlib
import io
import sys
import types
import unittest
from unittest.mock import patch
from . import entry, interface


class InterfaceTests(unittest.TestCase):
    def test_helper_instructions_are_identical_and_optional(self):
        outputs = [interface.prompt({'prompt': 'Preserve both invariants.'}, 'runtime/python.exe', arm)
                   for arm in ('reader', 'cost', 'bundle')]
        self.assertEqual(len(set(outputs)), 1)
        self.assertIn('No helper call is required.', outputs[0])
        self.assertNotIn('BEFORE', outputs[0])

    def test_native_keeps_task_and_test_access_without_announcing_navigation(self):
        text = interface.prompt({'prompt': 'A unique repair contract.'}, 'python.exe', 'native')
        self.assertIn('A unique repair contract.', text)
        self.assertIn('.context-tool/test.py', text)
        self.assertNotIn('reader.py', text)
        self.assertNotIn('--detail', text)

    def test_argparse_policy_abbreviations_and_assignments_are_rejected(self):
        called = []
        engine = types.SimpleNamespace(main=lambda argv: called.append(argv) or 0)
        with patch.dict(sys.modules, {'engine': engine}), contextlib.redirect_stdout(io.StringIO()):
            for spelling in ('--mode', '--mod', '--mo', '--m', '--mode=bundle', '--mo=reader'):
                self.assertEqual(entry.main(['read', 'id', spelling]), 2)
        self.assertEqual(called, [])

    def test_source_and_budget_choices_reach_unchanged_engine(self):
        called = []
        engine = types.SimpleNamespace(main=lambda argv: called.append(argv) or 7)
        arguments = ['read', 'module:Class.method', '--max-bytes', '8192', '--support', 'none', '--detail', 'full']
        with patch.dict(sys.modules, {'engine': engine}):
            self.assertEqual(entry.main(arguments), 7)
        self.assertEqual(called, [arguments])

    def test_unknown_arm_fails(self):
        with self.assertRaises(ValueError):
            interface.prompt({'prompt': 'x'}, 'python.exe', 'forced')


if __name__ == '__main__':
    unittest.main()

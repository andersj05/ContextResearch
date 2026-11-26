import unittest
from .amended import observations
from .common import WORK


class CompatibilityTests(unittest.TestCase):
    def test_importing_callable_ignores_command_line_wrapper(self):
        case=dict(slug='test-cli',adapter='def observe(m,args): return m.f(args)',probes=[dict(id='a',args=3)])
        src=("import json\nimport sys\ndef f(x): return x+1\n"
             "if __name__ == '__main__': print(json.load(sys.stdin))\n")
        WORK.mkdir(parents=True,exist_ok=True)
        self.assertEqual(observations(case,src,refresh=True)['values'],{'a':{'return':4}})

    def test_display_streams_use_in_memory_objects(self):
        case=dict(slug='test-stream',adapter='def observe(m,args): return m.current()',probes=[dict(id='empty',args=None)])
        src="import sys\ndef current(): return [sys.stdin.read(),hasattr(sys,'modules')]\n"
        self.assertEqual(observations(case,src,refresh=True)['values'],{'empty':{'return':['',False]}})

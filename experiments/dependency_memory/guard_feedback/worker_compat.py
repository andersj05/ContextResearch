"""Run the original pure evaluator with JSON and an in-memory replacement for sys."""
import builtins
import io
import json
import os
import sys
import types

# -I excludes the project and script directories. Load only the sibling frozen engine.
from importlib.util import module_from_spec, spec_from_file_location
spec=spec_from_file_location('guard_original',os.path.join(os.path.dirname(__file__),'worker.py'))
engine=module_from_spec(spec)
spec.loader.exec_module(engine)
engine.IMPORTS.update({'sys','json'})
original_module=types.ModuleType


def module(name):
    mod=original_module(name)
    display=types.SimpleNamespace(stdin=io.StringIO(),stdout=io.StringIO(),stderr=io.StringIO(),
                                  maxsize=sys.maxsize,version_info=sys.version_info)
    def local_import(name,globals=None,locals=None,fromlist=(),level=0):
        if name=='sys':
            return display
        return builtins.__import__(name,globals,locals,fromlist,level)
    mod.__dict__['__builtins__']={**vars(builtins),'__import__':local_import}
    return mod


if __name__=='__main__':
    engine.types=types.SimpleNamespace(ModuleType=module)
    print(json.dumps(engine.evaluate(json.load(sys.stdin)),ensure_ascii=True,allow_nan=False))

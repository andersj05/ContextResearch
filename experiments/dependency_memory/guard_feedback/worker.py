"""Standalone isolated-interpreter worker for small, in-memory Python transformations."""
import ast
import contextlib
import copy
import io
import json
import sys
import types

# Pure utilities used by the frozen sources or plausible equivalent implementations.
IMPORTS = set('abc __future__ array base64 bisect builtins_compat calendar collections copy dataclasses decimal difflib enum fractions functools heapq html inspect_stub itertools keyword math numbers operator pprint re reprlib statistics string struct textwrap types typing unicodedata warnings weakref'.split())
BANNED = {'open', 'exec', 'eval', 'compile', 'input', '__import__', 'breakpoint', 'globals', 'locals', 'vars', 'help'}


def inspect_code(source):
    tree = ast.parse(source)
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import,ast.ImportFrom)):
            names = [a.name for a in n.names] if isinstance(n,ast.Import) else [n.module or '']
            if any(x.split('.')[0] not in IMPORTS for x in names) or getattr(n,'level',0):
                raise ValueError('unsupported import: '+str(names))
        if isinstance(n,ast.Name) and n.id in BANNED:
            raise ValueError('unsupported operation: '+n.id)
        if isinstance(n,ast.Attribute) and n.attr in {'__globals__','__builtins__','__subclasses__','__code__','__loader__','__spec__','gi_frame','f_globals','sys','os','system','popen'}:
            raise ValueError('unsupported attribute: '+n.attr)
    return compile(tree,'<reviewed-module>','exec')


def evaluate(request):
    observed = []
    try:
        code = inspect_code(request['source'])
        ns = {}
        exec(compile(request['adapter'],'<fixed-constructor>','exec'),ns)
        for probe in request['probes']:
            mod = types.ModuleType('reviewed_subject')
            sys.modules[mod.__name__] = mod
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    exec(code,mod.__dict__)
                    value = ns['observe'](mod,copy.deepcopy(probe['args']))
                    raw = json.dumps(value,sort_keys=True,allow_nan=False,ensure_ascii=True)
                if len(raw)>100000:
                    raise ValueError('oversize observation')
                observed.append({'return':json.loads(raw)})
            except Exception as exc:
                observed.append({'exception':type(exc).__name__})
    except (SyntaxError, ValueError, TypeError) as exc:
        return dict(error=f'{type(exc).__name__}: {exc}'[:300])
    return dict(observed=observed)


if __name__ == '__main__':
    print(json.dumps(evaluate(json.load(sys.stdin)),ensure_ascii=True,allow_nan=False))

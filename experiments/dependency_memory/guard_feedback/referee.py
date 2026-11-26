"""Evaluate distinct sources out of process; grade type-aware JSON outcomes."""
import ast
import json
import subprocess
import sys
import tempfile
from time import perf_counter
from .common import OUT, PACKAGE, WORK, literal, read, save, sha


def execute(case, source, probes):
    arg = dict(source=source, adapter=case['adapter'], probes=probes)
    start = perf_counter()
    try:
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            proc = subprocess.run([sys.executable,'-I','-B',str(PACKAGE/'worker.py')],cwd=tmp,
                                  input=literal(arg).encode(),capture_output=True,timeout=35)
        if proc.returncode:
            result = dict(error='Referee subprocess exited with '+str(proc.returncode))
        else:
            result = json.loads(proc.stdout)
    except (subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
        result = dict(error=type(exc).__name__)
    result['seconds'] = perf_counter()-start
    return result


def observations(case, source, probe_ids=None, refresh=False):
    probes = case['probes']
    if probe_ids is not None:
        probes = [p for p in probes if p['id'] in probe_ids]
    digest = sha(source.encode())
    sig = sha(literal([sha((PACKAGE/'worker.py').read_bytes()),case['adapter'],probes]).encode())
    path = WORK/'cache'/case['slug']/sig/(digest+'.json')
    if path.exists() and not refresh:
        return read(path)
    run = execute(case,source,probes)
    if 'observed' in run:
        run['values'] = dict(zip((p['id'] for p in probes),run.pop('observed'),strict=True))
    save(path,run)
    return run


def failed(values, expected):
    return {k for k in expected if k not in values or literal(values[k]) != literal(expected[k])}


def unpack(answer, base, starter):
    body = answer.strip()
    if body.startswith('~~~') or body.startswith(chr(96)*3):
        lines = body.splitlines()
        if len(lines)>2 and lines[-1].strip() in {'~~~',chr(96)*3}:
            body = '\n'.join(lines[1:-1]).strip()
    if body=='KEEP':
        return base, 'keep'
    if body=='RESTORE':
        return starter, 'restore'
    if body.startswith('MODULE\n'):
        body = body.partition('\n')[2]
    if not body.startswith('PATCH\n'):
        return body+'\n', 'module'
    src = body.partition('\n')[2]
    def bounds(node):
        return min([node.lineno,*(d.lineno for d in node.decorator_list)])-1,node.end_lineno
    types = (ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)
    original = {n.name:n for n in ast.parse(base).body if isinstance(n,types)}
    changes = ast.parse(src).body
    if not changes or any(not isinstance(n,types) or n.name not in original for n in changes):
        raise ValueError('PATCH must contain complete existing top-level definitions')
    if len({n.name for n in changes}) != len(changes):
        raise ValueError('Duplicate named replacement')
    old, new = base.splitlines(keepends=True), src.splitlines(keepends=True)
    for n in sorted(changes,key=lambda n:bounds(original[n.name])[0],reverse=True):
        start,end = bounds(original[n.name])
        a,b = bounds(n)
        old[start:end] = [''.join(new[a:b]).rstrip('\r\n')+'\n']
    return ''.join(old), 'patch'


def get_answer(ident, base, starter):
    path = OUT/'actors/episodes'/(ident+'.json')
    if not path.exists():
        return None,'unadmitted'
    rec = read(path)
    if rec['status']!='answered':
        return None,rec['status']
    try:
        return unpack(rec['answer'],base,starter)
    except (TypeError,ValueError,SyntaxError) as exc:
        return None,'invalid-patch: '+str(exc)[:140]

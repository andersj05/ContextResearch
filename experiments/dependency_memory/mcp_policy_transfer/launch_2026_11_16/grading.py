"""Independent production-only grading of binary-safe saved patches."""
import base64
import json
import os
from pathlib import Path
import subprocess
import time
from .environment import RUN,STAGING,save
from .tasks import task,materialize,OLD


def apply(identity, source, changes):
    root=task(identity)['source_root'];accepted=[]
    for change in changes:
        rel=Path(change['path'])
        if rel.is_absolute() or '..' in rel.parts:raise ValueError('Escaping patch path')
        if not rel.parts or rel.parts[0]!=root or 'tests' in rel.parts or rel.suffix in ('.mo','.pyc'):continue
        target=(source/rel).resolve()
        if not target.is_relative_to(source.resolve()):raise ValueError('Escaping production path')
        before=base64.b64decode(change['before_b64'],validate=True) if change['before_b64'] is not None else None
        if (target.read_bytes() if target.is_file() else None)!=before:raise ValueError('Patch before image differs: '+str(rel))
        if change['after_b64'] is None: target.unlink()
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(base64.b64decode(change['after_b64'],validate=True))
        accepted.append(rel.as_posix())
    return accepted


def grade(identity, episode, changes, repeat):
    source=materialize(identity,STAGING/'grading'/episode/repeat,'base')
    accepted=apply(identity,source,changes)
    output=RUN/'grading'/episode/repeat;output.mkdir(parents=True,exist_ok=False)
    cases_path=output/'cases.json';python=STAGING/'task-runtime-v2/Scripts/python.exe'
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONHASHSEED='0',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',PYTHONPATH='')
    started=time.perf_counter();timed_out=False
    result=subprocess.Popen([str(python),'-I',str(source/'.pilot/run_tests.py'),str(cases_path)],cwd=source,
        env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:stdout,stderr=result.communicate(timeout=900)
    except subprocess.TimeoutExpired:
        from .runner import terminate_tree
        timed_out=True;terminate_tree(result);stdout,stderr=result.communicate()
    (output/'stdout.txt').write_bytes(stdout);(output/'stderr.txt').write_bytes(stderr)
    if not cases_path.exists():
        report={'known':False,'passed':False,'accepted_paths':accepted,'cases':None,
            'exit_code':result.returncode,'timed_out':timed_out,'seconds':time.perf_counter()-started}
        save(output/'grade.json',report);return report
    observed=json.loads(cases_path.read_text(encoding='utf-8'))
    t=task(identity);expected=json.loads((OLD/'qualification'/(t['control_prefix']+'-base')/'cases.json').read_text(encoding='utf-8'))
    coverage=observed['collected']==expected['collected']
    expected_skips={r['name'] for r in expected['cases'] if r['status']=='skipped'}
    actual_skips={r['name'] for r in observed['cases'] if r['status']=='skipped'}
    report={'known':not timed_out and coverage and expected_skips==actual_skips,'passed':bool(not timed_out and result.returncode==0 and observed['success'] and coverage and expected_skips==actual_skips),
        'accepted_paths':accepted,'cases':[(r['name'],r['status']) for r in observed['cases']],'exit_code':result.returncode,
        'timed_out':timed_out,'seconds':time.perf_counter()-started}
    save(output/'grade.json',report);return report

"""Documented Windows test-wrapper correction; never repeats an admission.

The frozen controller, prompts, scoring, time limits and original harness stay
unchanged. Only the test entry point receives a multiprocessing main guard.
"""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.context_controller_v2 import harness
from experiments.dependency_memory.context_controller_v2.config import RUN,ACTORS,PYTHON,overrides
from experiments.dependency_memory.context_controller_v2.preflight import sandbox
from experiments.dependency_memory.codex_workflow.acquire import extract

DEST=RUN/'runtime_correction'
FIXTURE='''import multiprocessing as mp

def worker(queue):
    queue.put("spawned once")

def test_spawned_worker_can_finish():
    context=mp.get_context("spawn")
    queue=context.Queue()
    process=context.Process(target=worker,args=(queue,))
    process.start()
    process.join(8)
    alive=process.is_alive()
    if alive:
        process.terminate()
        process.join(5)
    assert not alive, "spawned worker did not finish"
    assert process.exitcode==0
    assert queue.get(timeout=2)=="spawned once"
'''


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(data):return hashlib.sha256(data).hexdigest()
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2);f.write('\n')


def guarded_wrapper():
    original=harness.TEST_WRAPPER
    start=original.index('import pytest\n')
    return original[:start]+"if __name__ == '__main__':\n"+''.join('    '+line for line in original[start:].splitlines(keepends=True))


def probe(name,guarded,real=False):
    destination=DEST/(name+'.json')
    if destination.exists():return read(destination)
    folder=ACTORS/('wrapper-diagnostic-'+name)
    if folder.exists():raise ValueError('Diagnostic workspace already exists; retain and inspect')
    if real:extract(RUN/'source_archives/new7.tar.gz',folder)
    else:
        (folder/'tests').mkdir(parents=True)
        (folder/'tests/test_spawn.py').write_text(FIXTURE,encoding='utf-8')
    original=harness.TEST_WRAPPER
    try:
        if guarded:harness.TEST_WRAPPER=guarded_wrapper()
        bindings=harness.install_tools(folder,'reader')
    finally:harness.TEST_WRAPPER=original
    boundary=sandbox(folder,'wrapper-'+name)
    target='tests/test_multiprocessing.py' if real else 'tests/test_spawn.py'
    command=[shutil.which('codex'),'--no-daemon']+overrides(folder)+[
        'sandbox','-P','controller-v2-eval','-C',str(folder),'--',str(PYTHON),
        '.context-tool/test.py',target,'-q']
    env=os.environ.copy();env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    process=subprocess.Popen(command,cwd=folder,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                             text=True,encoding='utf-8',errors='replace')
    timed_out=False
    try:stdout,stderr=process.communicate(timeout=180 if real else 45)
    except subprocess.TimeoutExpired:
        timed_out=True
        subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True)
        stdout,stderr=process.communicate(timeout=20)
    result=dict(kind='Local sandbox test command, zero model calls',name=name,guarded=guarded,
        real_public_module=real,command=command,exit_code=process.returncode,timed_out=timed_out,
        stdout=stdout,stderr=stderr,helper_bindings=bindings,
        boundary_passed=boundary['exit_code']==0,
        fixture_sha256=None if real else sha(FIXTURE.encode()),
        wrapper_normalized_sha256=sha((folder/'.context-tool/test.py').read_text(encoding='utf-8').encode()))
    save(destination,result)
    print(json.dumps({k:result[k] for k in ('name','guarded','exit_code','timed_out','boundary_passed')}),flush=True)
    return result


def verify():
    harness.verify_bindings(read(RUN/'manifest.json'))
    original=probe('original-spawn',False)
    fixed=probe('guarded-spawn',True)
    actual=probe('guarded-loguru',True,True)
    passed=(original['exit_code']!=0 and not original['timed_out'] and
            fixed['exit_code']==0 and not fixed['timed_out'] and
            actual['exit_code']==0 and not actual['timed_out'] and
            all(r['boundary_passed'] for r in (original,fixed,actual)))
    if not passed:raise ValueError('Wrapper correction not verified; no model admissions')
    report=dict(passed=True,zero_model_calls=True,
        original_fixture_failed=True,guarded_fixture_passed=True,guarded_public_multiprocessing_passed=True,
        original_wrapper_sha256=original['helper_bindings']['test.py'],
        guarded_wrapper_sha256=fixed['helper_bindings']['test.py'],
        guarded_wrapper_normalized_sha256=fixed['wrapper_normalized_sha256'],
        checks={name:sha((DEST/(name+'.json')).read_bytes()) for name in ('original-spawn','guarded-spawn','guarded-loguru')})
    if not (DEST/'verification.json').exists():save(DEST/'verification.json',report)
    elif read(DEST/'verification.json')!=report:raise ValueError('Verification binding differs')
    print(json.dumps(report,indent=2))


def freeze():
    verification=read(DEST/'verification.json')
    if not verification['passed']:raise ValueError('Verification must pass')
    manifest=read(RUN/'manifest.json');harness.verify_bindings(manifest)
    prior=[];remaining=[];gaps=[]
    for row in manifest['schedule']:
        folder=RUN/'episodes'/row['id']
        if (folder/'result.json').exists():
            result=read(folder/'result.json');prior.append(row['id'])
            if not result['known_completion'] or not result.get('usage'):gaps.append(row['id'])
        elif folder.exists():raise ValueError('Unreconciled admission: '+row['id'])
        else:remaining.append(row['id'])
    if gaps!=['new7--r1--reader'] or len(prior)!=9 or len(remaining)!=23:
        raise ValueError('Unexpected correction boundary; inspect instead of silently changing allocation')
    correction=dict(frozen_utc=datetime.now(timezone.utc).isoformat(),
        kind='Post-admission infrastructure correction with original outcomes retained',
        cause='The original top-level pytest call reexecutes in Windows spawned workers; a main guard prevents recursive suite startup.',
        change="Wrap only import pytest and pytest.main in if __name__ == '__main__'.",
        original_manifest_sha256=sha((RUN/'manifest.json').read_bytes()),
        script_sha256=sha(Path(__file__).read_bytes()),verification_sha256=sha((DEST/'verification.json').read_bytes()),
        original_wrapper_sha256=verification['original_wrapper_sha256'],
        guarded_wrapper_sha256=verification['guarded_wrapper_sha256'],
        guarded_wrapper_normalized_sha256=verification['guarded_wrapper_normalized_sha256'],
        original_episode_ids=prior,corrected_episode_ids=remaining,permanent_accounting_gaps=gaps,
        same_controller_prompt_budget_scoring=True,no_repeated_admissions=True,
        limitation='Nine original and twenty-three corrected-wrapper episodes form different infrastructure phases. One timeout has no terminal usage. The primary complete-accounting gain gate cannot pass; observed counters must not be presented as full cost totals.')
    save(DEST/'amendment.json',correction)
    print(json.dumps({'frozen':True,'prior':len(prior),'remaining':len(remaining),'permanent_gaps':gaps}))


def collect():
    correction=read(DEST/'amendment.json')
    if sha(Path(__file__).read_bytes())!=correction['script_sha256']:raise ValueError('Resume script changed')
    if sha((RUN/'manifest.json').read_bytes())!=correction['original_manifest_sha256']:raise ValueError('Original manifest changed')
    verification=read(DEST/'verification.json')
    if sha((DEST/'verification.json').read_bytes())!=correction['verification_sha256']:raise ValueError('Verification changed')
    for name,expected in verification['checks'].items():
        if sha((DEST/(name+'.json')).read_bytes())!=expected:raise ValueError('Probe changed')
    guarded=guarded_wrapper()
    if sha(guarded.encode())!=correction['guarded_wrapper_normalized_sha256']:raise ValueError('Wrapper differs')
    harness.TEST_WRAPPER=guarded
    harness.collect()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('verify','freeze','collect'))
    globals()[parser.parse_args().action]()

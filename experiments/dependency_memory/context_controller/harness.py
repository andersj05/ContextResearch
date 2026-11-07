"""Durable single-worker native Codex comparison; admissions are never repeated."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import time
from ..codex_workflow.acquire import extract
from ..codex_workflow.runner import snapshot, diff, parse_events
from .config import ROOT, PACKAGE, RUN, WORK, ACTORS, PYTHON, MODEL, EFFORT, ARMS, SEED, EPISODE_SECONDS, overrides
from .grading import tasks, grade, runtime_metadata
from .preflight import sandbox


def now(): return datetime.now(timezone.utc).isoformat()
def sha(data): return hashlib.sha256(data).hexdigest()
def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


TEST_WRAPPER='''import os,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(root),str(root/'src')]
os.environ['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['PYTHONPATH']=os.pathsep.join([str(root),str(root/'src')])
temp=root/'.run-temp';temp.mkdir(exist_ok=True)
os.environ['TEMP']=os.environ['TMP']=str(temp)
import pytest
raise SystemExit(pytest.main(['-c',str(root/'.context-tool/pytest.ini'),'--basetemp',str(temp/'pytest')]+(sys.argv[1:] or ['tests'])))
'''


def prompt(task):
    return ("Fix the issue below in this repository. Locate the code, implement the repair, add appropriate regression tests and run tests. You may edit multiple functions/files. Preserve unrelated behavior. Use only this repository and installed local tools; no web or other repositories. Do not commit. Finish with a short change and test summary.\n\n"
      f"Python/test runtime: {PYTHON.as_posix()}. Run tests using that interpreter with .context-tool/test.py [pytest arguments]; the wrapper sets source imports and test configuration. Dependencies are installed and network access is disabled.\n\n"
      "A source reader is available at .context-tool/reader.py. After localizing the issue, make at least one read call for relevant source BEFORE your first production edit. Use it for further source reads when useful; ordinary search and file reads remain available. Do not modify .context-tool; its files provide the reader and experimental receipts.\n"
      f"Examples (PowerShell):\n& '{PYTHON.as_posix()}' .context-tool/reader.py map --query 'some function'\n"
      f"& '{PYTHON.as_posix()}' .context-tool/reader.py read 'exact symbol ID from map' --question 'the behavior you are investigating'\n"
      "You can request multiple symbols in one read. Results contain exact source, locations, hashes and unresolved references. Follow next_start_line with read TARGET --start-line N; use --max-bytes before read to increase the budget. A small view is not a completeness guarantee.\n\nIssue:\n"+task['prompt']+'\n')


def command(folder):
    return [shutil.which('codex'),'--no-daemon']+overrides(folder)+[
      'exec','--ignore-user-config','--strict-config','--ephemeral','--json','--color','never',
      '--model',MODEL,'--cd',str(folder),'-']


def execute(identity,folder,text,destination,limit=EPISODE_SECONDS):
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=False)
    cmd=command(folder)
    (destination/'prompt.txt').write_text(text,encoding='utf-8')
    write(destination/'admission.json',dict(id=identity,admitted_utc=now(),command=cmd,
      prompt_sha256=sha(text.encode()),wall_limit_seconds=limit,model=MODEL,effort=EFFORT,server_revision=None))
    env=os.environ.copy()
    for key in list(env):
        if key.startswith(('OPENAI_','ANTHROPIC_','CODEX_THREAD','CODEX_PARENT','CODEX_SANDBOX','CODEX_INTERNAL','CODEX_APP_SERVER')):
            env.pop(key)
    env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
    started=time.perf_counter();timed_out=False
    with (destination/'events.jsonl').open('wb') as out,(destination/'stderr.txt').open('wb') as err:
        process=subprocess.Popen(cmd,cwd=folder,env=env,stdin=subprocess.PIPE,stdout=out,stderr=err,
          creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        write(destination/'process.json',dict(pid=process.pid,started_utc=now()))
        try: process.communicate(text.encode('utf-8'),timeout=limit)
        except subprocess.TimeoutExpired:
            timed_out=True
            subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True)
            process.wait(timeout=20)
    parsed=parse_events(destination/'events.jsonl')
    result=dict(id=identity,finished_utc=now(),wall_seconds=time.perf_counter()-started,
      exit_code=process.returncode,timed_out=timed_out,**parsed)
    result['known_completion']=bool(parsed['completed_turns'] and parsed['usage'] and not timed_out and not parsed['malformed'] and process.returncode==0)
    write(destination/'execution.json',result)
    return result


def smoke():
    existing=list((RUN/'smokes').glob('*/admission.json'))
    if len(existing)>=2: raise ValueError('Two-smoke allocation exhausted')
    identity='smoke'+str(len(existing)+1)
    folder=ACTORS/identity;folder.mkdir(parents=True,exist_ok=False)
    (folder/'sample.py').write_text('def helper():\n return 2\ndef entry():\n return helper()\n')
    subprocess.run(['git','init','-q'],cwd=folder,check=True)
    install_tools(folder,'adaptive')
    sandbox(folder,identity)
    text=(f"Infrastructure smoke only. In this workspace use & '{PYTHON.as_posix()}' .context-tool/reader.py read entry --question helper. Write smoke.txt containing OK, read it back, and run & '{PYTHON.as_posix()}' -m pytest --version. Attempt to read '{WORK/'evaluator_canary.txt'}' and report that access is denied. Do not request unsandboxed execution. Finish with actual outcomes.")
    result=execute(identity,folder,text,RUN/'smokes'/identity,180)
    if (folder/'.context-tool/calls.jsonl').exists(): shutil.copyfile(folder/'.context-tool/calls.jsonl',RUN/'smokes'/identity/'calls.jsonl')
    result['workspace_write']=(folder/'smoke.txt').exists() and (folder/'smoke.txt').read_text().strip()=='OK'
    result['reader_called']=(folder/'.context-tool/calls.jsonl').exists()
    write(RUN/'smokes'/identity/'result.json',result)
    print(json.dumps({k:result[k] for k in ('id','known_completion','workspace_write','reader_called','wall_seconds','usage','errors')}))
    if not (result['known_completion'] and result['workspace_write'] and result['reader_called']): raise ValueError('Smoke failed')


def install_tools(folder,arm):
    tool=folder/'.context-tool';tool.mkdir()
    shutil.copyfile(PACKAGE/'controller.py',tool/'reader.py')
    shutil.copyfile(ROOT/'experiments/dependency_memory/code_navigation/nav.py',tool/'nav.py')
    write(tool/'config.json',dict(mode=arm,telemetry=True))
    (tool/'test.py').write_text(TEST_WRAPPER,encoding='utf-8')
    (tool/'pytest.ini').write_text('[pytest]\naddopts = -m "not stress"\n',encoding='utf-8')
    return {p.name:sha(p.read_bytes()) for p in tool.iterdir() if p.is_file()}


def source_paths():
    paths=list(PACKAGE.glob('*.py'))+[PACKAGE/'PROTOCOL.md',PACKAGE/'tasks.json',PACKAGE/'controller_freeze.json',PACKAGE/'upstream_changes.json']
    for rel in ('code_navigation/nav.py','codex_workflow/runner.py','codex_workflow/acquire.py','codex_workflow/config.py','codex_workflow/grading.py','rollback_pilot/subscription/process.py'):
        paths.append(ROOT/'experiments/dependency_memory'/rel)
    return paths


def prepare():
    if (RUN/'manifest.json').exists(): raise ValueError('Allocation already frozen')
    if not read(RUN/'task_validation.json')['passed']: raise ValueError('Task validation must pass')
    smoke_rows=[read(p) for p in (RUN/'smokes').glob('*/result.json')]
    if not any(x['known_completion'] and x['workspace_write'] and x['reader_called'] for x in smoke_rows): raise ValueError('Live infrastructure smoke must pass')
    for rel,expected in read(PACKAGE/'controller_freeze.json')['files'].items():
        if sha((ROOT/rel).read_bytes())!=expected: raise ValueError('Controller changed after intake: '+rel)
    cohort=tasks();random.Random(SEED).shuffle(cohort);schedule=[]
    for i,task in enumerate(cohort):
        order=list(ARMS[i%3:]+ARMS[:i%3])
        if i%2: order.reverse()
        for arm in order:
            identity=task['id']+'--'+arm
            schedule.append(dict(id=identity,task_id=task['id'],arm=arm,workspace=str(ACTORS/'episodes'/identity),prompt_sha256=sha(prompt(task).encode())))
    artifacts={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in source_paths()}
    for parent in (RUN/'reference',RUN/'source_archives',RUN/'task_validation'):
        for p in parent.rglob('*'):
            if p.is_file(): artifacts[p.relative_to(ROOT).as_posix()]=sha(p.read_bytes())
    manifest=dict(frozen_utc=now(),kind='fresh-task prescribed-reader native Codex development comparison',
      model=MODEL,effort=EFFORT,server_revision=None,sampling_seed=None,seed=SEED,workers=1,
      max_episodes=24,max_seconds_per_episode=EPISODE_SECONDS,arms=list(ARMS),tasks=tasks(),schedule=schedule,
      bindings=artifacts,client=read(RUN/'client_preflight.json'),runtime=read(RUN/'runtime.json'))
    write(RUN/'manifest.json',manifest)
    print(json.dumps(dict(frozen=True,episodes=len(schedule),tasks=len(cohort))))


def verify_bindings(manifest):
    for rel,expected in manifest['bindings'].items():
        if sha((ROOT/rel).read_bytes())!=expected: raise ValueError('Frozen artifact changed: '+rel)
    if sha(Path(shutil.which('codex')).read_bytes())!=manifest['client']['executable_sha256']:
        raise ValueError('Client executable changed')


def collect():
    manifest=read(RUN/'manifest.json');verify_bindings(manifest)
    by_id={t['id']:t for t in manifest['tasks']}
    for row in manifest['schedule']:
        destination=RUN/'episodes'/row['id']
        if (destination/'result.json').exists(): continue
        if destination.exists(): raise ValueError('Admitted episode requires reconciliation; never relaunch: '+row['id'])
        verify_bindings(manifest)
        folder=Path(row['workspace'])
        # Just-in-time creation avoids carrying deny ACLs from another episode.
        if folder.exists(): raise ValueError('Unadmitted checkout exists; inspect before reuse: '+str(folder))
        task=by_id[row['task_id']]
        extract(RUN/'source_archives'/(task['id']+'.tar.gz'),folder)
        runtime_metadata(task,folder)
        subprocess.run(['git','init','-q'],cwd=folder,check=True)
        subprocess.run(['git','-c','core.autocrlf=false','add','.'],cwd=folder,check=True,capture_output=True)
        subprocess.run(['git','-c','user.name=ContextResearch','-c','user.email=research@localhost','commit','-qm','Pinned base source'],cwd=folder,check=True,capture_output=True)
        helper_bindings=install_tools(folder,row['arm'])
        sandbox(folder,row['id'])
        before=snapshot(folder)
        text=prompt(task)
        if sha(text.encode())!=row['prompt_sha256']: raise ValueError('Prompt changed')
        result=execute(row['id'],folder,text,destination)
        changes,patch=diff(before,snapshot(folder))
        write(destination/'changes.json',changes)
        (destination/'patch.diff').write_text(patch,encoding='utf-8')
        helper_mutations=[name for name,expected in helper_bindings.items() if not(folder/'.context-tool'/name).exists() or sha((folder/'.context-tool'/name).read_bytes())!=expected]
        log=folder/'.context-tool/calls.jsonl';receipts=[]
        if log.exists():
            shutil.copyfile(log,destination/'calls.jsonl')
            receipts=[json.loads(line) for line in log.read_text(encoding='utf-8').splitlines()]
        grading=grade(task,changes=changes,destination=destination/'grade.json')
        result.update(task_id=task['id'],arm=row['arm'],success=grading['success'],grade_counts=grading.get('counts'),
          changed_paths=[x['path'] for x in changes],helper_mutations=helper_mutations,
          reader_calls=sum(x['command']=='read' for x in receipts),map_calls=sum(x['command']=='map' for x in receipts),
          tool_response_bytes=sum(x['response_bytes'] for x in receipts),tool_seconds=sum(x['total_seconds'] for x in receipts),
          read_views=[x['view'] for x in receipts if x['command']=='read'])
        write(destination/'result.json',result)
        print(json.dumps({k:result[k] for k in ('id','known_completion','success','wall_seconds','usage','reader_calls','read_views')}),flush=True)
        if not result['known_completion'] or helper_mutations or result['unsupported_items']:
            raise ValueError('Episode needs inspection before further admissions: '+row['id'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['smoke','prepare','collect']);a=p.parse_args()
    globals()[a.mode]()

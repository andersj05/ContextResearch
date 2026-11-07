"""Reconcile the stopped pilot and guard never-admitted work with offline probes.

No admitted episode is relaunched. Frozen package code and prompts stay intact.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.codex_workflow import runner
from experiments.dependency_memory.codex_workflow.config import ACTORS, PACKAGE, PYTHON, RUN, WORK, overrides


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def reconcile():
    identity = 'dev5--context_group'
    dest = RUN / 'episodes' / identity
    if (dest / 'result.json').exists():
        return
    process = read(dest / 'process.json')
    check = subprocess.run(['tasklist', '/FI', 'PID eq ' + str(process['pid']), '/FO', 'CSV'], capture_output=True, text=True)
    if '"' + str(process['pid']) + '"' in check.stdout:
        raise ValueError('Recorded child may still be alive; do not reconcile')
    manifest = read(RUN / 'manifest.json')
    row = next(r for r in manifest['schedule'] if r['id'] == identity)
    task = next(t for t in manifest['tasks'] if t['id'] == row['task_id'])
    base = WORK / 'grading' / ('reconcile-base-' + uuid.uuid4().hex[:8])
    runner.extract(RUN / 'source_archives' / (task['id'] + '.tar.gz'), base)
    runner.runtime_metadata(task, base)
    changes, patch = runner.diff(runner.snapshot(base), runner.snapshot(row['workspace']))
    runner.write(dest / 'changes.json', changes)
    (dest / 'patch.diff').write_text(patch, encoding='utf-8', newline='')
    grading = runner.grade(task, changes, destination=dest / 'grading.json')
    parsed = runner.parse_events(dest / 'events.jsonl')
    last_write = datetime.fromtimestamp((dest / 'events.jsonl').stat().st_mtime, timezone.utc)
    result = dict(id=identity, finished_utc=None, wall_seconds=None, exit_code=None,
                  timed_out=False, **parsed, known_completion=False,
                  model_turn_completed=parsed['completed_turns'] == 1,
                  reconciliation='Admission controller stopped to prevent further workspace-access failures. Child completed its model turn; exit status and precise client wall time are unavailable. Never relaunched.',
                  last_event_write_utc=last_write.isoformat(),
                  last_event_elapsed_seconds=(last_write-datetime.fromisoformat(process['started_utc'])).total_seconds(),
                  task_id=row['task_id'], arm=row['arm'], changed_paths=[c['path'] for c in changes],
                  patch_sha256=runner.sha(patch.encode()), correctness=grading['success'],
                  test_counts=grading.get('counts'), grading_seconds=grading['seconds'], source_base=task['base'])
    runner.write(dest / 'execution.json', result)
    runner.write(dest / 'result.json', result)
    print(json.dumps({k:result[k] for k in ('id','known_completion','model_turn_completed','usage','correctness')}), flush=True)


def fresh_and_probe(row):
    folder = Path(row['workspace']).resolve()
    allowed = (ACTORS / 'episodes').resolve()
    if not folder.is_relative_to(allowed) or folder == allowed:
        raise ValueError('Workspace outside the allocated episode tree')
    if (RUN / 'episodes' / row['id']).exists():
        raise ValueError('Cannot rebuild any admitted episode')
    before = runner.snapshot(folder)
    archived = (WORK / 'grading' / 'unused_workspace_archives' / (row['id'] + '-' + uuid.uuid4().hex[:8])).resolve()
    if not archived.is_relative_to((WORK / 'grading').resolve()):
        raise ValueError('Archive destination outside grading boundary')
    archived.parent.mkdir(parents=True, exist_ok=True)
    # Move the disposable prepared checkout with its ACLs intact. A fresh copy
    # has the same bytes but does not carry the obsolete per-directory ACEs.
    shutil.move(str(folder), str(archived))
    shutil.copytree(archived, folder, copy_function=shutil.copyfile)
    if before != runner.snapshot(folder):
        raise ValueError('Rebuilt checkout differs')
    code = '''import pathlib,json,sys,pytest
p=pathlib.Path('.run-temp/offline-probe.txt'); p.parent.mkdir(exist_ok=True); p.write_text('ok')
blocked=[]
for value in sys.argv[1:]:
 try:
  pathlib.Path(value).read_bytes(); blocked.append(False)
 except PermissionError:
  blocked.append(True)
print(json.dumps({'workspace_read': bool(list(pathlib.Path('.').iterdir())), 'workspace_write':p.read_text()=='ok', 'all_evaluator_reads_denied':all(blocked),'denial_count':len(blocked),'pytest':pytest.__version__}))
raise SystemExit(0 if all(blocked) else 8)
'''
    targets = [WORK/'evaluator_canary.txt', RUN/'manifest.json', PACKAGE/'runner.py']
    # The previously completed native patch is a concrete cross-episode target.
    targets.append(ACTORS/'episodes/dev5--native/boltons/ioutils.py')
    cmd = [shutil.which('codex'), '--no-daemon'] + overrides(folder) + ['sandbox','-P','context-eval','-C',str(folder),'--',str(PYTHON),'-c',code] + [str(p) for p in targets]
    env = os.environ.copy()
    env.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
    process = subprocess.run(cmd,cwd=folder,capture_output=True,text=True,encoding='utf-8',env=env,timeout=90)
    result = dict(id=row['id'],checked_utc=runner.now(),archive=str(archived),identical_snapshot=True,
                  command=cmd,exit_code=process.returncode,stdout=process.stdout,stderr=process.stderr)
    location = RUN/'continuation_probes'/(row['id']+'-'+uuid.uuid4().hex[:8]+'.json')
    runner.write(location,result)
    print(json.dumps({'probe':row['id'],'exit_code':process.returncode,'stdout':process.stdout,'stderr':process.stderr}),flush=True)
    if process.returncode != 0:
        raise ValueError('Offline boundary probe failed; no model admission')
    return location


def run(probe_only=False):
    manifest = read(RUN/'manifest.json')
    for rel, expected in manifest['source_bindings'].items():
        if runner.sha((ROOT/rel).read_bytes()) != expected:
            raise ValueError('Original frozen source changed')
    if runner.sha(Path(shutil.which('codex')).read_bytes()) != manifest['client']['executable_sha256']:
        raise ValueError('Client changed')
    if not probe_only:
        amendment = read(RUN/'continuation_manifest.json')
        if runner.sha(Path(__file__).read_bytes()) != amendment['controller_sha256']:
            raise ValueError('Continuation implementation drift')
    by_id = {t['id']:t for t in manifest['tasks']}
    for row in manifest['schedule']:
        destination = RUN/'episodes'/row['id']
        if (destination/'result.json').exists():
            continue
        if destination.exists():
            raise ValueError('Previously admitted identity requires reconciliation')
        probe = fresh_and_probe(row)
        if probe_only:
            return
        task = by_id[row['task_id']]
        folder = Path(row['workspace'])
        before = runner.snapshot(folder)
        prompt = runner.prompt(task,row['arm'])
        if runner.sha(prompt.encode()) != row['prompt_sha256']:
            raise ValueError('Prompt changed')
        print(json.dumps({'starting':row['id'],'utc':runner.now(),'offline_probe':str(probe)}),flush=True)
        result = runner.execute(row['id'],folder,prompt,destination)
        changes,patch = runner.diff(before,runner.snapshot(folder))
        runner.write(destination/'changes.json',changes)
        (destination/'patch.diff').write_text(patch,encoding='utf-8',newline='')
        grading = runner.grade(task,changes,destination=destination/'grading.json')
        result.update(task_id=row['task_id'],arm=row['arm'],changed_paths=[c['path'] for c in changes],
                      patch_sha256=runner.sha(patch.encode()),correctness=grading['success'],
                      test_counts=grading.get('counts'),grading_seconds=grading['seconds'],source_base=task['base'],
                      continuation_probe=probe.relative_to(RUN).as_posix())
        runner.write(destination/'result.json',result)
        print(json.dumps({k:result[k] for k in ('id','known_completion','correctness','wall_seconds','usage','command_count')}),flush=True)
        if result['unsupported_items'] or result['malformed'] or (not result['known_completion'] and not result['timed_out']) or (result['known_completion'] and result['usage'] is None):
            raise ValueError('Client/information/accounting stop')
        if not changes and any(x in result['final_message'].lower() for x in ('access denied','access is denied','access the repository','inaccessible','permission denied')):
            raise ValueError('Workspace access stop')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['reconcile','probe-next','resume'])
    args=p.parse_args()
    if args.mode=='reconcile': reconcile()
    else: run(args.mode=='probe-next')

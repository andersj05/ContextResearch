"""Replay all saved v2 patches after coding closes, at most two local workers.

This never calls a model or changes a primary result. Exact case comparisons
are also rechecked by audit_context_controller_v2.py --replay afterward.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.context_controller_v2.config import RUN
from experiments.dependency_memory.context_controller_v2.grading import grade
from experiments.dependency_memory.context_controller_v2.harness import verify_bindings


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save_new(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2);f.write('\n')


def run(workers):
    manifest=read(RUN/'manifest.json');verify_bindings(manifest)
    if not all((RUN/'episodes'/r['id']/'result.json').exists() for r in manifest['schedule']):
        raise ValueError('All 32 primary terminal records required; never overlap coding timings')
    tasks={t['id']:t for t in manifest['tasks']}
    inputs={r['id']:{name:sha(RUN/'episodes'/r['id']/name) for name in ('changes.json','grade.json','result.json')}
            for r in manifest['schedule']}
    plan=dict(kind='Independent local trusted-suite replay, zero model calls',
        workers=workers,manifest_sha256=sha(RUN/'manifest.json'),
        script_sha256=sha(Path(__file__)),inputs=inputs,
        limitation='Replay time is excluded from coding cost. Two local test processes may run concurrently; each retains the frozen 240-second grade limit and independent scratch directory.')
    plan_path=RUN/'replay_plan.json'
    if plan_path.exists():
        if read(plan_path)!=plan:raise ValueError('Replay plan changed; inspect before continuing')
    else:save_new(plan_path,plan)
    (RUN/'replay').mkdir(exist_ok=True)
    def one(row):
        folder=RUN/'episodes'/row['id'];destination=RUN/'replay'/(row['id']+'.json')
        if destination.exists():result=read(destination)
        else:result=grade(tasks[row['task_id']],changes=read(folder/'changes.json'),destination=destination)
        original=read(folder/'grade.json')
        cases=lambda value:sorted((c['name'],c['status']) for c in value.get('cases',[]))
        identical=(cases(result)==cases(original) and result['success']==original['success'] and
                   (result['exit_code'] is None)==(original['exit_code'] is None))
        return dict(id=row['id'],identical=identical,success=result['success'],
                    case_count=len(result.get('cases',[])),replay_sha256=sha(destination))
    started=time.perf_counter();records=[];errors=[]
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures={executor.submit(one,row):row['id'] for row in manifest['schedule']}
        for future in as_completed(futures):
            identity=futures[future]
            try:
                record=future.result();records.append(record)
                print(json.dumps({k:record[k] for k in ('id','identical','success','case_count')}),flush=True)
            except Exception as exc:
                errors.append(dict(id=identity,type=type(exc).__name__,message=str(exc)))
                print(json.dumps(errors[-1]),flush=True)
    records.sort(key=lambda r:r['id'])
    report=dict(checked_utc=datetime.now(timezone.utc).isoformat(),workers=workers,
        seconds=time.perf_counter()-started,records=records,errors=errors,
        passed=len(records)==32 and not errors and all(r['identical'] for r in records),
        plan_sha256=sha(plan_path))
    destination=RUN/'replay_driver.json'
    if destination.exists():
        raise ValueError('Replay driver record already exists; individual replay files are retained')
    save_new(destination,report)
    print(json.dumps({'passed':report['passed'],'episodes':len(records),'errors':errors},indent=2))
    return report['passed']


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,choices=(1,2),default=2)
    raise SystemExit(0 if run(parser.parse_args().workers) else 1)

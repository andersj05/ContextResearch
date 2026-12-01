"""Durable no-retry process runner; launch requires a complete qualification manifest."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from ...codex_workflow.runner import parse_events
from .environment import RUN, save


def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(manifest):
    bad=[p for p,h in manifest['bindings_sha256'].items() if not Path(p).is_file() or digest(p)!=h]
    if bad: raise ValueError('Manifest drift: '+repr(bad))
    if manifest.get('ready') is not True or not all(manifest.get('gates',{}).get(k) is True for k in
        ('smoke','actor_boundaries','all_task_controls','prompts_reviewed','analysis_tests','runner_tests','repository_checks','model_available')):
        raise ValueError('Launch qualification incomplete')


def snapshot(source):
    result={}
    for p in sorted(Path(source).rglob('*')):
        rel=p.relative_to(source)
        if any(part in ('.git','__pycache__','.pytest_cache','.probe-temp','.qualification-temp') for part in rel.parts): continue
        if p.is_symlink(): raise ValueError('Source symlink is not allowed')
        if p.is_file(): result[rel.as_posix()]=base64.b64encode(p.read_bytes()).decode('ascii')
    return result


def terminate_tree(process):
    if os.name=='nt':
        subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,timeout=20,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    else: process.kill()
    process.wait(timeout=20)


def execute(spec, output, *, launch=subprocess.Popen):
    """Exclusive admission survives interruption; never silently rerun an existing directory."""
    output=Path(output); output.mkdir(parents=True,exist_ok=False)
    before=snapshot(spec['source'])
    if 'source_snapshot_sha256' in spec:
        observed=hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest()
        if observed!=spec['source_snapshot_sha256']:raise ValueError('Pristine actor source drift')
    save(output/'before.json',before)
    prompt=Path(spec['prompt_path']).read_bytes()
    if hashlib.sha256(prompt).hexdigest()!=spec['prompt_sha256']: raise ValueError('Prompt drift')
    save(output/'admission.json',{'identity':spec['identity'],'time':datetime.now(timezone.utc).isoformat(),
        'prompt_sha256':spec['prompt_sha256'],'limit_seconds':spec['timeout_seconds']})
    start=time.perf_counter(); process=None; timed_out=False; error=None
    with (output/'events.jsonl').open('xb') as stdout, (output/'stderr.txt').open('xb') as stderr:
        try:
            process=launch(spec['command'],cwd=spec['source'],env=spec['environment'],stdin=subprocess.PIPE,
                stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            save(output/'process.json',{'pid':process.pid})
            process.communicate(prompt,timeout=spec['timeout_seconds'])
        except subprocess.TimeoutExpired:
            timed_out=True
            if process is not None: terminate_tree(process)
        except Exception as exc:
            error={'type':type(exc).__name__,'message':str(exc)}
            if process is not None and process.poll() is None: terminate_tree(process)
        except BaseException:
            if process is not None and process.poll() is None: terminate_tree(process)
            raise
    elapsed=round((time.perf_counter()-start)*1000)
    after=snapshot(spec['source']);save(output/'after.json',after)
    changes=[{'path':p,'before_b64':before.get(p),'after_b64':after.get(p)}
             for p in sorted(before.keys()|after.keys()) if before.get(p)!=after.get(p)]
    save(output/'changes.json',changes)
    parsed=parse_events(output/'events.jsonl')
    record={'identity':spec['identity'],'elapsed_ms':elapsed,'timed_out':timed_out,'failure':error,
            'exit_code':None if process is None else process.returncode,'native':parsed}
    save(output/'record.json',record)
    return record


def run_all(manifest_path):
    manifest_path=Path(manifest_path);manifest=json.loads(manifest_path.read_text());verify(manifest)
    if len(manifest['episodes'])!=64 or len({s['identity'] for s in manifest['episodes']})!=64:
        raise ValueError('Invalid allocation')
    for spec in manifest['episodes']:
        destination=RUN/'episodes'/spec['identity']
        if destination.exists():
            if not (destination/'record.json').exists():
                raise ValueError('Interrupted admitted identity requires reconciliation, never retry: '+spec['identity'])
            record=json.loads((destination/'record.json').read_text())
        else:
            verify(manifest)
            record=execute(spec,destination)
        print(json.dumps({'identity':spec['identity'],'timed_out':record['timed_out'],'failure':record['failure']}),flush=True)
        if record['failure']: raise RuntimeError('Infrastructure failure stops admissions')
        verify(manifest)
        from .reconcile import reconcile
        result=reconcile(spec,destination,True)
        if not all(result[k] for k in ('grade_known','source_access_ok','journal_ok','replay_ok')):
            raise RuntimeError('Grade/access/journal reconciliation failure stops admissions')
    from .analysis import analyze
    records=[json.loads((RUN/'episodes'/s['identity']/'reconciled.json').read_text()) for s in manifest['episodes']]
    save(RUN/'final-analysis.json',analyze(manifest['episodes'],records))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);args=p.parse_args();run_all(args.manifest)

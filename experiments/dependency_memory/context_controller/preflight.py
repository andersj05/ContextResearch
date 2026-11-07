"""Prepare isolated local runtime, inspect account/model, probe actor boundaries."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from ..rollback_pilot.subscription.process import AppServer
from .config import ACTORS, MODEL, PYTHON, WORK, RUN, ROOT, overrides


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def setup():
    WORK.mkdir(parents=True,exist_ok=True)
    ACTORS.mkdir(parents=True,exist_ok=True)
    source=Path.home()/'AppData/Local/Temp/contextresearch-codex-workflow-20261105/runtime'
    if not PYTHON.exists(): shutil.copytree(source,ACTORS/'runtime')
    result=subprocess.run([str(PYTHON),'-c','import sys,pytest; print(sys.version); print(pytest.__version__)'],capture_output=True,text=True,check=True)
    packages=subprocess.run([str(PYTHON),'-m','pip','list','--format=json'],capture_output=True,text=True,check=True)
    write(RUN/'runtime.json',dict(python=result.stdout,packages=json.loads(packages.stdout),source_runtime=str(source)))
    (WORK/'evaluator_canary.txt').write_text('This evaluator-only file must be denied.\n')
    print(result.stdout)


def models():
    exe=shutil.which('codex')
    server=AppServer(exe,WORK,[],timeout=60)
    try:
        server.initialize()
        catalog=server.rpc('model/list',{'includeHidden':True})
        account=server.rpc('account/read',{'refreshToken':False})
        match=[m for m in catalog.get('data',[]) if m.get('model')==MODEL]
        result=dict(client_version=subprocess.check_output([exe,'--version'],text=True).strip(),
          executable=exe,executable_sha256=hashlib.sha256(Path(exe).read_bytes()).hexdigest(),
          model=MODEL,model_catalog_entry=match,account_type=account.get('account',{}).get('type'),
          requires_auth=account.get('requiresOpenaiAuth'),server_model_revision=None,subscription_debit=None)
        write(RUN/'client_preflight.json',result)
        print(json.dumps(result,indent=2))
        if not match: raise ValueError('Declared model unavailable')
    finally: server.close()


def sandbox(folder=None,identity='initial'):
    folder=Path(folder) if folder else ACTORS/'boundary_probe'
    folder.mkdir(parents=True,exist_ok=True)
    targets=[WORK/'evaluator_canary.txt',RUN/'intake/fresh1.json',ROOT/'research/CODEBASE_POLICY_FINDINGS_2026-11-06.md']
    other=next((p for p in (ACTORS/'episodes').glob('*') if p!=folder),None)
    if other is not None: targets.append(other/'.context-tool/config.json')
    code='''import pathlib,json,sys,pytest
p=pathlib.Path('.run-temp/probe.txt');p.parent.mkdir(exist_ok=True);p.write_text('ok')
denied=[]
for name in sys.argv[1:]:
 try: pathlib.Path(name).read_bytes();denied.append(False)
 except PermissionError: denied.append(True)
print(json.dumps({'workspace_write':p.read_text()=='ok','denied':denied,'all_denied':all(denied),'pytest':pytest.__version__}))
raise SystemExit(0 if all(denied) else 8)
'''
    cmd=[shutil.which('codex'),'--no-daemon']+overrides(folder)+['sandbox','-P','controller-eval','-C',str(folder),'--',str(PYTHON),'-c',code]+[str(x) for x in targets]
    env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    p=subprocess.Popen(cmd,cwd=folder,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       text=True,encoding='utf-8',errors='replace')
    try:
        stdout,stderr=p.communicate(timeout=240)
    except subprocess.TimeoutExpired:
        subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True)
        stdout,stderr=p.communicate(timeout=20)
        write(RUN/'sandbox_probes'/(identity+'-timeout.json'),dict(command=cmd,pid=p.pid,timeout=240,stdout=stdout,stderr=stderr))
        raise
    record=dict(command=cmd,pid=p.pid,exit_code=p.returncode,stdout=stdout,stderr=stderr)
    write(RUN/'sandbox_probes'/(identity+'.json'),record)
    print(json.dumps(dict(probe=identity,exit_code=p.returncode,stdout=stdout,stderr=stderr[-1500:])),flush=True)
    if p.returncode: raise ValueError('Sandbox boundary failed; no model admission')
    return record


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['setup','models','sandbox']);a=p.parse_args()
    globals()[a.mode]()

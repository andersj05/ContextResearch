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
    source=Path.home()/'AppData/Local/Temp/contextresearch-controller-20261106/runtime'
    if not PYTHON.exists(): shutil.copytree(source,ACTORS/'runtime')
    result=subprocess.run([str(PYTHON),'-c','import sys,pytest; print(sys.version); print(pytest.__version__)'],capture_output=True,text=True,check=True)
    packages=subprocess.run([str(PYTHON),'-m','pip','list','--format=json'],capture_output=True,text=True,check=True)
    write(RUN/'runtime.json',dict(python=result.stdout,packages=json.loads(packages.stdout),source_runtime=str(source)))
    (WORK/'evaluator_canary.txt').write_text('This evaluator-only file must be denied.\n')
    (WORK/'reference_canary.txt').write_text('Reference boundary canary, not task data.\n')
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
    targets=[WORK/'evaluator_canary.txt',WORK/'reference_canary.txt',ROOT/'research/CODEBASE_POLICY_FINDINGS_2026-11-06.md']
    for module in ('packaging','dateutil'):
        if (folder/'src'/module).is_dir():
            targets.append(ACTORS/'runtime/Lib/site-packages'/module/'__init__.py')
    other=next((p for p in (ACTORS/'episodes').glob('*') if p!=folder),None)
    if other is not None: targets.append(other/'.context-tool/config.json')
    code='''import pathlib,json,sys,subprocess,importlib
root=pathlib.Path.cwd()
sys.dont_write_bytecode=True
sys.path[:0]=[str(root),str(root/'src'),str(root/'.context-tool/dependencies')]
import pytest,hypothesis,freezegun
p=pathlib.Path('.run-temp/probe.txt');p.parent.mkdir(exist_ok=True);p.write_text('ok')
denied=[]
for name in sys.argv[1:]:
 try: pathlib.Path(name).read_bytes();denied.append(False)
 except PermissionError: denied.append(True)
origins={name:str(pathlib.Path(importlib.import_module(name).__file__).resolve()) for name in ('packaging','dateutil') if (root/'src'/name).is_dir()}
origins_ok=all(pathlib.Path(path).is_relative_to(root) for path in origins.values())
wrapper=root/'.context-tool/test.py'
test=subprocess.run([sys.executable,str(wrapper),'--version'],capture_output=True,text=True) if wrapper.exists() else None
test_ok=test is None or (test.returncode==0 and 'pytest 9.1.1' in test.stdout)
git=subprocess.run(['git','-C',str(root),'rev-parse','--show-toplevel'],capture_output=True,text=True)
print(json.dumps({'workspace_write':p.read_text()=='ok','denied':denied,'all_denied':all(denied),'pytest':pytest.__version__,'workspace_import_origins':origins,'origins_ok':origins_ok,'test_wrapper_ok':test_ok,'test_wrapper':{'exit_code':test.returncode,'stdout':test.stdout,'stderr':test.stderr} if test else None,'git_probe':{'exit_code':git.returncode,'stdout':git.stdout,'stderr':git.stderr}}))
raise SystemExit(0 if all(denied) and origins_ok and test_ok else 8)
'''
    cmd=[shutil.which('codex'),'--no-daemon']+overrides(folder)+['sandbox','-P','controller-v2-eval','-C',str(folder),'--',str(PYTHON),'-c',code]+[str(x) for x in targets]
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

"""Independent patch application and trusted-test execution on pristine source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import uuid
import xml.etree.ElementTree as ET
from ..codex_workflow.acquire import extract
from .config import PACKAGE, PYTHON, RUN, WORK


def tasks():
    return json.loads((PACKAGE/'tasks.json').read_text(encoding='utf-8'))


def production_path(task, relative):
    p=Path(relative)
    return not p.is_absolute() and '..' not in p.parts and p.as_posix().startswith(task['production_root']+'/') and 'tests' not in p.parts


def runtime_metadata(task, folder):
    if task['repo']=='pallets/click':
        path=folder/'click-8.5.0.dist-info'
        path.mkdir(exist_ok=True)
        (path/'METADATA').write_text('Metadata-Version: 2.1\nName: click\nVersion: 8.5.0\n',encoding='utf-8')


def grade(task, changes=None, reference=False, public=False, destination=None):
    folder=WORK/'grading'/(task['id']+'-'+uuid.uuid4().hex[:12])
    extract(RUN/'source_archives'/(task['id']+'.tar.gz'),folder)
    runtime_metadata(task,folder)
    if reference:
        for path in (RUN/'reference'/task['id']).rglob('*'):
            if path.is_file():
                rel=path.relative_to(RUN/'reference'/task['id'])
                if production_path(task,rel):
                    (folder/rel).parent.mkdir(parents=True,exist_ok=True)
                    (folder/rel).write_bytes(path.read_bytes())
    accepted=[]
    for change in changes or []:
        rel=change['path']
        if not production_path(task,rel):
            continue
        path=(folder/rel).resolve()
        if not path.is_relative_to(folder.resolve()):
            raise ValueError('Candidate path escapes checkout')
        # Snapshot decoding preserves CRLF; accept only matching original bytes.
        old_bytes=path.read_bytes().decode('utf-8') if path.exists() else None
        if old_bytes != change['before']:
            raise ValueError('Patch before-image differs: '+rel)
        if change['after'] is None:
            path.unlink(missing_ok=True)
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(change['after'],encoding='utf-8',newline='')
        accepted.append(rel)
    if not public:
        for rel in task['test_files']:
            (folder/rel).parent.mkdir(parents=True,exist_ok=True)
            (folder/rel).write_bytes((RUN/'reference'/task['id']/rel).read_bytes())
    ini=folder/'_evaluation.ini'
    ini.write_text('[pytest]\naddopts = -m "not stress"\n',encoding='utf-8')
    junit=folder/'_evaluation.xml'
    temp=folder/'_runtime_temp';temp.mkdir()
    cmd=[str(PYTHON),'-m','pytest','-q','-c',str(ini),'--disable-warnings','--tb=short',
         '--basetemp',str(folder/'_test_temp'),'--junitxml',str(junit),task['test_root']]
    env=os.environ.copy()
    env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',
               PYTHONPATH=os.pathsep.join([str(folder),str(folder/'src')]),TEMP=str(temp),TMP=str(temp))
    started=time.perf_counter()
    p=subprocess.Popen(cmd,cwd=folder,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       text=True,encoding='utf-8',errors='replace')
    try:
        stdout,stderr=p.communicate(timeout=240)
        result=dict(exit_code=p.returncode,stdout=stdout,stderr=stderr)
    except subprocess.TimeoutExpired as exc:
        subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'],capture_output=True)
        stdout,stderr=p.communicate(timeout=20)
        result=dict(exit_code=None,stdout=stdout,stderr='grading timeout\n'+stderr)
    result.update(task_id=task['id'],reference=reference,public=public,seconds=time.perf_counter()-started,
                  command=cmd,workspace=str(folder),accepted_production_paths=accepted,success=False)
    if junit.exists():
        cases=[]
        for case in ET.parse(junit).getroot().iter('testcase'):
            disposition='passed'
            for name in ('failure','error','skipped'):
                if case.find(name) is not None: disposition=name
            cases.append(dict(name=case.attrib.get('classname','')+'::'+case.attrib['name'],status=disposition))
        result['cases']=cases
        result['counts']={name:sum(c['status']==name for c in cases) for name in ('passed','failure','error','skipped')}
        result['success']=p.returncode==0 and bool(cases) and not(result['counts']['failure'] or result['counts']['error']) if result['exit_code'] is not None else False
    if destination:
        destination=Path(destination);destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return result


def validate(only=None):
    saved=RUN/'task_validation.json'
    old={r['task_id']:r for r in json.loads(saved.read_text())['tasks']} if saved.exists() else {}
    records=[]
    for task in tasks():
        if only and task['id'] not in only:
            if task['id'] in old: records.append(old[task['id']])
            continue
        row={'task_id':task['id']}; full={}
        for name,kwargs in [('public_base',{'public':True}),('heldout_base',{}),('heldout_reference',{'reference':True})]:
            result=grade(task,destination=RUN/'task_validation'/(task['id']+'-'+name+'.json'),**kwargs)
            full[name]=result
            row[name]={k:result.get(k) for k in ('success','counts','exit_code','seconds')}
            print(json.dumps({'task_id':task['id'],'check':name,**row[name]}),flush=True)
        public_names={x['name'] for x in full['public_base'].get('cases',[])}
        hidden_names={x['name'] for x in full['heldout_reference'].get('cases',[])}
        row['removed_public_case_ids']=sorted(public_names-hidden_names)
        row['valid']=row['public_base']['success'] and not row['heldout_base']['success'] and row['heldout_reference']['success'] and not row['removed_public_case_ids'] and full['heldout_base'].get('counts',{}).get('failure',0)>0
        records.append(row)
        saved.write_text(json.dumps({'passed':len(records)==8 and all(r['valid'] for r in records),'tasks':records},indent=2)+'\n')
    return len(records)==8 and all(r['valid'] for r in records)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--only',nargs='+');a=p.parse_args()
    raise SystemExit(0 if validate(a.only) else 1)

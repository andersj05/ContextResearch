"""Independent patch application and trusted-test execution on pristine source."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import tarfile
import uuid
import xml.etree.ElementTree as ET
from ..codex_workflow.acquire import extract
from .config import PACKAGE, PYTHON, RUN, WORK, SEED


def tasks():
    return json.loads((PACKAGE/'tasks.json').read_text(encoding='utf-8'))


def production_path(task, relative):
    p=Path(relative)
    return not p.is_absolute() and '..' not in p.parts and p.as_posix().startswith(task['production_root']+'/') and 'tests' not in p.parts


def runtime_metadata(task, folder):
    if task['id']=='new4':
        shutil.copyfile(RUN/'runtime_assets/dateutil-zoneinfo.tar.gz',
                        folder/'src/dateutil/zoneinfo/dateutil-zoneinfo.tar.gz')
    if task['id']=='new5':
        # GitHub source archives omit the VCS build hook's generated version.
        # Use an explicit synthetic build identity, never a claimed release.
        version='0+contextresearch.'+task['base'][:12]
        (folder/'src/dateutil/_version.py').write_text('version = '+repr(version)+'\n',encoding='utf-8')
        metadata=folder/('python_dateutil-'+version+'.dist-info')
        metadata.mkdir(exist_ok=True)
        (metadata/'METADATA').write_text('Metadata-Version: 2.1\nName: python-dateutil\nVersion: '+version+'\n',encoding='utf-8')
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
    marker='not stress and not property' if task['repo']=='pypa/packaging' else 'not stress'
    ini.write_text('[pytest]\naddopts = -m "'+marker+'"\n',encoding='utf-8')
    junit=folder/'_evaluation.xml'
    temp=folder/'_runtime_temp';temp.mkdir()
    cmd=[str(PYTHON),'-m','pytest','-q','-c',str(ini),'-p','hypothesis.extra.pytestplugin',
         '--hypothesis-seed='+str(SEED),'--disable-warnings','--tb=short',
         '--basetemp',str(folder/'_test_temp'),'--junitxml',str(junit),task['test_root']]
    env=os.environ.copy()
    for key in list(env):
        if key.startswith(('OPENAI_','ANTHROPIC_','CODEX_THREAD','CODEX_PARENT','CODEX_SANDBOX','CODEX_INTERNAL','CODEX_APP_SERVER')):
            env.pop(key)
    env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',
               PYTHONPATH=os.pathsep.join([str(folder),str(folder/'src')]),TEMP=str(temp),TMP=str(temp),
               HYPOTHESIS_STORAGE_DIRECTORY=str(temp/'hypothesis'))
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
        with destination.open('x',encoding='utf-8',newline='\n') as output:
            output.write(json.dumps(result,indent=2)+'\n')
    return result


def retained_case_aliases(task):
    """Verify upstream insertions which renumber pytest-generated case IDs."""
    definitions={'new6':('test_exceptions_formatting','test_exception_modern'),
                 'new7':('test_filesink_rotation','test_time_rotation')}
    if task['id'] not in definitions: return {}
    module,function_name=definitions[task['id']]
    relative='tests/'+module+'.py'
    with tarfile.open(RUN/'source_archives'/(task['id']+'.tar.gz')) as archive:
        member=next(x for x in archive.getmembers() if x.name.endswith('/'+relative))
        before=archive.extractfile(member).read().decode('utf-8')
    after=(RUN/'reference'/task['id']/relative).read_text(encoding='utf-8')
    def fixture(text):
        function=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==function_name)
        decorator=function.decorator_list[0]
        names=ast.literal_eval(decorator.args[0])
        values=decorator.args[1].elts
        body=[ast.dump(node) for node in function.body]
        return names,values,body
    names_before,old,body_before=fixture(before);names,new,body_after=fixture(after)
    old_values=[ast.dump(row) for row in old];new_values=[ast.dump(row) for row in new]
    if names_before!=names or body_before!=body_after or any(row not in new_values for row in old_values) or len(set(new_values))!=len(new_values):
        raise ValueError('Public parameterized test behavior was removed or changed')
    aliases={}
    prefix='tests.'+module+'::'+function_name+'['
    def identifier(row,number):
        return prefix+'-'.join(str(value.value) if isinstance(value,ast.Constant) else name+str(number)
                               for name,value in zip(names,row.elts))+']'
    for i,row in enumerate(old):
        j=new_values.index(ast.dump(row))
        if i!=j:
            aliases[identifier(row,i)]=identifier(new[j],j)
    return aliases


def assess(task,row,full):
    public_names={x['name'] for x in full['public_base'].get('cases',[])}
    hidden_names={x['name'] for x in full['heldout_reference'].get('cases',[])}
    aliases=retained_case_aliases(task)
    row['raw_removed_public_case_ids']=sorted(public_names-hidden_names)
    row['verified_retained_case_aliases']={a:b for a,b in aliases.items() if a in public_names and b in hidden_names}
    row['removed_public_case_ids']=sorted(name for name in public_names-hidden_names if aliases.get(name) not in hidden_names)
    row['valid']=row['public_base']['success'] and not row['heldout_base']['success'] and row['heldout_reference']['success'] and not row['removed_public_case_ids'] and full['heldout_base'].get('counts',{}).get('failure',0)>0
    return row


def reassess():
    saved=RUN/'task_validation.json'
    value=json.loads(saved.read_text())
    by_id={t['id']:t for t in tasks()}
    rows={r['task_id']:r for r in value['tasks']}
    initial=RUN/'task_validation_initial.json'
    if initial.exists():
        for row in json.loads(initial.read_text())['tasks']:
            rows.setdefault(row['task_id'],row)
    value['tasks']=[rows[identity] for identity in by_id if identity in rows]
    for row in value['tasks']:
        full={name:json.loads((RUN/row[name]['record']).read_text()) for name in ('public_base','heldout_base','heldout_reference')}
        assess(by_id[row['task_id']],row,full)
    value['passed']=len(value['tasks'])==8 and all(r['valid'] for r in value['tasks'])
    saved.write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps({'passed':value['passed'],'tasks':[(r['task_id'],r['valid'],len(r['removed_public_case_ids'])) for r in value['tasks']]}))
    return value['passed']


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
            destination=RUN/'task_validation'/(task['id']+'-'+name+'.json')
            attempt=1
            while destination.exists():
                attempt+=1
                destination=RUN/'task_validation'/(task['id']+'-'+name+'-attempt'+str(attempt)+'.json')
            result=grade(task,destination=destination,**kwargs)
            full[name]=result
            row[name]={k:result.get(k) for k in ('success','counts','exit_code','seconds')}
            row[name]['record']=destination.relative_to(RUN).as_posix()
            print(json.dumps({'task_id':task['id'],'check':name,**row[name]}),flush=True)
        assess(task,row,full)
        records.append(row)
        saved.write_text(json.dumps({'passed':len(records)==8 and all(r['valid'] for r in records),'tasks':records},indent=2)+'\n')
    passed=len(records)==8 and all(r['valid'] for r in records)
    saved.write_text(json.dumps({'passed':passed,'tasks':records},indent=2)+'\n')
    return passed


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--only',nargs='+');p.add_argument('--reassess',action='store_true');a=p.parse_args()
    raise SystemExit(0 if (reassess() if a.reassess else validate(a.only)) else 1)

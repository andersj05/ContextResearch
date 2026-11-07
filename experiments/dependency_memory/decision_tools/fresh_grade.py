"""Trusted public-base, regression and production-only patch evaluation."""
import argparse
import ast
import json
from pathlib import Path
import shutil
import tomllib
import re
import tarfile
import xml.etree.ElementTree as ET
from .fresh_common import ROOT, RUN, WORK, PYTHON, SEED, run, read, write, digest, now
from ..codex_workflow.acquire import extract

TEST_WRAPPER = '''import os,sys,json,importlib
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(root),str(root/'src'),str(root/'.context-tool/dependencies')]
os.environ['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['PYTHONPATH']=os.pathsep.join([str(root),str(root/'src'),str(root/'.context-tool/dependencies')])
temp=root/'.run-temp';temp.mkdir(exist_ok=True)
os.environ['TEMP']=os.environ['TMP']=str(temp)
os.environ['HYPOTHESIS_STORAGE_DIRECTORY']=str(temp/'hypothesis')
if __name__ == '__main__':
    config=json.loads((root/'.context-tool/test-config.json').read_text(encoding='utf-8'))
    origins={name:str(Path(importlib.import_module(name).__file__).resolve()) for name in config['modules']}
    if not all(Path(value).is_relative_to(root) for value in origins.values()):
        raise SystemExit('Source import origin escapes current checkout: '+repr(origins))
    print('SOURCE_ORIGINS '+json.dumps(origins),flush=True)
    import pytest
    raise SystemExit(pytest.main(['-c',str(root/'.context-tool/pytest.ini'),'--rootdir',str(root),'-p','hypothesis.extra.pytestplugin',
        '--hypothesis-seed='+str(config['seed']),'--basetemp',str(temp/'pytest')]+config.get('arguments',[])+(sys.argv[1:] or ['tests'])))
'''


def tasks():
    path=RUN/'tasks.json'
    candidates=RUN/'intake/candidates_v2.json'
    return read(path if path.exists() else candidates if candidates.exists() else RUN/'intake/candidates.json')


def production_path(task, relative):
    relative=Path(relative)
    return (not relative.is_absolute() and '..' not in relative.parts and 'tests' not in relative.parts
            and any(relative.as_posix().startswith(prefix+'/') for prefix in task['production_roots']))


def materialize(task, folder):
    folder=Path(folder)
    extract(RUN/'source_archives'/task.get('archive_name',task['id']+'.tar.gz'),folder)
    if task['repo']=='python-poetry/tomlkit':
        destination=folder/'tests/toml-test'
        # Archives retain the empty gitlink directory; only this known public
        # fixture subtree may be populated, without replacing any base file.
        if destination.exists() and any(destination.iterdir()):
            raise ValueError('Public fixture destination is not empty')
        shutil.copytree(WORK/'public_assets/toml-test',destination,dirs_exist_ok=True)
    return folder


def install_test_wrapper(task, folder):
    tool=Path(folder)/'.context-tool'
    tool.mkdir(exist_ok=True)
    (tool/'test.py').write_text(TEST_WRAPPER,encoding='utf-8',newline='\n')
    write(tool/'test-config.json',{'modules':task['modules'],'seed':SEED,'arguments':task.get('test_arguments',[])})
    # Preserve the pinned project's declared test collection/import settings.
    # In particular Jinja uses prepend imports, attrs uses importlib, and
    # Marshmallow excludes executable-looking typechecker sample files.
    options=tomllib.loads((Path(folder)/'pyproject.toml').read_text(encoding='utf-8')).get('tool',{}).get('pytest',{}).get('ini_options',{})
    lines=['[pytest]']
    for key,value in options.items():
        if isinstance(value,list):
            lines.append(key+' =')
            lines.extend('    '+str(item) for item in value)
        else:
            lines.append(key+' = '+(str(value).lower() if isinstance(value,bool) else str(value)))
    (tool/'pytest.ini').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')


def apply_changes(task, folder, changes):
    folder=Path(folder).resolve()
    accepted=[]
    for change in changes:
        relative=change['path']
        if not production_path(task,relative):
            continue
        target=(folder/relative).resolve()
        target.relative_to(folder)
        before=target.read_bytes().decode('utf-8') if target.exists() else None
        if before!=change['before']:
            raise ValueError('Production before-image differs: '+relative)
        if change['after'] is None:
            target.unlink()
        elif isinstance(change['after'],str):
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(change['after'],encoding='utf-8',newline='')
        else:
            raise ValueError('Unsupported production artifact: '+relative)
        accepted.append(relative)
    return accepted


def parse_cases(xml):
    cases=[]
    for case in ET.parse(xml).getroot().iter('testcase'):
        disposition='passed'
        for name in ('failure','error','skipped'):
            if case.find(name) is not None:
                disposition=name
        cases.append({'name':case.attrib.get('classname','')+'::'+case.attrib['name'],'status':disposition})
    return cases


def grade(task, identity, *, public=False, reference=False, changes=None):
    destination=RUN/'grading'/(identity+'.json')
    if destination.exists():
        raise FileExistsError('Never overwrite a grading record: '+identity)
    folder=materialize(task,WORK/'grading'/identity)
    accepted=[]
    if reference:
        for relative in task['files']:
            if production_path(task,relative):
                (folder/relative).write_bytes((RUN/'reference'/task['id']/relative).read_bytes())
    if changes:
        accepted=apply_changes(task,folder,changes)
    if not public:
        for relative in task['test_files']:
            (folder/relative).parent.mkdir(parents=True,exist_ok=True)
            (folder/relative).write_bytes((RUN/'reference'/task['id']/relative).read_bytes())
        extra=RUN/'supplemental_tests'/task['id']
        if extra.exists():
            for source in extra.rglob('*'):
                if source.is_file():
                    target=folder/source.relative_to(extra)
                    if target.exists():
                        raise ValueError('Supplemental test would replace a public file')
                    target.parent.mkdir(parents=True,exist_ok=True)
                    target.write_bytes(source.read_bytes())
    install_test_wrapper(task,folder)
    xml=folder/'.run-temp/results.xml'
    xml.parent.mkdir(exist_ok=True)
    command=[str(PYTHON),str(folder/'.context-tool/test.py'),'-q','--disable-warnings','--tb=short',
             '--junitxml',str(xml),task['test_root']]
    result=run(command,folder,240)
    cases=parse_cases(xml) if xml.exists() else []
    counts={state:sum(case['status']==state for case in cases) for state in ('passed','failure','error','skipped')}
    result.update(task_id=task['id'],identity=identity,public=public,reference=reference,
        accepted_production_paths=accepted,cases=cases,counts=counts,
        success=result['exit_code']==0 and not result['timed_out'] and bool(cases) and not(counts['failure'] or counts['error']))
    write(destination,result)
    return result


def assess(task, records):
    public,base,reference=(records[k] for k in ('public','base','reference'))
    if task.get('repo')=='marshmallow-code/marshmallow':
        verify_clock_parameters(task)
    public_names={stable_case_name(task,c['name']) for c in public['cases']}
    reference_names={stable_case_name(task,c['name']) for c in reference['cases']}
    removed=sorted(public_names-reference_names)
    return {'task_id':task['id'],'passed':public['success'] and not base['success']
            and base['counts']['failure']>0 and not base['counts']['error'] and reference['success'] and not removed,
            'raw_public_case_ids_absent':sorted({c['name'] for c in public['cases']}-{c['name'] for c in reference['cases']}),
            'clock_case_aliases':{key:{case['name']:stable_case_name(task,case['name']) for case in record['cases']
                                     if stable_case_name(task,case['name'])!=case['name']} for key,record in records.items()},
            'public_cases_removed':removed,'checks':{key:{k:value[k] for k in ('identity','success','counts','seconds','timed_out')}
                                                    for key,value in records.items()}}


def stable_case_name(task, name):
    """Rename only two audited wall-clock-generated pytest labels, not outcomes."""
    if task.get('repo')!='marshmallow-code/marshmallow':
        return name
    prefix='tests.test_deserialization.TestFieldDeserialization::test_invalid_datetime_deserialization'
    for pattern,label in ((r'\d{2}:\d{2}:\d{2} \d{4}-\d{2}-\d{2}','dynamic-clock-hms-ymd'),
                          (r'\d{2}-\d{2}-\d{4} \d{2}:\d{2}:\d{2}','dynamic-clock-mdy-hms')):
        if re.fullmatch(re.escape(prefix)+r'\['+pattern+r'\]',name):
            return prefix+'['+label+']'
    return name


def verify_clock_parameters(task):
    relative='tests/test_deserialization.py'
    archive=RUN/'source_archives'/task.get('archive_name',task['id']+'.tar.gz')
    with tarfile.open(archive) as stream:
        member=next(m for m in stream.getmembers() if m.name.endswith('/'+relative))
        before=stream.extractfile(member).read().decode('utf-8')
    replacement=RUN/'reference'/task['id']/relative
    after=replacement.read_text(encoding='utf-8') if replacement.exists() else before
    def definition(source):
        node=next(n for n in ast.parse(source).body if isinstance(n,ast.ClassDef) and n.name=='TestFieldDeserialization')
        return next(n for n in node.body if isinstance(n,ast.FunctionDef) and n.name=='test_invalid_datetime_deserialization')
    left,right=definition(before),definition(after)
    if ast.dump(left)!=ast.dump(right):
        raise ValueError('Clock-generated test definition changed')
    calls=[n for n in ast.walk(left) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='strftime']
    expected={'%H:%M:%S %Y-%m-%d','%m-%d-%Y %H:%M:%S'}
    if len(calls)!=2 or {ast.literal_eval(n.args[0]) for n in calls}!=expected:
        raise ValueError('Clock-generated test formats differ from the audited pair')
    for call in calls:
        if ast.unparse(call.func.value)!='dt.datetime.now()':
            raise ValueError('Unexpected source of dynamic test parameter')
    return True


def qualify(identities, revision):
    rows=[]
    for task in tasks():
        if identities and task['id'] not in identities:
            continue
        records={}
        for name,kwargs in [('public',{'public':True}),('base',{}),('reference',{'reference':True})]:
            records[name]=grade(task,task['id']+'-'+revision+'-'+name,**kwargs)
            print(json.dumps({'task':task['id'],'check':name,'success':records[name]['success'],
                              'counts':records[name]['counts'],'seconds':records[name]['seconds']}),flush=True)
        rows.append(assess(task,records))
    write(RUN/'qualification'/(revision+'.json'),{'recorded_utc':now(),'tasks':rows,'passed':all(r['passed'] for r in rows)})
    return all(row['passed'] for row in rows)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',nargs='*')
    parser.add_argument('--revision',required=True)
    args=parser.parse_args()
    raise SystemExit(0 if qualify(args.only,args.revision) else 1)

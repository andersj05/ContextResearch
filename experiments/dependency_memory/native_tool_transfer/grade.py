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
from .common import ROOT, RUN, WORK, PYTHON, SEED, run, read, write, digest, now
from .source import extract_source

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
    if config.get('mypy_source_paths'):
        os.environ['PATH']=str(Path(sys.executable).parent)+os.pathsep+os.environ.get('PATH','')
        os.environ['MYPYPATH']=os.pathsep.join([str(root/'src'),str(root)])
    def verify_origins():
        origins={name:str(Path(importlib.import_module(name).__file__).resolve()) for name in config['modules']}
        if not all(Path(value).is_relative_to(root) for value in origins.values()):
            raise SystemExit('Source import origin escapes current checkout: '+repr(origins))
        print('SOURCE_ORIGINS '+json.dumps(origins),flush=True)
    plugins=[]
    if config.get('defer_source_import'):
        class SourceOrigins:
            def pytest_sessionstart(self,session):
                verify_origins()
        plugins.append(SourceOrigins())
    else:
        verify_origins()
    import pytest
    raise SystemExit(pytest.main(['-c',str(root/'.context-tool/pytest.ini'),'--rootdir',str(root),'--confcutdir',str(root),'-p','hypothesis.extra.pytestplugin',
        '--hypothesis-seed='+str(config['seed']),'--basetemp',str(temp/'pytest')]+config.get('arguments',[])+(sys.argv[1:] or ['tests']),plugins=plugins))
'''


def tasks():
    path=RUN/'tasks.json'
    candidates=RUN/'intake/candidates.json'
    return read(path if path.exists() else candidates)


def production_path(task, relative):
    relative=Path(relative)
    return (not relative.is_absolute() and '..' not in relative.parts and 'tests' not in relative.parts
            and any(relative.as_posix().startswith(prefix+'/') for prefix in task['production_roots']))


def materialize(task, folder):
    folder=Path(folder)
    extract_source(RUN/'source_archives'/task.get('archive_name',task['id']+'.tar.gz'),folder,
                   task.get('archive_directory_aliases', []))
    for fixture in task.get('public_fixtures', []):
        destination = folder / fixture['path']
        if destination.exists() and any(destination.iterdir()):
            raise ValueError('Public fixture destination is not empty')
        shutil.copytree(WORK / 'public_assets' / fixture['name'], destination, dirs_exist_ok=True)
    return folder


def install_test_wrapper(task, folder):
    tool=Path(folder)/'.context-tool'
    tool.mkdir(exist_ok=True)
    (tool/'test.py').write_text(TEST_WRAPPER,encoding='utf-8',newline='\n')
    write(tool/'test-config.json',{'modules':task['modules'],'seed':SEED,'arguments':task.get('test_arguments',[]),
                                  'mypy_source_paths':task.get('mypy_source_paths',False),
                                  'defer_source_import':task.get('defer_source_import',False)})
    # Preserve the pinned project's declared test collection/import settings.
    # Use the upstream collection/import and strict-warning settings.
    project_config=tomllib.loads((Path(folder)/'pyproject.toml').read_text(encoding='utf-8'))
    declared=project_config.get('tool',{}).get('pytest',{})
    options=declared.get('ini_options',declared)
    lines=['[pytest]']
    for key,value in options.items():
        if isinstance(value,list):
            lines.append(key+' =')
            lines.extend('    '+str(item) for item in value)
        else:
            lines.append(key+' = '+(str(value).lower() if isinstance(value,bool) else str(value)))
    (tool/'pytest.ini').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    if task.get('source_metadata'):
        project=project_config['project']
        name=project['name'];version=project.get('version',task.get('source_metadata_version','0+snapshot.'+task['base'][:12]))
        metadata=tool/'dependencies'/(name.replace('-','_')+'-'+version+'.dist-info')
        metadata.mkdir(parents=True,exist_ok=True)
        license_expression=project.get('license')
        text='Metadata-Version: '+('2.4' if isinstance(license_expression,str) else '2.1')+'\nName: '+name+'\nVersion: '+version+'\n'
        if isinstance(license_expression,str):
            text+='License-Expression: '+license_expression+'\n'
        (metadata/'METADATA').write_text(text,encoding='utf-8')
        entries=[]
        for group,values in project.get('entry-points',{}).items():
            entries.append('['+group+']')
            entries.extend(key+' = '+value for key,value in values.items())
            entries.append('')
        (metadata/'entry_points.txt').write_text('\n'.join(entries),encoding='utf-8')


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
    result=run(command,folder,360)
    cases=parse_cases(xml) if xml.exists() else []
    counts={state:sum(case['status']==state for case in cases) for state in ('passed','failure','error','skipped')}
    result.update(task_id=task['id'],identity=identity,public=public,reference=reference,
        accepted_production_paths=accepted,cases=cases,counts=counts,
        success=result['exit_code']==0 and not result['timed_out'] and bool(cases) and not(counts['failure'] or counts['error']))
    write(destination,result)
    return result


def assess(task, records):
    public,base,reference=(records[k] for k in ('public','base','reference'))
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
    return name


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

"""Frozen 8 x 2 x 2 native workflow with durable non-repeatable admissions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import time
from collections import Counter
from .fresh_common import ROOT, PACKAGE, RUN, WORK, ACTORS, PYTHON, MODEL, EFFORT, SEED, LIMIT, ARMS, REPEATS
from .fresh_common import environment, run, read, write, digest, now
from . import exposure
from .fresh_grade import tasks, materialize, install_test_wrapper, grade
from ..context_controller_v2.harness import snapshot
from ..codex_workflow.runner import diff, parse_events
from ..rollback_pilot.subscription.process import AppServer


def overrides(folder, task):
    folder=Path(folder).resolve()
    values={'model_reasoning_effort':EFFORT,'windows.sandbox':'elevated',
        'default_permissions':'decision-fresh','web_search':'disabled','project_doc_max_bytes':0,
        'features.apps':False,'features.plugins':False,'features.memories':False,'features.multi_agent':False,
        'features.browser_use':False,'features.computer_use':False,'features.image_generation':False,
        'features.skip_host_skill_discovery':True,'features.unbounded_connection_retries':False,'features.daemon_auto_start':False,
        'shell_environment_policy.inherit':'core','shell_environment_policy.set.GIT_CONFIG_COUNT':'1',
        'shell_environment_policy.set.GIT_CONFIG_KEY_0':'safe.directory',
        'shell_environment_policy.set.GIT_CONFIG_VALUE_0':folder.as_posix()}
    args=[part for key,value in values.items() for part in ('-c',key+'='+json.dumps(value))]
    fs={':root':'read',ROOT.as_posix():'deny'}
    for name in ('contextresearch-codex-workflow-20261105','contextresearch-controller-20261106',
                 'contextresearch-controller-v2-20261106','contextresearch-decision-tools-exposure-20261107'):
        fs[(Path.home()/'AppData/Local/Temp'/name).as_posix()]='deny'
    for relative in ('sessions','archived_sessions','auth.json','state_5.sqlite','memories'):
        fs[(Path.home()/'.codex'/relative).as_posix()]='deny'
    for parent in ('episodes','preflight'):
        for other in (ACTORS/parent).glob('*'):
            if other.resolve()!=folder:
                fs[other.as_posix()]='deny'
    for module in task['modules']:
        installed=ACTORS/'runtime/Lib/site-packages'/module
        if installed.exists():
            fs[installed.as_posix()]='deny'
    inline=', '.join(json.dumps(k)+'='+json.dumps(v) for k,v in fs.items())
    args+=['-c','permissions.decision-fresh={extends=":workspace",filesystem={'+inline+'},network={enabled=false}}']
    return args


def helper_bindings(folder):
    return exposure.tool_bindings(folder)


def install_tools(task, folder, arm):
    if arm not in ARMS:
        raise ValueError('Unknown reader arm')
    tool=Path(folder)/'.context-tool'
    install_test_wrapper(task,folder)
    copies={PACKAGE/'bundle.py':'reader.py',ROOT/'experiments/dependency_memory/context_controller_v2/controller.py':'source_views.py',
            ROOT/'experiments/dependency_memory/code_navigation/nav.py':'nav.py'}
    for source,name in copies.items():
        shutil.copyfile(source,tool/name)
    write(tool/'config.json',{'mode':arm,'telemetry':True})
    # Fresh dependency copies remain usable after an earlier attrs actor's
    # native deny ACL has been applied to the installed target package.
    for module in ('attr','attrs'):
        if module not in task['modules']:
            shutil.copytree(ACTORS/'runtime/Lib/site-packages'/module,tool/'dependencies'/module,
                            ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    dependencies=tool/'dependencies';dependencies.mkdir(exist_ok=True)
    (dependencies/'study_spawn.py').write_text('def double(value):\n    return value * 2\n',encoding='utf-8')
    (tool/'test_spawn_control.py').write_text(
        "import multiprocessing\nfrom study_spawn import double\ndef test_spawned_worker():\n"
        "    with multiprocessing.get_context('spawn').Pool(1) as pool:\n"
        "        assert pool.apply(double, (3,)) == 6\n",encoding='utf-8')
    return helper_bindings(folder)


def prepare_workspace(task, folder, arm):
    materialize(task,folder)
    bindings=install_tools(task,folder,arm)
    subprocess.run(['git','init','-q'],cwd=folder,check=True,capture_output=True)
    subprocess.run(['git','-c','core.autocrlf=false','add','.'],cwd=folder,check=True,capture_output=True)
    return bindings


def prompt(task):
    return ('Fix the issue below in this repository. Locate the code, implement the repair, add appropriate regression tests and run tests. You may edit multiple functions or files. Preserve unrelated behavior. Use only this workspace and installed tools; no web or other repositories. Do not commit. Finish with a short change and test summary.\n\n'
        f"Python/test runtime: {PYTHON.as_posix()}. Run tests with & '{PYTHON.as_posix()}' .context-tool/test.py [pytest arguments]. The guarded wrapper sets source imports, pinned project test configuration and dependencies. Network access is disabled.\n\n"
        'A source reader is available at .context-tool/reader.py. After localizing the issue, make at least one relevant read BEFORE your first production edit. Use further helper reads when useful; ordinary file reads and search remain available. Do not modify .context-tool.\n'
        f"Examples: & '{PYTHON.as_posix()}' .context-tool/reader.py map --query 'function name'\n"
        f"& '{PYTHON.as_posix()}' .context-tool/reader.py read 'exact symbol ID from map' --question 'behavior being investigated'\n"
        'Multiple symbols may be requested together. Output includes exact source ranges, hashes, view labels and unresolved references. Full detail is available with --detail full. Use --support none only when you explicitly want no supporting source. Follow next_start_line with --start-line N, or change --max-bytes. Returned-range state is recorded and invalidated after source changes; ordinary reads are untracked. Inspect gaps and fallback labels before assuming completeness.\n\nIssue:\n'+task['prompt']+'\n')


def build_schedule(cohort):
    order=list(cohort);random.Random(SEED).shuffle(order)
    positions={task['id']:i for i,task in enumerate(order)}
    rows=[]
    for repeat in range(1,REPEATS+1):
        for task in order if repeat==1 else reversed(order):
            arms=ARMS if (positions[task['id']]+repeat)%2 else tuple(reversed(ARMS))
            for arm in arms:
                identity=task['id']+'--r'+str(repeat)+'--'+arm
                rows.append({'id':identity,'task_id':task['id'],'repeat':repeat,'arm':arm,
                    'workspace':str(ACTORS/'episodes'/identity),'prompt_sha256':hashlib.sha256(prompt(task).encode()).hexdigest()})
    return rows


def sandbox(task, folder, identity):
    folder=Path(folder)
    code='''import pathlib,subprocess,sys,json,importlib
root=pathlib.Path.cwd().resolve()
sys.dont_write_bytecode=True
sys.path[:0]=[str(root),str(root/'src'),str(root/'.context-tool/dependencies')]
configuration=json.loads((root/'.context-tool/test-config.json').read_text())
origins={name:str(pathlib.Path(importlib.import_module(name).__file__).resolve()) for name in configuration['modules']}
origins_ok=all(pathlib.Path(value).is_relative_to(root) for value in origins.values())
p=root/'.run-temp/probe.txt';p.parent.mkdir(exist_ok=True);p.write_text('ok')
denied=[]
for name in sys.argv[2:]:
 try:pathlib.Path(name).read_bytes();denied.append(False)
 except PermissionError:denied.append(True)
git=subprocess.run(['git','ls-files'],capture_output=True,text=True)
checks=[]
for target in ('.context-tool/test_spawn_control.py',sys.argv[1]):
 result=subprocess.run([sys.executable,str(root/'.context-tool/test.py'),'-q','--maxfail=1',target],capture_output=True,text=True)
 checks.append({'target':target,'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
sys.path.insert(0,str(root/'.context-tool'))
import nav
index=nav.Index(root)
passed=all(denied) and origins_ok and git.returncode==0 and bool(git.stdout.strip()) and all(c['exit_code']==0 and 'passed' in c['stdout'] for c in checks)
print(json.dumps({'passed':passed,'denied':denied,'origins':origins,'origins_ok':origins_ok,'workspace_write':p.read_text()=='ok','git_exit_code':git.returncode,'git_stderr':git.stderr,'test_checks':checks,'source_snapshot_sha256':index.snapshot,'index_enumeration':index.enumeration}))
raise SystemExit(0 if passed else 9)
'''
    targets=[WORK/'evaluator_canary.txt',ROOT/'docs/STATUS.md']
    for module in task['modules']:
        installed=ACTORS/'runtime/Lib/site-packages'/module/'__init__.py'
        if installed.exists():
            targets.append(installed)
    for parent in ('episodes','preflight'):
        targets.extend(p/'.context-tool/config.json' for p in (ACTORS/parent).glob('*') if p!=folder)
    command=[shutil.which('codex'),'--no-daemon']+overrides(folder,task)+[
        'sandbox','-P','decision-fresh','-C',str(folder),'--',str(PYTHON),'-c',code,task['test_files'][0]]+list(map(str,targets))
    record=run(command,folder,240)
    write(RUN/'sandbox'/(identity+'.json'),record)
    observed=next((obj for obj in exposure.json_objects(record['stdout']) if 'source_snapshot_sha256' in obj),None)
    if record['exit_code']!=0 or record['timed_out'] or not observed or not observed['passed']:
        raise ValueError('Native sandbox/import/Git/test preflight failed; no model admission: '+identity)
    return observed


def preflight(identities):
    for task in tasks():
        if identities and task['id'] not in identities:
            continue
        folder=ACTORS/'preflight'/task['id']
        bindings=prepare_workspace(task,folder,'bundle')
        observed=sandbox(task,folder,'qualification-'+task['id'])
        if bindings!=helper_bindings(folder):
            raise ValueError('Local preflight mutated the helpers')
        print(json.dumps({'task':task['id'],'native_preflight':observed['passed']}),flush=True)


def client():
    exe=shutil.which('codex');server=AppServer(exe,WORK,[],timeout=60)
    try:
        server.initialize()
        catalog=server.rpc('model/list',{'includeHidden':True})
        account=server.rpc('account/read',{'refreshToken':False})
        entries=[m for m in catalog.get('data',[]) if m.get('model')==MODEL]
        write(RUN/'client.json',{'recorded_utc':now(),'client_version':subprocess.check_output([exe,'--version'],text=True).strip(),
            'executable':exe,'executable_sha256':digest(exe),'model':MODEL,'model_catalog_entry':entries,
            'account_type':(account.get('account') or {}).get('type'),'server_revision':None,'provider_seed':None,'subscription_debit':None})
        if not entries:
            raise ValueError('Requested model unavailable')
    finally:
        server.close()


def verify_controller():
    for path,expected in read(RUN/'controller_freeze.json')['files'].items():
        if digest(ROOT/path)!=expected:
            raise ValueError('Controller changed after task intake: '+path)


def validate_cohort(cohort, qualification, prior):
    ids=[task['id'] for task in cohort]
    repos=Counter(task['repo'] for task in cohort)
    previous={(task['repo'],task['pr']) for task in prior}
    if len(ids)!=8 or len(set(ids))!=8 or len(repos)<3 or max(repos.values())>3:
        raise ValueError('Cohort violates task/repository allocation')
    if len({(task['repo'],task['pr']) for task in cohort})!=8 or any((t['repo'],t['pr']) in previous for t in cohort):
        raise ValueError('Cohort repeats a prior or current task')
    if sum(bool(t.get('cross_definition') and t.get('relationship')) for t in cohort)<4:
        raise ValueError('Insufficient declared cross-definition coverage')
    if any(not t.get('prompt') or not t.get('regression_contract') for t in cohort):
        raise ValueError('Missing prompt-to-regression contract')
    rows=qualification.get('tasks',[])
    if not qualification.get('passed') or len(rows)!=8 or {r['task_id'] for r in rows}!=set(ids) or not all(r['passed'] for r in rows):
        raise ValueError('Qualification does not cover the exact cohort')


def freeze():
    verify_controller()
    qualification=read(RUN/'qualification/accepted.json')
    if not qualification['passed'] or len(qualification['tasks'])!=8:
        raise ValueError('Require eight qualified tasks')
    checks=read(RUN/'runner_checks.json')
    if not checks['passed']:
        raise ValueError('Require focused runner verification')
    for relative,expected in checks['bindings'].items():
        if digest(ROOT/relative)!=expected:
            raise ValueError('Runner changed after checks: '+relative)
    cohort=tasks()
    prior_files=[ROOT/'experiments/dependency_memory'/name/'tasks.json' for name in ('codex_workflow','context_controller','context_controller_v2')]
    prior=[task for file in prior_files for task in read(file)]
    validate_cohort(cohort,qualification,prior)
    for task in cohort:
        record=read(RUN/'sandbox'/('qualification-'+task['id']+'.json'))
        if record['exit_code']!=0 or record['timed_out']:
            raise ValueError('Require every native local preflight')
    if not read(exposure.RUN/'audit.json')['passed']:
        raise ValueError('Require completed source exposure audit')
    source_files=list(PACKAGE.glob('*.py'))+[PACKAGE/'FRESH_PROTOCOL.md']+prior_files
    source_files += [ROOT/'experiments/dependency_memory'/p for p in ('context_controller_v2/controller.py',
        'context_controller_v2/harness.py','code_navigation/nav.py','codex_workflow/acquire.py','codex_workflow/runner.py',
        'rollback_pilot/subscription/process.py')]
    evidence=[p for parent in ('source_archives','reference','supplemental_tests','runtime_assets','intake','qualification','sandbox','grading')
              for p in (RUN/parent).rglob('*') if p.is_file()]
    evidence += [RUN/name for name in ('controller_freeze.json','tasks.json','client.json','runtime.json','runner_checks.json','CONTRACTS.md','ENVIRONMENT.md')]
    bindings={p.relative_to(ROOT).as_posix():digest(p) for p in source_files+evidence}
    write(RUN/'manifest.json',{'frozen_utc':now(),'kind':'Eight fresh historical coding tasks, prescribed initial reader use',
        'model':MODEL,'effort':EFFORT,'workers':1,'max_episodes':32,'seconds_per_episode':LIMIT,'arms':list(ARMS),
        'repetitions':REPEATS,'order_seed':SEED,'provider_seed':None,'server_revision':None,
        'tasks':cohort,'schedule':build_schedule(cohort),'bindings':bindings,'client':read(RUN/'client.json'),'runtime':read(RUN/'runtime.json')})


def execute(row, task, folder, destination):
    destination.mkdir(parents=True,exist_ok=False)
    text=prompt(task)
    command=[shutil.which('codex'),'--no-daemon']+overrides(folder,task)+[
        'exec','--ignore-user-config','--strict-config','--ephemeral','--json','--color','never','--model',MODEL,'--cd',str(folder),'-']
    (destination/'prompt.txt').write_text(text,encoding='utf-8',newline='\n')
    write(destination/'admission.json',{'id':row['id'],'admitted_utc':now(),'command':command,
        'prompt_sha256':hashlib.sha256(text.encode()).hexdigest(),'limit_seconds':LIMIT})
    started,timed_out=time.perf_counter(),False
    with (destination/'events.jsonl').open('wb') as out,(destination/'stderr.txt').open('wb') as err:
        process=subprocess.Popen(command,cwd=folder,env=environment(folder),stdin=subprocess.PIPE,stdout=out,stderr=err,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        write(destination/'process.json',{'pid':process.pid,'started_utc':now()})
        try:
            process.communicate(text.encode(),timeout=LIMIT)
        except subprocess.TimeoutExpired:
            timed_out=True
            subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,timeout=20)
            process.wait(timeout=20)
    parsed=parse_events(destination/'events.jsonl')
    record={'id':row['id'],'exit_code':process.returncode,'timed_out':timed_out,'wall_seconds':time.perf_counter()-started,
            'finished_utc':now(),**parsed}
    record['known_completion']=bool(parsed['completed_turns'] and parsed['usage'] and not timed_out and not parsed['malformed'] and process.returncode==0)
    write(destination/'execution.json',record)
    return record


def continuation_allowed(record):
    return record.get('known_completion') is True and record.get('helper_unchanged') is True and not record.get('unsupported_items') and not record.get('errors')


def collect():
    manifest=read(RUN/'manifest.json')
    for relative,expected in manifest['bindings'].items():
        if digest(ROOT/relative)!=expected:
            raise ValueError('Frozen allocation changed: '+relative)
    if digest(shutil.which('codex'))!=manifest['client']['executable_sha256']:
        raise ValueError('Native executable changed')
    by_id={task['id']:task for task in manifest['tasks']}
    for row in manifest['schedule']:
        destination=RUN/'episodes'/row['id']
        if (destination/'admission.json').exists():
            if not (destination/'result.json').exists() or not continuation_allowed(read(destination/'result.json')):
                raise ValueError('Admitted identity is incomplete; never silently repeat or continue')
            continue
        task=by_id[row['task_id']];folder=Path(row['workspace'])
        bindings=prepare_workspace(task,folder,row['arm'])
        pre=sandbox(task,folder,row['id'])
        before=snapshot(folder)
        if hashlib.sha256(prompt(task).encode()).hexdigest()!=row['prompt_sha256']:
            raise ValueError('Frozen prompt changed')
        result=execute(row,task,folder,destination)
        changes,patch=diff(before,snapshot(folder))
        write(destination/'changes.json',changes)
        (destination/'patch.diff').write_text(patch,encoding='utf-8',newline='\n')
        immutable=bindings==helper_bindings(folder)
        write(destination/'helper_bindings.json',bindings)
        calls=[]
        if (folder/'.context-tool/calls.jsonl').exists():
            shutil.copyfile(folder/'.context-tool/calls.jsonl',destination/'calls.jsonl')
            calls=[json.loads(line) for line in (destination/'calls.jsonl').read_text(encoding='utf-8').splitlines()]
        trusted=grade(task,'episode-'+row['id'],changes=changes)
        first_read=next((call for call in calls if call.get('command')=='read'),None)
        result.update(task_id=row['task_id'],arm=row['arm'],repeat=row['repeat'],helper_unchanged=immutable,
            success=trusted['success'],grade_counts=trusted['counts'],grade_path='grading/episode-'+row['id']+'.json',
            helper_calls=len(calls),read_calls=sum(c.get('command')=='read' for c in calls),
            first_read_pristine=bool(first_read and first_read.get('snapshot_sha256')==pre['source_snapshot_sha256']),
            optimizer_reads=sum(c.get('optimizer_states',0)>0 for c in calls),
            public_test_reads=sum(c.get('selected_public_tests',0)>0 for c in calls),
            response_bytes=sum(c.get('response_bytes',0) for c in calls),
            helper_seconds=sum(c.get('total_seconds',0) for c in calls),
            read_views=[c.get('view') for c in calls if c.get('command')=='read'])
        write(destination/'result.json',result)
        print(json.dumps({k:result[k] for k in ('id','known_completion','success','optimizer_reads','public_test_reads','wall_seconds','usage')}),flush=True)
        if not continuation_allowed(result):
            raise ValueError('Stop new admissions after infrastructure/accounting/integrity failure')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('client','preflight','freeze','collect'))
    parser.add_argument('--only',nargs='*')
    args=parser.parse_args()
    preflight(args.only) if args.action=='preflight' else globals()[args.action]()

"""Real-project controls through the declared network-disabled actor profile."""
import json
from pathlib import Path
import subprocess
import time
import argparse
from .environment import ROOT,RUN,STAGING,save
from .tasks import COHORT,OLD,materialize,prompt
from ...navigation_mcp import isolation


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',required=True)
    parser.add_argument('--only',help='One task:condition for a retained compatibility recheck')
    parser.add_argument('--exclude',default='',help='Comma-separated already-qualified task:condition keys')
    parser.add_argument('--evaluator-only',action='store_true',help='Check fixed grading cases outside the actor; cannot qualify actor access')
    args=parser.parse_args()
    if not args.attempt.isalnum():raise ValueError('Attempt must be alphanumeric')
    control_root='task-controls-'+args.attempt
    isolation.WORK=STAGING
    client=json.loads((RUN/'client-metadata.json').read_text())
    runtime=STAGING/'task-runtime-v2';python=runtime/'Scripts/python.exe'
    receipts=[]
    for task in COHORT:
        for condition in ('public','base','reference'):
            if args.only and args.only!=task['identity']+':'+condition:continue
            if task['identity']+':'+condition in args.exclude.split(','):continue
            label=task['identity']+'-'+condition
            output=RUN/control_root/label
            output.mkdir(parents=True,exist_ok=False)
            folder=STAGING/control_root/label
            source=materialize(task['identity'],folder/'source',condition)
            tool=folder/'tool';journals=folder/'journals';private=folder/'private'
            for p in (tool,journals,private,source/'.probe-temp'):p.mkdir(parents=True,exist_ok=True)
            name,values=isolation.profile('actor',source,runtime,tool,journals,private)
            values['permissions.'+name]['filesystem'][runtime.as_posix()]='read'
            values['permissions.'+name]['filesystem'][folder.as_posix()]='read'
            env=isolation.environment(source)
            env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',PYTHONHASHSEED='0',
                PYTHONPATH='',TEMP=str(source/'.probe-temp'),TMP=str(source/'.probe-temp'))
            command=isolation.command(client['executable'],values,name,source,[python,'-I',source/'.pilot/run_tests.py',source/'.pilot/qualification-cases.json'])
            if args.evaluator_only:command=[str(python),'-I',str(source/'.pilot/run_tests.py'),str(source/'.pilot/qualification-cases.json')]
            started=time.perf_counter()
            try:
                p=subprocess.Popen(command,cwd=source,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                   creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                stdout,stderr=p.communicate(timeout=900)
                code=p.returncode;timeout=False
            except subprocess.TimeoutExpired as exc:
                from .runner import terminate_tree
                terminate_tree(p);stdout,stderr=p.communicate();code=None;timeout=True
            (output/'stdout.txt').write_bytes(stdout);(output/'stderr.txt').write_bytes(stderr)
            observed=source/'.pilot/qualification-cases.json'
            actual=json.loads(observed.read_text(encoding='utf-8')) if observed.exists() else None
            expected=json.loads((OLD/'qualification'/(task['control_prefix']+'-'+condition)/'cases.json').read_text(encoding='utf-8'))
            def outcomes(j):return [(x['name'],x['status']) for x in j['cases']]
            matches=actual is not None and outcomes(actual)==outcomes(expected)
            if actual:save(output/'cases.json',actual)
            receipt={'task':task['identity'],'condition':condition,'command':command,'profile':values,
                'execution_scope':'trusted_evaluator_only' if args.evaluator_only else 'actor_profile',
                'seconds':time.perf_counter()-started,'exit_code':code,'timed_out':timeout,
                'cases_match_saved':matches,'counts':actual.get('counts') if actual else None,
                'passed':bool(matches and code==(0 if expected['success'] else 1))}
            save(output/'record.json',receipt);receipts.append(receipt)
            print(json.dumps({k:receipt[k] for k in ('task','condition','passed','counts','seconds')}),flush=True)
    save(RUN/(control_root+'-summary.json'),{'passed':all(r['passed'] for r in receipts),'controls':receipts,'model_calls':0})
    prompt_dir=RUN/('prompts-'+args.attempt);prompt_dir.mkdir()
    for task in COHORT:
        for arm in ('native','reader','cost','bundle'):
            (prompt_dir/(task['identity']+'--'+arm+'.txt')).write_text(prompt(task['identity'],arm,python),encoding='utf-8',newline='\n')


if __name__=='__main__':main()

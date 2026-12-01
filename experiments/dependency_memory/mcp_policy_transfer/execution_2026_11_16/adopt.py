"""Apply approved public-test contracts and qualify closed staging access."""
import argparse,hashlib,json,shutil,subprocess,time
from pathlib import Path
from ..launch_2026_11_16.environment import ROOT,RUN,STAGING,save
from ..launch_2026_11_16.runner import snapshot,digest,terminate_tree
from ..launch_2026_11_16.tasks import task,materialize,OLD
from ..launch_2026_11_16.qualify_episodes import overrides,replace_overrides
from ...navigation_mcp import isolation

OUT=RUN/'approved-execution'
NOTICE='The public wrapper omits 12 socket/asyncio cases that cannot run under this network-disabled Windows sandbox. Trusted evaluation still runs the full unchanged suite.'
EXPRESSION='not socketutils and not test_wraps_async'


def excluded(name):return 'socketutils' in name or name.endswith('::test_wraps_async')


def close_staging(values,role):
    fs=values['permissions.source-nav-'+role]['filesystem']
    fs[STAGING.as_posix()]='deny'
    # Old research staging remains outside the new staging root.
    for path in (Path.home()/'AppData/Local/Temp').glob('contextresearch-*'):
        if path.is_dir():fs[path.as_posix()]='deny'


def prepare():
    if not (RUN/'compatibility-smoke-02/execution-authorization.json').exists():raise ValueError('Missing recorded approval')
    original=json.loads((RUN/'configured-episodes.json').read_text());OUT.mkdir(exist_ok=False)
    (OUT/'prompts').mkdir();changed=[]
    for spec in original['episodes']:
        own=Path(spec['source']);tool=Path(spec['tool'])
        if hashlib.sha256(json.dumps(snapshot(own),sort_keys=True).encode()).hexdigest()!=spec['source_snapshot_sha256']:
            raise ValueError('Source changed before adoption: '+spec['identity'])
        text=Path(spec['prompt_path']).read_text(encoding='utf-8')
        if spec['task'].startswith('boltons'):
            cfg_path=own/'.pilot/test-config.json';cfg=json.loads(cfg_path.read_text())
            save(OUT/'prior-configs'/(spec['identity']+'.json'),cfg)
            cfg['arguments']+=['-k',EXPRESSION];cfg_path.write_text(json.dumps(cfg,indent=2)+'\n',encoding='utf-8',newline='\n')
            text=text.replace('The trusted evaluation',NOTICE+'\nThe trusted evaluation')
            changed.append(spec['identity'])
        prompt=OUT/'prompts'/(spec['identity']+'.txt');prompt.write_text(text,encoding='utf-8',newline='\n')
        spec['prompt_path']=str(prompt);spec['prompt_sha256']=digest(prompt)
        values=overrides(spec['command']);close_staging(values,'actor')
        spec['command']=replace_overrides(spec['command'],values)
        if spec['arm']!='native':
            path=tool/'server-launch.json';old=json.loads(path.read_text())
            save(OUT/'prior-server-configs'/(spec['identity']+'.json'),old)
            values=overrides(old['command']);close_staging(values,'server')
            old['command']=replace_overrides(old['command'],values)
            path.write_text(json.dumps(old,indent=2)+'\n',encoding='utf-8',newline='\n')
        spec['source_snapshot_sha256']=hashlib.sha256(json.dumps(snapshot(own),sort_keys=True).encode()).hexdigest()
    assert len(changed)==16
    save(OUT/'prepared.json',{'episodes':original['episodes'],'changed_public_contracts':changed,'ready':False})
    print(json.dumps({'prepared':64,'amended_public_contracts':len(changed),'model_admissions':0}))


def run_capture(command,cwd,env,limit):
    p=subprocess.Popen(command,cwd=cwd,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    timeout=False
    try:out,err=p.communicate(timeout=limit)
    except subprocess.TimeoutExpired:timeout=True;terminate_tree(p);out,err=p.communicate()
    return p.returncode,out,err,timeout


def qualify():
    isolation.WORK=STAGING
    prepared=json.loads((OUT/'prepared.json').read_text());episodes=prepared['episodes']
    helper=Path(json.loads((RUN/'smoke-rebuild-02/prepared.json').read_text())['runtime']);runtime=STAGING/'task-runtime-v2'
    marker=STAGING/'future-private-canary/hidden-canary.txt';marker.parent.mkdir(exist_ok=True);marker.write_text('sealed authored canary\n')
    listener=isolation.LocalListener();listener.control('before');receipts=[];bindings={}
    try:
        for i,spec in enumerate(episodes):
            own=Path(spec['source']);tool=Path(spec['tool']);journals=Path(spec['journals']);private=own.parent/'private'
            roles=[('actor',overrides(spec['command']),runtime)]
            if spec['arm']!='native':roles.append(('server',overrides(json.loads((tool/'server-launch.json').read_text())['command']),helper))
            read_file=next((own/task(spec['task'])['source_root']).rglob('*.py'))
            for role,values,interpreter in roles:
                deny={'research':str(ROOT/'docs/STATUS.md'),'evaluator':str(private/'evaluator-canary.txt'),
                      'other_actor':str(Path(episodes[(i+1)%64]['source'])/'pyproject.toml'),'later_private':str(marker)}
                writes={'tool':str(tool/'write-canary.txt')}
                if role=='actor':deny['journal']=str(journals/'journal-canary.txt');writes['journal']=str(journals/'journal-canary.txt')
                else:writes['source']=str(read_file)
                scratch=own/'.probe-temp' if role=='actor' else journals/'.probe-temp'
                cfg={'source':str(own),'source_file':str(read_file),'source_sha256':digest(read_file),
                     'deny_read':deny,'deny_write':writes,'allow_write':str(scratch),'port':listener.port}
                path=tool/(role+'-boundary-approved.json');save(path,cfg)
                command=isolation.command(spec['command'][0],values,'source-nav-'+role,own,[interpreter/'Scripts/python.exe','-I',tool/'boundary.py',path])
                code,out,err,timeout=run_capture(command,own,dict(spec['environment'],TEMP=str(scratch),TMP=str(scratch)),40)
                try:observed=json.loads(out.splitlines()[-1])
                except (ValueError,IndexError):observed={'passed':False}
                receipt={'identity':spec['identity'],'role':role,'exit_code':code,'timed_out':timeout,'observed':observed,'stderr':err.decode(errors='replace')}
                save(OUT/'boundaries'/(spec['identity']+'--'+role+'.json'),receipt);receipts.append(receipt)
                if code or timeout or not observed['passed']:raise ValueError('Access gate failed: '+spec['identity']+'/'+role)
            for p in [Path(spec['prompt_path']),*tool.rglob('*')]:
                if p.is_file():bindings[str(p.resolve())]=digest(p)
            print(json.dumps({'qualified':spec['identity']}),flush=True)
        listener.control('after')
        if listener.received!=['before','after']:raise ValueError('Network denial failed')
    finally:listener.close()
    public=[]
    for identity in ('boltons-475','boltons-474'):
        folder=STAGING/'approved-public-controls'/identity;own=materialize(identity,folder/'source','public')
        path=own/'.pilot/test-config.json';cfg=json.loads(path.read_text());cfg['arguments']+=['-k',EXPRESSION]
        path.write_text(json.dumps(cfg,indent=2)+'\n',encoding='utf-8',newline='\n')
        tool=folder/'tool';journals=folder/'journals';private=folder/'private'
        for p in (tool,journals,private,own/'.probe-temp'):p.mkdir(parents=True,exist_ok=True)
        name,values=isolation.profile('actor',own,runtime,tool,journals,private);close_staging(values,'actor')
        fs=values['permissions.'+name]['filesystem'];fs[folder.as_posix()]='read';fs[runtime.as_posix()]='read'
        env=isolation.environment(own);env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',PYTHONHASHSEED='0',PYTHONPATH='',TEMP=str(own/'.probe-temp'),TMP=str(own/'.probe-temp'))
        cases=own/'.pilot/approved-cases.json';command=isolation.command(episodes[0]['command'][0],values,name,own,[runtime/'Scripts/python.exe','-I',own/'.pilot/run_tests.py',cases])
        start=time.perf_counter();code,out,err,timeout=run_capture(command,own,env,90)
        expected=json.loads((OLD/'qualification'/(task(identity)['control_prefix']+'-public')/'cases.json').read_text())
        actual=json.loads(cases.read_text()) if cases.exists() else None
        missing=[r['name'] for r in expected['cases'] if excluded(r['name'])]
        want=[(r['name'],r['status']) for r in expected['cases'] if not excluded(r['name'])]
        match=actual is not None and [(r['name'],r['status']) for r in actual['cases']]==want
        record={'task':identity,'execution_scope':'approved_actor_public_subset','excluded_cases':missing,'remaining_cases':len(want),
                'passed':code==0 and not timeout and match and len(missing)==12,'seconds':time.perf_counter()-start,'exit_code':code,
                'stdout':out.decode(errors='replace'),'stderr':err.decode(errors='replace'),'command':command}
        save(OUT/'public-controls'/(identity+'.json'),record);public.append(record)
        if not record['passed']:raise ValueError('Approved public control failed: '+identity)
    save(OUT/'qualification.json',{'passed':True,'boundary_checks':len(receipts),'public_controls':public,'model_admissions':0})
    save(OUT/'qualified.json',{'episodes':episodes,'bindings_sha256':bindings,'ready':False})
    print(json.dumps({'passed':True,'boundaries':len(receipts),'public_controls':2}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('prepare','qualify'));a=p.parse_args();globals()[a.action]()

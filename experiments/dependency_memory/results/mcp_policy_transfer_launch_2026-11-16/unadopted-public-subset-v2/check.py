"""Unadopted compatibility candidate: public socket cases unavailable, trusted suite intact."""
import json,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.environment import ROOT,RUN,STAGING,save
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.tasks import task,materialize,OLD
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.runner import terminate_tree
from experiments.dependency_memory.navigation_mcp import isolation

isolation.WORK=STAGING
client=json.loads((RUN/'client-metadata.json').read_text())
records=[]
for identity in ('boltons-475','boltons-474'):
    folder=STAGING/'unadopted-public-subset-v2'/identity
    source=materialize(identity,folder/'source','public')
    config_path=source/'.pilot/test-config.json';cfg=json.loads(config_path.read_text())
    cfg['arguments']+=['-k','not socketutils and not test_wraps_async'];config_path.write_text(json.dumps(cfg,indent=2)+'\n')
    runtime=STAGING/'task-runtime-v2';tool=folder/'tool';journals=folder/'journals';private=folder/'private'
    for p in (tool,journals,private,source/'.probe-temp'):p.mkdir(parents=True,exist_ok=True)
    name,values=isolation.profile('actor',source,runtime,tool,journals,private)
    values['permissions.'+name]['filesystem'][runtime.as_posix()]='read'
    values['permissions.'+name]['filesystem'][folder.as_posix()]='read'
    env=isolation.environment(source);env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',PYTHONHASHSEED='0',PYTHONPATH='',TEMP=str(source/'.probe-temp'),TMP=str(source/'.probe-temp'))
    cases_path=source/'.pilot/proposal-cases.json'
    command=isolation.command(client['executable'],values,name,source,[runtime/'Scripts/python.exe','-I',source/'.pilot/run_tests.py',cases_path])
    start=time.perf_counter();p=subprocess.Popen(command,cwd=source,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    timed_out=False
    try:out,err=p.communicate(timeout=90)
    except subprocess.TimeoutExpired:timed_out=True;terminate_tree(p);out,err=p.communicate()
    expected=json.loads((OLD/'qualification'/(task(identity)['control_prefix']+'-public')/'cases.json').read_text())
    actual=json.loads(cases_path.read_text()) if cases_path.exists() else None
    excluded=[r['name'] for r in expected['cases'] if 'socketutils' in r['name'] or r['name'].endswith('::test_wraps_async')]
    remaining=[(r['name'],r['status']) for r in expected['cases'] if r['name'] not in excluded]
    match=actual is not None and [(r['name'],r['status']) for r in actual['cases']]==remaining
    record={'task':identity,'adopted':False,'model_calls':0,'seconds':time.perf_counter()-start,'exit_code':p.returncode,'timed_out':timed_out,'excluded_public_cases':excluded,'remaining_cases':len(remaining),'exact_remaining_outcomes_match':match,'passed':bool(match and p.returncode==0),'command':command,'stdout':out.decode(errors='replace'),'stderr':err.decode(errors='replace')}
    save(RUN/'unadopted-public-subset-v2'/(identity+'.json'),record);records.append(record)
    print(json.dumps({k:record[k] for k in ('task','passed','remaining_cases','seconds')}),flush=True)
save(RUN/'unadopted-public-subset-v2/summary.json',{'adopted':False,'passed':all(r['passed'] for r in records),'model_calls':0,'records':records})

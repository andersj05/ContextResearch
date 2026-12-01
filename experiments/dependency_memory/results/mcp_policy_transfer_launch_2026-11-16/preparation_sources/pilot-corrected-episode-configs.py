import hashlib,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.environment import RUN,save
from experiments.dependency_memory.mcp_policy_transfer.compatibility_2026_11_16.prepare import corrected
prepared=json.loads((RUN/'qualified-episodes.json').read_text())
checks=[]
for spec in prepared['episodes']:
    command=spec['command'];overrides=[command[i+1] for i,x in enumerate(command[:-1]) if x=='-c']
    prefix=[command[0],'--no-daemon']+[p for v in corrected(overrides) for p in ('-c',v)]
    spec['command']=prefix+command[command.index('exec'):]
    check=prefix+['app-server','--strict-config','--print-startup-config']
    p=subprocess.run(check,cwd=spec['source'],stdin=subprocess.DEVNULL,capture_output=True,timeout=20,creationflags=subprocess.CREATE_NO_WINDOW)
    checks.append({'identity':spec['identity'],'exit_code':p.returncode,'stderr':p.stderr.decode(errors='replace'),
        'command_sha256':hashlib.sha256(json.dumps(spec['command']).encode()).hexdigest(),
        'stdout_sha256':hashlib.sha256(p.stdout).hexdigest()})
    if p.returncode:raise ValueError('Corrected configuration failed: '+spec['identity'])
prepared['ready']=False
prepared['scope']='Configuration-only compatibility candidate; public-test amendment and successful fresh smoke still required before final launch freeze.'
save(RUN/'configured-episodes.json',prepared)
save(RUN/'configured-episodes-checks.json',{'passed':True,'identities':64,'model_turns_requested':0,'checks':checks,
    'scope':'Explicit app-server startup-configuration validation, not native exec/model qualification.'})
print(json.dumps({'passed':True,'identities':64,'model_turns_requested':0,'launch_ready':False}))

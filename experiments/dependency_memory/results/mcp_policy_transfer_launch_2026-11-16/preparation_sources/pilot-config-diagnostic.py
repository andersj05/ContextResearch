import json,subprocess,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.environment import RUN,save
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.qualify_episodes import overrides
from experiments.dependency_memory.navigation_mcp.native_probe import toml
prepared=json.loads((RUN/'smoke-rebuild-02/prepared.json').read_text())
values=overrides(prepared['command']);exe=prepared['command'][0]
candidate=dict(values)
names=[]
for k in list(candidate):
    if k.startswith('mcp_servers.') and k.endswith('.enabled') and candidate[k] is False:
        name=k.removeprefix('mcp_servers.').removesuffix('.enabled');names.append(name)
        del candidate[k];candidate['mcp_servers.'+name]={'enabled':False,'command':'unused-disabled-pilot-server'}
rows=[]
for name,extra in [('partial_disabled',{'mcp_servers.pilot_disabled_transport_probe.enabled':False}),
                   ('complete_disabled',{'mcp_servers.pilot_disabled_transport_probe':{'enabled':False,'command':'unused-disabled-pilot-server'}}),
                   ('corrected_overrides',candidate)]:
    command=[exe,'--no-daemon']+[part for k,v in extra.items() for part in ('-c',k+'='+toml(v))]+['app-server','--strict-config','--print-startup-config']
    p=subprocess.run(command,cwd=prepared['source'],stdin=subprocess.DEVNULL,capture_output=True,timeout=30,creationflags=subprocess.CREATE_NO_WINDOW)
    rows.append({'check':name,'exit_code':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr':p.stderr.decode(errors='replace')})
    print(json.dumps(rows[-1]),flush=True)
save(RUN/'config-diagnostic.json',{'model_turns_requested':0,'command_kind':'app-server --print-startup-config; configuration validation only',
    'disabled_names':names,'checks':rows,'candidate_overrides':candidate,
    'scope':'Confirms required transport fields in disabled tables and validates corrected overrides. Does not prove corrected exec startup, MCP model use or authorize a new smoke identity.'})

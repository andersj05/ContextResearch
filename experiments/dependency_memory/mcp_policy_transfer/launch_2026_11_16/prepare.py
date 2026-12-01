"""Prepare exact actor workspaces and commands without admitting a model identity."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tomllib
from .environment import ROOT,RUN,STAGING,save
from .tasks import materialize,prompt
from .runner import digest,snapshot
from ...navigation_mcp import isolation,deployment,native_probe


def prepare():
    isolation.WORK=STAGING
    meta=json.loads((RUN/'client-metadata.json').read_text())
    smoke=json.loads((RUN/'smoke-rebuild-02/prepared.json').read_text())
    exe=meta['executable']; runtime=STAGING/'task-runtime-v2'; helper_runtime=Path(smoke['runtime'])
    smoke_values={}
    cmd=smoke['command']
    for i,arg in enumerate(cmd[:-1]):
        if arg=='-c':
            k,v=cmd[i+1].split('=',1);smoke_values[k]=tomllib.loads('v='+v)['v']
    schedule=json.loads((Path(__file__).parent.parent/'design_2026-11-16/SCHEDULE.json').read_text())['identities']
    # Create every sibling first so each actor's deny profile covers the complete allocation.
    for row in schedule:(STAGING/'episodes'/row['identity']).mkdir(parents=True,exist_ok=False)
    episodes=[];bindings={}
    for row in schedule:
        folder=STAGING/'episodes'/row['identity'];source=materialize(row['task'],folder/'source')
        tool,journals,private=(folder/n for n in ('tool','journals','private'))
        for p in (journals,private,source/'.probe-temp',journals/'.probe-temp'):p.mkdir(parents=True,exist_ok=True)
        env=isolation.environment(source)
        env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',
            GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_VALUE_0=source.as_posix(),
            TEMP=str(source/'.probe-temp'),TMP=str(source/'.probe-temp'))
        subprocess.run(['git','init','-q'],cwd=source,env=env,stdin=subprocess.DEVNULL,capture_output=True,check=True)
        subprocess.run(['git','-c','core.autocrlf=false','add','.'],cwd=source,env=env,stdin=subprocess.DEVNULL,capture_output=True,check=True)
        values={k:v for k,v in smoke_values.items() if not k.startswith(('permissions.','mcp_servers.'))}
        name,actor=isolation.profile('actor',source,runtime,tool,journals,private);values.update(actor)
        fs=values['permissions.'+name]['filesystem'];fs[runtime.as_posix()]='read';fs[helper_runtime.as_posix()]='read'
        fs[folder.as_posix()]='read'
        values['shell_environment_policy.set.GIT_CONFIG_VALUE_0']=source.as_posix()
        for key in ('TEMP','TMP'):values['shell_environment_policy.set.'+key]=str(source/'.probe-temp')
        for n in native_probe.configured_server_names(source):values['mcp_servers.'+n+'.enabled']=False
        if row['arm']!='native':
            deployed=deployment.deploy(tool,source,helper_runtime/'Scripts/python.exe',mode=row['arm'],journal_directory=journals,stdio_loop='blocking')
            server_name,server=isolation.profile('server',source,helper_runtime,tool,journals,private)
            server['permissions.'+server_name]['filesystem'][helper_runtime.as_posix()]='read'
            server['permissions.'+server_name]['filesystem'][folder.as_posix()]='read'
            startup=deployed['startup'];server_command=isolation.command(exe,server,server_name,source,[startup['command'],*startup['args']])
            relay=tool/'capture_sandbox_stderr.py';shutil.copyfile(Path(smoke['tool'])/relay.name,relay)
            server_env=dict(env,TEMP=str(journals/'.probe-temp'),TMP=str(journals/'.probe-temp'))
            # Serialize only known nonsensitive process bootstrap fields.
            allow={'PATH','SYSTEMROOT','SYSTEMDRIVE','WINDIR','COMSPEC','PATHEXT','LOCALAPPDATA','APPDATA','USERPROFILE','HOMEDRIVE','HOMEPATH','TEMP','TMP','TMPDIR'}
            server_env={k:v for k,v in server_env.items() if k.upper() in allow or k.startswith(('GIT_CONFIG_','PYTHON'))}
            launch_path=tool/'server-launch.json';save(launch_path,{'command':server_command,'source':str(source),'journals':str(journals),'environment':server_env})
            values['mcp_servers.source_navigation']={'command':str(helper_runtime/'Scripts/python.exe'),'args':['-I',str(relay),str(launch_path)],'cwd':str(tool),'required':True,'enabled':True,'startup_timeout_sec':30,'tool_timeout_sec':20,'default_tools_approval_mode':'auto'}
        else:tool.mkdir()
        text=prompt(row['task'],row['arm'],runtime/'Scripts/python.exe')
        prompt_path=RUN/'episode-prompts'/(row['identity']+'.txt');prompt_path.parent.mkdir(exist_ok=True)
        prompt_path.write_text(text,encoding='utf-8',newline='\n')
        command=[exe,'--no-daemon']+[x for k,v in values.items() for x in ('-c',k+'='+native_probe.toml(v))]+[
            'exec','--ignore-user-config','--strict-config','--ephemeral','--json','--color','never','--model','gpt-5.6-luna','--cd',str(source),'-']
        # Whitelisted environment; no credentials or account values enter the manifest.
        allow={'PATH','SYSTEMROOT','SYSTEMDRIVE','WINDIR','COMSPEC','PATHEXT','LOCALAPPDATA','APPDATA','USERPROFILE','HOMEDRIVE','HOMEPATH','TEMP','TMP','TMPDIR'}
        env={k:v for k,v in env.items() if k.upper() in allow or k.startswith(('GIT_CONFIG_','PYTHON'))}
        spec={**row,'source':str(source),'tool':str(tool),'journals':str(journals),'command':command,'environment':env,
            'prompt_path':str(prompt_path),'prompt_sha256':digest(prompt_path),'source_before':snapshot(source)}
        episodes.append(spec)
        for p in [prompt_path,*tool.rglob('*'),*(source/'.pilot').rglob('*')]:
            if p.is_file():bindings[str(p.resolve())]=digest(p)
    save(RUN/'prepared-episodes.json',{'episodes':episodes,'bindings_sha256':bindings,'model_admissions':0,'ready':False})
    print('Prepared 64 source-only workspaces and exact prompts; launch still gated.',flush=True)


if __name__=='__main__':prepare()

"""Apply pre-admission compatibility fixes and probe exact episode profiles."""
import hashlib,json,shutil,subprocess,tomllib
from pathlib import Path
from .environment import ROOT,RUN,STAGING,save
from .runner import snapshot,digest,terminate_tree
from .tasks import WRAPPER,task
from ...navigation_mcp import isolation,native_probe


def overrides(command):
    return {command[i+1].split('=',1)[0]:tomllib.loads('v='+command[i+1].split('=',1)[1])['v']
            for i,x in enumerate(command[:-1]) if x=='-c'}


def replace_overrides(command, values):
    out=[];i=0
    while i<len(command):
        if command[i]=='-c':
            key=command[i+1].split('=',1)[0];out+=['-c',key+'='+native_probe.toml(values[key])];i+=2
        else:out.append(command[i]);i+=1
    return out


def main():
    prepared=json.loads((RUN/'prepared-episodes.json').read_text());episodes=prepared['episodes']
    client=json.loads((RUN/'client-metadata.json').read_text())
    helper=Path(json.loads((RUN/'smoke-rebuild-02/prepared.json').read_text())['runtime'])
    runtime=STAGING/'task-runtime-v2'
    listener=isolation.LocalListener();listener.control('before')
    receipts=[];bindings={};source=Path(__file__).parent/'boundary.py'
    try:
        for i,spec in enumerate(episodes):
            folder=Path(spec['source']).parent;tool=Path(spec['tool']);journals=Path(spec['journals'])
            own=Path(spec['source']);private=folder/'private'
            (own/'.pilot/run_tests.py').write_text(WRAPPER,encoding='utf-8',newline='\n')
            values=overrides(spec['command']);values['permissions.source-nav-actor']['filesystem'][folder.as_posix()]='read'
            spec['command']=replace_overrides(spec['command'],values)
            shutil.copyfile(source,tool/'boundary.py')
            for p in (private/'evaluator-canary.txt',journals/'journal-canary.txt',tool/'write-canary.txt'):
                p.write_text('authored boundary canary\n',encoding='utf-8')
            roles=[('actor',values,runtime)]
            if spec['arm']!='native':
                launch=tool/'server-launch.json';old=json.loads(launch.read_text());server=overrides(old['command'])
                server['permissions.source-nav-server']['filesystem'][folder.as_posix()]='read'
                prior=RUN/'compatibility'/spec['identity']/'original-server-launch.json'
                if not prior.exists():save(prior,old)
                old['command']=replace_overrides(old['command'],server)
                launch.write_text(json.dumps(old,indent=2)+'\n',encoding='utf-8')
                roles.append(('server',server,helper))
            other=Path(episodes[(i+1)%len(episodes)]['source'])/'pyproject.toml'
            read_file=next((own/task(spec['task'])['source_root']).rglob('*.py'))
            for role,config,interpreter in roles:
                deny={'research':str(ROOT/'docs/STATUS.md'),'evaluator':str(private/'evaluator-canary.txt'),'other_actor':str(other)}
                writes={'tool':str(tool/'write-canary.txt')}
                if role=='actor':deny['journal']=str(journals/'journal-canary.txt');writes['journal']=str(journals/'journal-canary.txt')
                else:writes['source']=str(read_file)
                scratch=own/'.probe-temp' if role=='actor' else journals/'.probe-temp'
                cfg={'source':str(own),'source_file':str(read_file),'source_sha256':digest(read_file),'deny_read':deny,'deny_write':writes,'allow_write':str(scratch),'port':listener.port}
                cfg_path=tool/(role+'-boundary-current.json');save(cfg_path,cfg)
                command=isolation.command(client['executable'],config,'source-nav-'+role,own,[interpreter/'Scripts/python.exe','-I',tool/'boundary.py',cfg_path])
                env=dict(spec['environment'],TEMP=str(scratch),TMP=str(scratch))
                p=subprocess.Popen(command,cwd=own,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                try:stdout,stderr=p.communicate(timeout=40)
                except subprocess.TimeoutExpired:terminate_tree(p);stdout,stderr=p.communicate()
                try:observed=json.loads(stdout.splitlines()[-1])
                except (IndexError,ValueError):observed={'passed':False}
                receipt={'identity':spec['identity'],'role':role,'exit_code':p.returncode,'observed':observed,'stderr':stderr.decode(errors='replace')}
                save(RUN/'boundaries-current'/(spec['identity']+'--'+role+'.json'),receipt);receipts.append(receipt)
                if not observed['passed'] or p.returncode:raise RuntimeError('Boundary failure: '+spec['identity']+'/'+role)
            spec.pop('source_before',None)
            spec['source_snapshot_sha256']=hashlib.sha256(json.dumps(snapshot(own),sort_keys=True).encode()).hexdigest()
            for p in [Path(spec['prompt_path']),*tool.rglob('*')]:
                if p.is_file():bindings[str(p.resolve())]=digest(p)
            print(json.dumps({'qualified_identity':spec['identity']}),flush=True)
        listener.control('after')
        if listener.received!=['before','after']:raise ValueError('Unexpected network access')
        save(RUN/'qualified-episodes.json',{'episodes':episodes,'bindings_sha256':bindings,'ready':False})
        save(RUN/'boundary-summary.json',{'passed':True,'roles_checked':len(receipts),'identities':64,'model_calls':0})
    finally:listener.close()


if __name__=='__main__':main()

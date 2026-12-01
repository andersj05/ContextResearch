"""Bounded local-socket compatibility check under the frozen Boltons actor profile."""
import json,subprocess
from pathlib import Path
from .environment import RUN,STAGING,save
from .qualify_episodes import overrides
from ...navigation_mcp import isolation


def main():
    specs=json.loads((RUN/'qualified-episodes.json').read_text())['episodes']
    spec=next(s for s in specs if s['task']=='boltons-475' and s['arm']=='native')
    code="import faulthandler,socket; faulthandler.dump_traceback_later(8,exit=True); print('socketpair-start',flush=True); a,b=socket.socketpair(); print('socketpair-ok',flush=True); a.close(); b.close(); faulthandler.cancel_dump_traceback_later()"
    command=isolation.command(spec['command'][0],overrides(spec['command']),'source-nav-actor',Path(spec['source']),
        [STAGING/'task-runtime-v2/Scripts/python.exe','-I','-c',code])
    p=subprocess.run(command,cwd=spec['source'],env=spec['environment'],stdin=subprocess.DEVNULL,
        capture_output=True,timeout=25,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    record={'model_calls':0,'command':command,'exit_code':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')}
    save(RUN/'socket-diagnostic.json',record)
    print(json.dumps({k:record[k] for k in ('exit_code','stdout','stderr')}))


if __name__=='__main__':main()

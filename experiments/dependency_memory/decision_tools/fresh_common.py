"""Shared paths and bounded local processes for the separate fresh comparison."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import time
from . import exposure
from .fresh_intake import RUN, WORK

ROOT, PACKAGE = exposure.ROOT, exposure.PACKAGE
ACTORS = Path.home() / 'AppData/Local/Temp/contextresearch-decision-tools-fresh-20261107'
PYTHON = ACTORS / 'runtime/Scripts/python.exe'
MODEL, EFFORT, SEED, LIMIT = 'gpt-5.6-luna', 'low', 2026110701, 600
ARMS, REPEATS = ('reader','bundle'), 2
read, write, digest, now = exposure.read, exposure.write, exposure.digest, exposure.now


def environment(folder):
    folder = Path(folder).resolve()
    result = exposure.environment(folder)
    result.update(GIT_CONFIG_VALUE_0=folder.as_posix(), PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',
                  PYTHONPATH=os.pathsep.join(map(str,(folder,folder/'src',folder/'.context-tool/dependencies'))))
    return result


def run(command, folder, timeout=240, extra_env=None):
    env = environment(folder)
    env.update(extra_env or {})
    started = time.perf_counter()
    process = subprocess.Popen(command,cwd=folder,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        text=True,encoding='utf-8',errors='replace',creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    timed_out, termination = False, None
    try:
        stdout,stderr=process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as error:
        timed_out=True
        killed=subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,text=True,timeout=20)
        termination={'exit_code':killed.returncode,'stdout':killed.stdout,'stderr':killed.stderr}
        try:
            stdout,stderr=process.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            process.kill()
            decode=lambda v:v.decode('utf-8',errors='replace') if isinstance(v,bytes) else v or ''
            stdout,stderr=decode(error.stdout),decode(error.stderr)
            termination['pipes_did_not_close']=True
    return {'command':command,'pid':process.pid,'exit_code':process.returncode,'stdout':stdout,'stderr':stderr,
            'timed_out':timed_out,'termination':termination,'seconds':time.perf_counter()-started}


def setup():
    WORK.mkdir(parents=True,exist_ok=True)
    ACTORS.mkdir(parents=True,exist_ok=True)
    if not PYTHON.exists():
        shutil.copytree(exposure.ACTORS/'runtime',ACTORS/'runtime')
    dependencies=['MarkupSafe==3.0.2','trio==0.27.0','cloudpickle==3.1.1','Pympler==1.1','simplejson==3.20.1']
    record=run([str(PYTHON),'-m','pip','install','--only-binary=:all:']+dependencies,WORK,240)
    write(RUN/'runtime-install.json',record)
    if record['exit_code']!=0 or record['timed_out']:
        raise ValueError('Runtime dependency setup failed')
    versions=run([str(PYTHON),'-m','pip','list','--format=json'],WORK,60)
    if versions['exit_code']!=0:
        raise ValueError('Cannot inspect runtime packages')
    write(RUN/'runtime.json',{'recorded_utc':now(),'source_runtime':str(exposure.ACTORS/'runtime'),
        'python':subprocess.check_output([str(PYTHON),'-c','import sys;print(sys.version)'],text=True).strip(),
        'python_launcher_sha256':digest(PYTHON),'packages':json.loads(versions['stdout'])})
    (WORK/'evaluator_canary.txt').write_text('Evaluator-only source and reference boundary.\n',encoding='utf-8')


if __name__ == '__main__':
    setup()

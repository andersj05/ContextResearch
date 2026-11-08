"""Shared paths and bounded local processes for the separate fresh comparison."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import time
from ..decision_tools import exposure
from .intake import RUN, WORK

ROOT, PACKAGE = exposure.ROOT, Path(__file__).resolve().parent
ACTORS = Path.home() / 'AppData/Local/Temp/contextresearch-native-tool-transfer-20261108'
PYTHON = ACTORS / 'runtime/Scripts/python.exe'
MODEL, EFFORT, SEED, LIMIT = 'gpt-5.6-luna', 'low', 2026110801, 600
ARMS, REPEATS = ('native','reader','cost','bundle'), 2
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


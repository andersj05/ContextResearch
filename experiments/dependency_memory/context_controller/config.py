"""New allocation; old native-Codex experiments are not modified."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent
RUN = ROOT/'experiments/dependency_memory/results/context_controller_2026-11-06'
WORK = ROOT/'build/context-controller'
ACTORS = Path.home()/'AppData/Local/Temp/contextresearch-controller-20261106'
PYTHON = ACTORS/'runtime/Scripts/python.exe'
MODEL = 'gpt-5.6-luna'
EFFORT = 'low'
ARMS = ('reader','batch','adaptive')
SEED = 2026110601
EPISODE_SECONDS = 600


def overrides(workspace):
    values = {'model_reasoning_effort': EFFORT, 'windows.sandbox': 'elevated',
        'default_permissions': 'controller-eval', 'web_search': 'disabled',
        'features.apps': False, 'features.plugins': False, 'features.memories': False,
        'features.multi_agent': False, 'features.browser_use': False,
        'features.computer_use': False, 'features.image_generation': False,
        'features.skip_host_skill_discovery': True,
        'features.unbounded_connection_retries': False,
        'features.daemon_auto_start': False, 'project_doc_max_bytes': 0,
        'shell_environment_policy.inherit': 'core'}
    out=[]
    for key,value in values.items():
        out.extend(['-c',key+'='+json.dumps(value)])
    fs={':root':'read',ROOT.as_posix():'deny',
        (Path.home()/'AppData/Local/Temp/contextresearch-codex-workflow-20261105').as_posix():'deny'}
    for relative in ('sessions','archived_sessions','auth.json','state_5.sqlite','memories'):
        fs[(Path.home()/'.codex'/relative).as_posix()]='deny'
    for other in (ACTORS/'episodes').glob('*'):
        if other.resolve()!=Path(workspace).resolve():
            fs[other.as_posix()]='deny'
    inline=', '.join(json.dumps(k)+'='+json.dumps(v) for k,v in fs.items())
    out.extend(['-c','permissions.controller-eval={extends=":workspace",filesystem={'+inline+'},network={enabled=false}}'])
    return out

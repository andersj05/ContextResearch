"""Declared local client configuration, shared by every comparison arm."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent
RUN = ROOT / 'experiments/dependency_memory/results/codex_workflow_dev_2026-11-05'
WORK = ROOT / 'build/codex-workflow'
ACTORS = Path.home() / 'AppData/Local/Temp/contextresearch-codex-workflow-20261105'
PYTHON = ACTORS / 'runtime/Scripts/python.exe'
MODEL = 'gpt-5.6-luna'
EFFORT = 'low'
ARMS = ('native', 'context', 'context_group')
SEED = 2026110501
EPISODE_SECONDS = 600


def overrides(workspace=None):
    values = {
        'model_reasoning_effort': EFFORT,
        'windows.sandbox': 'elevated',
        'default_permissions': 'context-eval',
        'web_search': 'disabled',
        'features.apps': False,
        'features.plugins': False,
        'features.memories': False,
        'features.multi_agent': False,
        'features.browser_use': False,
        'features.computer_use': False,
        'features.image_generation': False,
        'features.skip_host_skill_discovery': True,
        'features.unbounded_connection_retries': False,
        'features.daemon_auto_start': False,
        'project_doc_max_bytes': 0,
        'shell_environment_policy.inherit': 'core',
    }
    out = []
    for key, value in values.items():
        out.extend(['-c', key + '=' + json.dumps(value)])
    fs = {':root': 'read', RUN.as_posix(): 'deny', PACKAGE.as_posix(): 'deny',
          WORK.joinpath('grading').as_posix(): 'deny',
          WORK.joinpath('evaluator_canary.txt').as_posix(): 'deny',
          ROOT.joinpath('.git').as_posix(): 'deny',
          Path.home().joinpath('.codex/sessions').as_posix(): 'deny'}
    if workspace:
        for other in ACTORS.joinpath('episodes').glob('*'):
            if other.resolve() != Path(workspace).resolve():
                fs[other.as_posix()] = 'deny'
    inline = ', '.join(json.dumps(k) + '=' + json.dumps(v) for k, v in fs.items())
    out.extend(['-c', 'permissions.context-eval={extends=":workspace",filesystem={' + inline + '},network={enabled=false}}'])
    return out

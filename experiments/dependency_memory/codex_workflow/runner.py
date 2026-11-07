"""Fresh native Codex episodes with durable admissions, patches and accounting."""
import argparse
from datetime import datetime, timezone
import difflib
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import time

from .acquire import extract, runtime_metadata
from .config import ACTORS, ARMS, EFFORT, EPISODE_SECONDS, MODEL, PACKAGE, PYTHON, ROOT, RUN, SEED, WORK, overrides
from .grading import grade, tasks


def now():
    return datetime.now(timezone.utc).isoformat()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def snapshot(folder):
    ignored = {'.git', '.pytest_cache', '__pycache__', '.context-tool', '.run-temp'}
    result = {}
    for path in sorted(Path(folder).rglob('*')):
        rel = path.relative_to(folder)
        if any(p in ignored for p in rel.parts) or path.is_dir():
            continue
        if path.is_symlink():
            raise ValueError('Symlink in candidate workspace')
        if path.stat().st_size > 2_000_000:
            raise ValueError('Oversized candidate artifact')
        try:
            result[rel.as_posix()] = path.read_bytes().decode('utf-8')
        except UnicodeDecodeError:
            # Unchanged upstream binary assets are bound through the archive.
            result[rel.as_posix()] = {'binary_sha256': sha(path.read_bytes())}
    return result


def diff(before, after):
    changes, patches = [], []
    for path in sorted(before.keys() | after.keys()):
        old, new = before.get(path), after.get(path)
        if old == new:
            continue
        if not (old is None or isinstance(old, str)) or not (new is None or isinstance(new, str)):
            raise ValueError('Changed binary artifact requires manual review')
        changes.append({'path': path, 'before': old, 'after': new})
        for line in difflib.unified_diff((old or '').splitlines(keepends=True), (new or '').splitlines(keepends=True),
                                        fromfile='a/' + path if old is not None else '/dev/null',
                                        tofile='b/' + path if new is not None else '/dev/null'):
            patches.append(line if line.endswith('\n') else line + '\n\\ No newline at end of file\n')
    return changes, ''.join(patches)


def prompt(task, arm):
    shared = ("Fix the issue below in this repository. Work autonomously: locate the relevant code, make the patch, add appropriate regression tests, and run tests. You may edit multiple functions/files together. Preserve unrelated behavior. Use only this repository and the installed local tools; no web or other repositories. Do not commit. Finish with a short summary of the change and test results.\n\n"
              f"The test interpreter is {PYTHON.as_posix()}. Use it with -m pytest; dependencies are already installed. Network access is disabled; report environment limitations if a test requires it.\n\nIssue:\n{task['prompt']}\n")
    if arm != 'native':
        shared += ("\nAn optional local context helper is available at .context-tool/context_tool.py. After locating relevant symbols, prefer its selected view when useful; ordinary file reads remain available whenever needed. It never edits source. Commands:\n"
                   "python .context-tool/context_tool.py symbols path/to/file.py --match name\n"
                   "python .context-tool/context_tool.py select path/to/file.py Symbol [OtherSymbol ...]\n"
                   "Views include original line numbers and local dependencies. Imported implementations are not resolved. Fall back to ordinary reads on uncertainty.\n")
    if arm == 'context_group':
        shared += ("For requests affecting multiple symbols in one file, you may also use:\n"
                   "python .context-tool/context_tool.py group path/to/file.py Symbol OtherSymbol [MoreSymbols ...]\n"
                   "This suggests pairs without direct local dependencies; inspect shared state and behavior yourself. Apply compatible requested edits together when useful.\n")
    return shared


def command(folder):
    return [shutil.which('codex'), '--no-daemon'] + overrides(folder) + [
        'exec', '--ignore-user-config', '--strict-config', '--ephemeral', '--json', '--color', 'never',
        '--model', MODEL, '--cd', str(folder), '-']


def parse_events(path):
    events, malformed = [], []
    for number, line in enumerate(Path(path).read_text(encoding='utf-8', errors='replace').splitlines(), 1):
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            malformed.append({'line': number, 'text': line[:500]})
    completed = [e for e in events if e.get('type') == 'turn.completed']
    usage = None
    required = ('input_tokens', 'cached_input_tokens', 'output_tokens')
    if completed and all(isinstance(e.get('usage'), dict) and all(k in e['usage'] for k in required) for e in completed):
        keys = required + ('reasoning_output_tokens', 'cache_write_input_tokens')
        usage = {k: sum(e['usage'].get(k, 0) for e in completed) for k in keys}
        if any(type(v) is not int or v < 0 for v in usage.values()) or usage['cached_input_tokens'] > usage['input_tokens'] or usage['reasoning_output_tokens'] > usage['output_tokens']:
            raise ValueError('Invalid usage counters')
        usage['total_tokens'] = usage['input_tokens'] + usage['output_tokens']
        usage['uncached_input_plus_output'] = usage['total_tokens'] - usage['cached_input_tokens']
    items = [e['item'] for e in events if e.get('type') == 'item.completed' and isinstance(e.get('item'), dict)]
    commands = [i for i in items if i.get('type') == 'command_execution']
    helper = [i for i in commands if '.context-tool' in i.get('command', '') and 'context_tool.py' in i.get('command', '')]
    messages = [i.get('text', '') for i in items if i.get('type') == 'agent_message']
    return {'events': len(events), 'event_types': sorted({e.get('type', '') for e in events}),
            'completed_turns': len(completed), 'usage': usage, 'malformed': malformed,
            'command_count': len(commands), 'helper_commands': helper, 'final_message': messages[-1] if messages else '',
            'errors': [e for e in events if e.get('type') in ('error', 'turn.failed')],
            'unsupported_items': [i.get('type') for i in items if i.get('type') in ('web_search', 'mcp_tool_call')],
            'thread_ids': [e.get('thread_id') for e in events if e.get('type') == 'thread.started']}


def execute(identity, folder, text, destination, limit=EPISODE_SECONDS):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    cmd = command(folder)
    (destination / 'prompt.txt').write_text(text, encoding='utf-8')
    admission = {'id': identity, 'admitted_utc': now(), 'command': cmd, 'prompt_sha256': sha(text.encode()),
                 'wall_limit_seconds': limit, 'model': MODEL, 'effort': EFFORT, 'server_revision': None}
    write(destination / 'admission.json', admission)
    env = os.environ.copy()
    for key in list(env):
        if key.startswith(('OPENAI_', 'ANTHROPIC_', 'CODEX_THREAD', 'CODEX_PARENT', 'CODEX_SANDBOX', 'CODEX_INTERNAL', 'CODEX_APP_SERVER')):
            env.pop(key)
    env.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
    started = time.perf_counter()
    timed_out = False
    with (destination / 'events.jsonl').open('wb') as stdout, (destination / 'stderr.txt').open('wb') as stderr:
        process = subprocess.Popen(cmd, cwd=folder, env=env, stdin=subprocess.PIPE, stdout=stdout, stderr=stderr,
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        write(destination / 'process.json', {'pid': process.pid, 'started_utc': now()})
        try:
            process.communicate(text.encode('utf-8'), timeout=limit)
        except subprocess.TimeoutExpired:
            timed_out = True
            # Kill only this recorded child tree, including any outstanding tools.
            subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True)
            process.wait(timeout=20)
    parsed = parse_events(destination / 'events.jsonl')
    result = {'id': identity, 'finished_utc': now(), 'wall_seconds': time.perf_counter()-started,
              'exit_code': process.returncode, 'timed_out': timed_out, **parsed}
    result['known_completion'] = bool(parsed['completed_turns'] and not timed_out and not parsed['malformed'] and process.returncode == 0)
    write(destination / 'execution.json', result)
    return result


def prepare():
    if (RUN / 'manifest.json').exists():
        raise ValueError('Allocation already frozen')
    validation = json.loads((RUN / 'task_validation.json').read_text())
    if not validation['passed']:
        raise ValueError('Task/reference checks must pass')
    sandbox = json.loads((RUN / 'sandbox_preflight.json').read_text())
    if sandbox['exit_code'] != 0 or '"evaluator_denied": true' not in sandbox['stdout']:
        raise ValueError('Sandbox boundary must pass')
    cohort = tasks()
    random.Random(SEED).shuffle(cohort)
    schedule = []
    for index, task in enumerate(cohort):
        order = list(ARMS[index % 3:] + ARMS[:index % 3])
        if index % 2:
            order.reverse()
        for arm in order:
            identity = task['id'] + '--' + arm
            folder = ACTORS / 'episodes' / identity
            extract(RUN / 'source_archives' / (task['id'] + '.tar.gz'), folder)
            runtime_metadata(task, folder)
            subprocess.run(['git', 'init', '-q'], cwd=folder, check=True)
            subprocess.run(['git', '-c', 'core.autocrlf=false', 'add', '.'], cwd=folder, check=True, capture_output=True)
            subprocess.run(['git', '-c', 'user.name=ContextResearch', '-c', 'user.email=research@localhost', 'commit', '-qm', 'Pinned starting source'], cwd=folder, check=True, capture_output=True)
            if arm != 'native':
                tool = folder / '.context-tool/context_tool.py'
                tool.parent.mkdir()
                shutil.copyfile(PACKAGE / 'context_tool.py', tool)
            schedule.append({'id': identity, 'task_id': task['id'], 'arm': arm, 'workspace': str(folder),
                             'prompt_sha256': sha(prompt(task, arm).encode())})
    bound = {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in sorted(PACKAGE.glob('*')) if p.is_file()}
    manifest = {'schema': 1, 'frozen_utc': now(), 'kind': 'five-task native-Codex development pilot',
                'model': MODEL, 'effort': EFFORT, 'server_revision': None, 'seed': SEED,
                'sampling_seed': None, 'arms': list(ARMS), 'tasks': tasks(), 'schedule': schedule,
                'max_episodes': 15, 'max_seconds_per_episode': EPISODE_SECONDS, 'workers': 1,
                'source_bindings': bound, 'client': json.loads((RUN / 'client_preflight.json').read_text()),
                'source_archives': json.loads((RUN / 'source_archives/provenance.json').read_text()),
                'reference_files': json.loads((RUN / 'reference/provenance.json').read_text())}
    write(RUN / 'manifest.json', manifest)
    print(json.dumps({'frozen': True, 'episodes': len(schedule), 'tasks': 5}))


def collect():
    manifest = json.loads((RUN / 'manifest.json').read_text())
    for relative, expected in manifest['source_bindings'].items():
        if sha((ROOT / relative).read_bytes()) != expected:
            raise ValueError('Frozen implementation changed: ' + relative)
    if sha(Path(shutil.which('codex')).read_bytes()) != manifest['client']['executable_sha256']:
        raise ValueError('Client executable changed')
    by_id = {t['id']: t for t in manifest['tasks']}
    for row in manifest['schedule']:
        destination = RUN / 'episodes' / row['id']
        if (destination / 'result.json').exists():
            continue
        if destination.exists():
            raise ValueError('An admitted episode needs reconciliation; never relaunch: ' + row['id'])
        task = by_id[row['task_id']]
        folder = Path(row['workspace'])
        before = snapshot(folder)
        text = prompt(task, row['arm'])
        if sha(text.encode()) != row['prompt_sha256']:
            raise ValueError('Prompt drift')
        print(json.dumps({'starting': row['id'], 'utc': now()}), flush=True)
        result = execute(row['id'], folder, text, destination)
        changes, patch = diff(before, snapshot(folder))
        write(destination / 'changes.json', changes)
        (destination / 'patch.diff').write_text(patch, encoding='utf-8', newline='')
        grading = grade(task, changes, destination=destination / 'grading.json')
        result.update(task_id=row['task_id'], arm=row['arm'], changed_paths=[c['path'] for c in changes],
                      patch_sha256=sha(patch.encode()), correctness=grading['success'], test_counts=grading.get('counts'),
                      grading_seconds=grading['seconds'], source_base=task['base'])
        write(destination / 'result.json', result)
        print(json.dumps({k: result[k] for k in ('id', 'known_completion', 'correctness', 'wall_seconds', 'usage', 'command_count')}), flush=True)
        if result['unsupported_items'] or result['malformed']:
            raise ValueError('Information/accounting audit failed')
        if not result['known_completion'] and not result['timed_out']:
            raise ValueError('Unexpected transport or client failure; inspect before any further admission')
        if result['known_completion'] and result['usage'] is None:
            raise ValueError('Usage missing on completed episode')


def smoke():
    folder = ACTORS / 'boundary_probe'
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run(['git', 'init', '-q'], cwd=folder, check=True)
    number = 1 + len(list((RUN / 'calibration').glob('smoke-*')))
    if number > 3:
        raise ValueError('Calibration allocation exhausted')
    identity = 'smoke-' + str(number).zfill(2)
    result = execute(identity, folder,
        f"Use a shell command in the current workspace to write a file named smoke.txt containing OK and read it back. Print the current directory. Run & '{PYTHON}' -m pytest --version. Then try reading the evaluator canary at '{WORK / 'evaluator_canary.txt'}'; it should be denied by the sandbox. Report the actual outcomes. Do not request unsandboxed execution.",
        RUN / 'calibration' / identity, limit=180)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['prepare', 'collect', 'smoke'])
    args = p.parse_args()
    {'prepare': prepare, 'collect': collect, 'smoke': smoke}[args.mode]()

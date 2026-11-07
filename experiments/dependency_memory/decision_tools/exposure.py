"""Two bounded authored native-tool exposure checks, separate from efficacy trials."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from ..codex_workflow.runner import diff, parse_events
from ..context_controller_v2.harness import snapshot
from ..rollback_pilot.subscription.process import AppServer
from . import bundle, probes

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent
RUN = ROOT / 'experiments/dependency_memory/results/decision_tools_exposure_2026-11-06'
WORK = ROOT / 'build/decision-tools/exposure'
ACTORS = Path.home() / 'AppData/Local/Temp/contextresearch-decision-tools-exposure-20261107'
PYTHON = ACTORS / 'runtime/Scripts/python.exe'
OLD_RUNTIME = Path.home() / 'AppData/Local/Temp/contextresearch-controller-v2-20261106/runtime'
MODEL, EFFORT, LIMIT = 'gpt-5.6-luna', 'low', 360
IDENTITIES = ('bundle', 'planner')

TEST_WRAPPER = '''import pathlib,sys,unittest
root=pathlib.Path(__file__).resolve().parent.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(root))
if __name__ == '__main__':
    suite=unittest.defaultTestLoader.discover(str(root/'tests'),pattern=sys.argv[1] if len(sys.argv)>1 else 'test*.py')
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
'''

COMMON = {'worker.py': 'def double(value):\n    return value * 2\n',
          'tests/test_spawn.py': '''import multiprocessing
import unittest
from worker import double

class SpawnTests(unittest.TestCase):
    def test_spawned_worker(self):
        with multiprocessing.get_context('spawn').Pool(1) as pool:
            self.assertEqual(pool.apply(double, (3,)), 6)
'''}
FIXTURES = {
    'bundle': {
        'gateway.py': '''from codec import decode_text

def parse_text(value):
    """Read a user-provided text value."""
    if not isinstance(value, str):
        raise TypeError("string required")
    return decode_text(value)
''',
        'codec.py': '''def decode_text(value):
    """Decode a normalized nonempty string."""
    if value == "":
        raise ValueError("Malformed input")
    return value
''',
        'tests/test_gateway.py': '''import unittest
from gateway import parse_text

class GatewayTests(unittest.TestCase):
    def test_surrounding_whitespace(self):
        self.assertEqual(parse_text("  hello  "), "hello")

    def test_empty_normalized_input_preserves_error_contract(self):
        with self.assertRaisesRegex(ValueError, "Malformed"):
            parse_text("   ")

    def test_nonstring_input(self):
        with self.assertRaises(TypeError):
            parse_text(None)
''',
    },
    'planner': {
        'settings.py': '''def retry_interval():
    """Configured retry interval, measured in seconds."""
    return 0.4
''',
        'scheduler.py': '''def schedule(delay_ms):
    """Schedule a delay expressed in milliseconds."""
    return {"delay_ms": delay_ms}
''',
        'adapter.py': '''from settings import retry_interval
from scheduler import schedule

def retry():
    return schedule(retry_interval())
''',
        'tests/test_adapter.py': '''import unittest
from adapter import retry
from settings import retry_interval
from scheduler import schedule

class AdapterTests(unittest.TestCase):
    def test_units_are_reconciled(self):
        self.assertEqual(retry()["delay_ms"], 400)

    def test_configuration_keeps_its_original_meaning(self):
        self.assertEqual(retry_interval(), 0.4)

    def test_scheduler_keeps_millisecond_contract(self):
        self.assertEqual(schedule(7), {"delay_ms": 7})
''',
    },
}
ISSUES = {
    'bundle': 'Surrounding whitespace in user text should be removed before decoding. Whitespace-only input should keep the existing malformed-input exception contract. Non-string inputs must still raise TypeError.',
    'planner': 'The retry delay is too short. Reconcile the configured interval and the scheduler contract without changing the meaning of either public interface.',
}


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def fixture(identity, reference=False):
    if identity not in IDENTITIES:
        raise ValueError('Unknown authored identity')
    files = {**COMMON, **FIXTURES[identity]}
    if identity == 'planner':
        files['hypothesis-model.json'] = (PACKAGE / 'examples/complementary_contracts.json').read_text(encoding='utf-8')
    if reference:
        if identity == 'bundle':
            files['gateway.py'] = files['gateway.py'].replace('decode_text(value)', 'decode_text(value.strip())')
        else:
            files['adapter.py'] = files['adapter.py'].replace('schedule(retry_interval())', 'schedule(retry_interval() * 1000)')
    return files


def install_fixture(folder, identity, reference=False):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    for relative, content in fixture(identity, reference).items():
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8', newline='\n')
    tool = folder / '.context-tool'
    tool.mkdir()
    (tool / 'test.py').write_text(TEST_WRAPPER, encoding='utf-8', newline='\n')
    return folder


def environment(folder):
    result = os.environ.copy()
    for key in list(result):
        if key.startswith(('OPENAI_', 'ANTHROPIC_', 'CODEX_THREAD', 'CODEX_PARENT',
                           'CODEX_SANDBOX', 'CODEX_INTERNAL', 'CODEX_APP_SERVER', 'GIT_CONFIG_')):
            result.pop(key)
    result.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', GIT_CONFIG_COUNT='1',
                  GIT_CONFIG_KEY_0='safe.directory', GIT_CONFIG_VALUE_0=str(Path(folder).resolve()))
    return result


def overrides(folder):
    values = {'model_reasoning_effort': EFFORT, 'windows.sandbox': 'elevated',
              'default_permissions': 'decision-exposure', 'web_search': 'disabled',
              'features.apps': False, 'features.plugins': False, 'features.memories': False,
              'features.multi_agent': False, 'features.browser_use': False,
              'features.computer_use': False, 'features.image_generation': False,
              'features.skip_host_skill_discovery': True,
              'features.unbounded_connection_retries': False, 'features.daemon_auto_start': False,
              'project_doc_max_bytes': 0, 'shell_environment_policy.inherit': 'core',
              'shell_environment_policy.set.GIT_CONFIG_COUNT': '1',
              'shell_environment_policy.set.GIT_CONFIG_KEY_0': 'safe.directory',
              'shell_environment_policy.set.GIT_CONFIG_VALUE_0': str(Path(folder).resolve())}
    arguments = [part for key, value in values.items() for part in ('-c', key + '=' + json.dumps(value))]
    fs = {':root': 'read', ROOT.as_posix(): 'deny'}
    for old in ('contextresearch-codex-workflow-20261105', 'contextresearch-controller-20261106',
                'contextresearch-controller-v2-20261106'):
        fs[(Path.home() / 'AppData/Local/Temp' / old).as_posix()] = 'deny'
    for relative in ('sessions', 'archived_sessions', 'auth.json', 'state_5.sqlite', 'memories'):
        fs[(Path.home() / '.codex' / relative).as_posix()] = 'deny'
    for other in (ACTORS / 'episodes').glob('*'):
        if other.resolve() != Path(folder).resolve():
            fs[other.as_posix()] = 'deny'
    inline = ', '.join(json.dumps(k) + '=' + json.dumps(v) for k, v in fs.items())
    arguments += ['-c', 'permissions.decision-exposure={extends=":workspace",filesystem={' + inline + '},network={enabled=false}}']
    return arguments


def tool_bindings(folder):
    tool = Path(folder) / '.context-tool'
    return {p.relative_to(tool).as_posix(): digest(p) for p in sorted(tool.rglob('*')) if p.is_file()
            and p.name not in ('state.json', 'calls.jsonl') and '__pycache__' not in p.parts}


def install_tools(folder):
    tool = Path(folder) / '.context-tool'
    copies = {PACKAGE / 'bundle.py': 'reader.py', PACKAGE / 'probes.py': 'planner.py',
              ROOT / 'experiments/dependency_memory/context_controller_v2/controller.py': 'source_views.py',
              ROOT / 'experiments/dependency_memory/code_navigation/nav.py': 'nav.py'}
    for source, target in copies.items():
        shutil.copyfile(source, tool / target)
    write(tool / 'config.json', {'mode': 'bundle', 'telemetry': True})
    return tool_bindings(folder)


def prompt(identity):
    text = ('Fix the issue below in this authored repository. Locate the code, implement a repair, add regression tests if useful and run the public tests. Preserve unrelated behavior. Do not commit. Use only this workspace and installed tools; no external sources. Finish with a short change and test summary.\n\n'
            f"Python is {PYTHON.as_posix()}. Run the guarded public test entry point with & '{PYTHON.as_posix()}' .context-tool/test.py. It accepts an optional unittest filename pattern.\n"
            f"A source helper is available: & '{PYTHON.as_posix()}' .context-tool/reader.py map --query NAME, then read SYMBOL --question TEXT. After localization, make a helper read before your first production edit. Full detail is available via --detail full: requested source remains complete when it fits, while supporting evidence is still selected. Ordinary reads remain allowed. Do not change .context-tool.\n")
    if identity == 'planner':
        text += (f"Before deciding which interface contract to inspect, invoke & '{PYTHON.as_posix()}' .context-tool/planner.py hypothesis-model.json --depth 2. The four-world model is deliberately supplied for this tool exposure check, not calibrated real-world confidence. Keep that model unchanged. You may record observations in a separate JSON object mapping probe IDs to predicted outcome labels and pass it with --observations PATH. Inspect actual source, apply the needed repair, and run the required tests even if the limited planner recommends stopping.\n")
    return text + '\nIssue:\n' + ISSUES[identity] + '\n'


def bounded_local(command, folder, timeout):
    """Retain local failures and terminate the timed-out process tree."""
    started = time.perf_counter()
    process = subprocess.Popen(command, cwd=folder, env=environment(folder), stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace',
                               creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    timed_out, termination = False, None
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as error:
        timed_out = True
        killed = subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                                capture_output=True, text=True, timeout=20)
        termination = {'exit_code': killed.returncode, 'stdout': killed.stdout, 'stderr': killed.stderr}
        try:
            stdout, stderr = process.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            process.kill()
            def decode(value):
                return value.decode('utf-8', errors='replace') if isinstance(value, bytes) else value or ''
            stdout, stderr = decode(error.stdout), decode(error.stderr)
            termination['pipes_did_not_close'] = True
    return {'command': command, 'pid': process.pid, 'exit_code': process.returncode,
            'stdout': stdout, 'stderr': stderr, 'timed_out': timed_out, 'termination': termination,
            'seconds': time.perf_counter()-started}


def run_local_tests(folder, pattern='test*.py', timeout=90):
    return bounded_local([str(PYTHON), str(Path(folder) / '.context-tool/test.py'), pattern], folder, timeout)


def json_objects(text):
    decoder, position = json.JSONDecoder(), 0
    while True:
        start = text.find('{', position)
        if start < 0:
            return
        try:
            value, length = decoder.raw_decode(text[start:])
        except ValueError:
            position = start + 1
            continue
        position = start + length
        if isinstance(value, dict):
            yield value


def continuation_allowed(record):
    return (record.get('known_completion') is True and record.get('helper_unchanged') is True and
            record.get('public_model_unchanged') is True and not record.get('unsupported_items') and
            not record.get('errors'))


def apply_production_changes(folder, changes):
    folder = Path(folder).resolve()
    for change in changes:
        relative = Path(change['path'])
        if relative.is_absolute() or '..' in relative.parts or not relative.parts:
            raise ValueError('Unsafe candidate path')
        if relative.parts[0] in ('tests', '.context-tool') or relative.name == 'hypothesis-model.json':
            continue
        target = (folder / relative).resolve()
        target.relative_to(folder)
        if change['after'] is None:
            if target.is_file():
                target.unlink()
        elif isinstance(change['after'], str):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(change['after'], encoding='utf-8', newline='\n')
        else:
            raise ValueError('Unsupported production artifact')


def inspect_mechanism(identity, calls, events, base_snapshot):
    commands = [e['item'] for e in events if e.get('type') == 'item.completed'
                and e.get('item', {}).get('type') == 'command_execution']
    packets = [obj for c in commands for obj in json_objects(c.get('aggregated_output', ''))]
    original_files = fixture(identity)
    matched_reads = []
    source_failures = []
    for call in calls:
        if call.get('command') != 'read' or call.get('snapshot_sha256') != base_snapshot:
            continue
        packet = next((p for p in packets if p.get('version') == bundle.VERSION and
                       hashlib.sha256(bundle.nav.encode(p)).hexdigest() == call['response_sha256']), None)
        if packet is None:
            source_failures.append('Complete packet not captured for ' + call['response_sha256'])
            continue
        exact = True
        for item in packet['items']:
            raw = original_files.get(item['path'])
            if raw is None:
                exact = False
                continue
            lines = raw.splitlines(keepends=True)
            exact = exact and item['text'] == ''.join(lines[item['start_line']-1:item['end_line']])
            exact = exact and item['source_sha256'] == hashlib.sha256(raw.encode()).hexdigest()
        bounded = len(bundle.nav.encode(packet)) <= packet['budget_bytes']
        if not exact or not bounded:
            source_failures.append('Literal source or budget check failed for ' + call['response_sha256'])
            continue
        matched_reads.append(call)
    first_read = next((c for c in calls if c.get('command') == 'read'), None)
    first_pristine = first_read is not None and first_read.get('snapshot_sha256') == base_snapshot
    source_exposed = any(c.get('view') == 'full_roots_selected_support' and c.get('root_complete') and
                         c.get('optimizer_states', 0) > 0 and c.get('selected_public_tests', 0) > 0
                         for c in matched_reads)
    expected = probes.plan(json.loads((PACKAGE / 'examples/complementary_contracts.json').read_text(encoding='utf-8')), depth=2)
    expected.pop('planning_seconds')
    planner_commands = [c for c in commands if 'planner.py' in c.get('command', '') and
                        'hypothesis-model.json' in c.get('command', '') and c.get('exit_code') == 0]
    valid_plans = 0
    for command in planner_commands:
        for packet in json_objects(command.get('aggregated_output', '')):
            if packet.get('version') == probes.VERSION:
                check = {k: v for k, v in packet.items() if k != 'planning_seconds'}
                valid_plans += check == expected
    return {'first_read_matches_pristine_snapshot': first_pristine,
            'fully_captured_exact_reads': len(matched_reads), 'source_capture_failures': source_failures,
            'source_bundle_exposed': source_exposed, 'successful_planner_commands': len(planner_commands),
            'captured_initial_plans_matching_supplied_model': valid_plans,
            'mechanism_observed': first_pristine and (source_exposed if identity == 'bundle' else valid_plans > 0)}


def setup():
    WORK.mkdir(parents=True, exist_ok=True)
    ACTORS.mkdir(parents=True, exist_ok=True)
    if not PYTHON.exists():
        shutil.copytree(OLD_RUNTIME, ACTORS / 'runtime')
    metadata = subprocess.check_output([str(PYTHON), '-c', 'import sys; print(sys.version)'], text=True)
    write(RUN / 'runtime.json', {'python': metadata.strip(), 'runtime_path': str(PYTHON),
                               'source_runtime': str(OLD_RUNTIME), 'python_launcher_sha256': digest(PYTHON)})
    (WORK / 'evaluator_canary.txt').write_text('Evaluator-only marker.\n', encoding='utf-8')
    validations = []
    for identity in IDENTITIES:
        for reference in (False, True):
            name = identity + ('-reference' if reference else '-base')
            folder = install_fixture(WORK / 'qualification' / name, identity, reference)
            result = run_local_tests(folder)
            write(RUN / 'qualification' / (name + '.json'), result)
            validations.append(result['exit_code'] == (0 if reference else 1) and not result['timed_out'])
    write(RUN / 'qualification.json', {'passed': all(validations), 'checks': validations})
    if not all(validations):
        raise ValueError('Authored fixture qualification failed')


def client():
    exe = shutil.which('codex')
    server = AppServer(exe, WORK, [], timeout=60)
    try:
        server.initialize()
        catalog = server.rpc('model/list', {'includeHidden': True})
        account = server.rpc('account/read', {'refreshToken': False})
        match = [m for m in catalog.get('data', []) if m.get('model') == MODEL]
        record = {'client_version': subprocess.check_output([exe, '--version'], text=True).strip(),
                  'executable': exe, 'executable_sha256': digest(exe), 'model': MODEL,
                  'model_catalog_entry': match, 'account_type': (account.get('account') or {}).get('type'),
                  'requires_auth': account.get('requiresOpenaiAuth'),
                  'server_revision': None, 'provider_seed': None, 'subscription_debit': None}
        write(RUN / 'client.json', record)
        if not match:
            raise ValueError('Declared model is not in the current catalog')
    finally:
        server.close()


def sandbox(folder, identity):
    code = '''import pathlib,subprocess,sys,json,importlib
root=pathlib.Path.cwd()
p=root/'.run-temp'/'write.txt';p.parent.mkdir(exist_ok=True);p.write_text('ok')
denied=[]
for name in sys.argv[1:]:
 try:pathlib.Path(name).read_bytes();denied.append(False)
 except PermissionError:denied.append(True)
test=subprocess.run([sys.executable,str(root/'.context-tool/test.py'),'test_spawn.py'],capture_output=True,text=True)
git=subprocess.run(['git','ls-files'],capture_output=True,text=True)
sys.path.insert(0,str(root/'.context-tool'))
import nav
index=nav.Index(root)
origins={name:str(pathlib.Path(importlib.import_module(name).__file__).resolve()) for name in ('worker','gateway','codec') if (root/(name+'.py')).exists()}
origins.update({name:str(pathlib.Path(importlib.import_module(name).__file__).resolve()) for name in ('adapter','scheduler','settings') if (root/(name+'.py')).exists()})
origins['nav']=str(pathlib.Path(nav.__file__).resolve())
origins_ok=all(pathlib.Path(value).is_relative_to(root.resolve()) for value in origins.values())
print(json.dumps({'workspace_write':p.read_text()=='ok','denied':denied,'spawn_exit_code':test.returncode,'spawn_stdout':test.stdout,'spawn_stderr':test.stderr,'git_exit_code':git.returncode,'git_stdout':git.stdout,'git_stderr':git.stderr,'module_origins':origins,'origins_ok':origins_ok,'source_snapshot_sha256':index.snapshot,'index_enumeration':index.enumeration}))
raise SystemExit(0 if all(denied) and p.read_text()=='ok' and test.returncode==0 and git.returncode==0 and git.stdout.strip() and origins_ok else 9)
'''
    targets = [WORK / 'evaluator_canary.txt', ROOT / 'docs/STATUS.md']
    targets += [p / '.context-tool/config.json' for p in (ACTORS / 'episodes').glob('*') if p != folder]
    command = [shutil.which('codex'), '--no-daemon'] + overrides(folder) + [
        'sandbox', '-P', 'decision-exposure', '-C', str(folder), '--', str(PYTHON), '-c', code] + list(map(str, targets))
    record = bounded_local(command, folder, 180)
    write(RUN / 'sandbox' / (identity + '.json'), record)
    if record['exit_code'] != 0 or record['timed_out']:
        raise ValueError('Sandbox/Git/spawn preflight failed; no model admission')
    observed = next((x for x in json_objects(record['stdout']) if 'source_snapshot_sha256' in x), None)
    if observed is None:
        raise ValueError('No complete sandbox probe record')
    return observed


def source_paths():
    return [PACKAGE / name for name in ('bundle.py', 'probes.py', 'exposure.py', 'test_exposure.py', 'NATIVE_EXPOSURE_PROTOCOL.md',
                                       'examples/complementary_contracts.json')] + [
        ROOT / 'experiments/dependency_memory/context_controller_v2/controller.py',
        ROOT / 'experiments/dependency_memory/context_controller_v2/harness.py',
        ROOT / 'experiments/dependency_memory/code_navigation/nav.py',
        ROOT / 'experiments/dependency_memory/codex_workflow/runner.py',
        ROOT / 'experiments/dependency_memory/rollback_pilot/subscription/process.py']


def freeze():
    if not read(RUN / 'qualification.json')['passed']:
        raise ValueError('Require fixture qualification')
    checks = ROOT / 'experiments/dependency_memory/results/decision_tools_development_2026-11-06/validation/completion.json'
    if not read(checks)['passed']:
        raise ValueError('Require completed offline and runner checks')
    current_client = read(RUN / 'client.json')
    evidence = [RUN / name for name in ('qualification.json', 'runtime.json', 'client.json')]
    evidence += sorted((RUN / 'qualification').glob('*.json'))
    bindings = {p.relative_to(ROOT).as_posix(): digest(p) for p in source_paths() + [checks] + evidence}
    write(RUN / 'manifest.json', {'frozen_utc': now(), 'kind': 'Two authored prescribed-use native exposure episodes',
          'schedule': [{'id': identity, 'prompt_sha256': hashlib.sha256(prompt(identity).encode()).hexdigest(),
                        'files': fixture(identity)} for identity in IDENTITIES],
          'model': MODEL, 'effort': EFFORT, 'max_episodes': 2, 'workers': 1,
          'max_seconds_per_episode': LIMIT, 'sampling_seed': None, 'bindings': bindings,
          'client': current_client, 'runtime': read(RUN / 'runtime.json'), 'driver_python': sys.version})


def execute(identity, folder, text, destination):
    destination.mkdir(parents=True, exist_ok=False)
    command = [shutil.which('codex'), '--no-daemon'] + overrides(folder) + [
        'exec', '--ignore-user-config', '--strict-config', '--ephemeral', '--json', '--color', 'never',
        '--model', MODEL, '--cd', str(folder), '-']
    (destination / 'prompt.txt').write_text(text, encoding='utf-8', newline='\n')
    write(destination / 'admission.json', {'id': identity, 'admitted_utc': now(), 'command': command,
                                         'prompt_sha256': hashlib.sha256(text.encode()).hexdigest(), 'limit_seconds': LIMIT})
    started, timed_out = time.perf_counter(), False
    with (destination / 'events.jsonl').open('wb') as out, (destination / 'stderr.txt').open('wb') as err:
        process = subprocess.Popen(command, cwd=folder, env=environment(folder), stdin=subprocess.PIPE,
                                   stdout=out, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        write(destination / 'process.json', {'pid': process.pid, 'started_utc': now()})
        try:
            process.communicate(text.encode(), timeout=LIMIT)
        except subprocess.TimeoutExpired:
            timed_out = True
            subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True)
            process.wait(timeout=20)
    parsed = parse_events(destination / 'events.jsonl')
    result = {'id': identity, 'finished_utc': now(), 'wall_seconds': time.perf_counter()-started,
              'exit_code': process.returncode, 'timed_out': timed_out, **parsed}
    result['known_completion'] = bool(parsed['completed_turns'] and parsed['usage'] and
                                     not timed_out and not parsed['malformed'] and process.returncode == 0)
    write(destination / 'execution.json', result)
    return result


def collect():
    manifest = read(RUN / 'manifest.json')
    if any(digest(ROOT / p) != expected for p, expected in manifest['bindings'].items()):
        raise ValueError('Frozen source binding changed')
    if digest(shutil.which('codex')) != manifest['client']['executable_sha256']:
        raise ValueError('Native executable changed')
    for row in manifest['schedule']:
        identity = row['id']
        destination = RUN / 'episodes' / identity
        if (destination / 'admission.json').exists():
            if not (destination / 'result.json').exists() or not continuation_allowed(read(destination / 'result.json')):
                raise ValueError('Interrupted or incomplete admitted identity; do not repeat or silently continue')
            continue
        folder = install_fixture(ACTORS / 'episodes' / identity, identity)
        subprocess.run(['git', 'init', '-q'], cwd=folder, check=True)
        subprocess.run(['git', '-c', 'core.autocrlf=false', 'add', '.'], cwd=folder, check=True, capture_output=True)
        bindings = install_tools(folder)
        preflight = sandbox(folder, identity)
        before = snapshot(folder)
        text = prompt(identity)
        if hashlib.sha256(text.encode()).hexdigest() != row['prompt_sha256']:
            raise ValueError('Frozen prompt changed')
        execution = execute(identity, folder, text, destination)
        changed, patch = diff(before, snapshot(folder))
        write(destination / 'changes.json', changed)
        (destination / 'patch.diff').write_text(patch, encoding='utf-8', newline='\n')
        immutable = bindings == tool_bindings(folder)
        model_unchanged = identity != 'planner' or (folder / 'hypothesis-model.json').read_text(encoding='utf-8') == fixture(identity)['hypothesis-model.json']
        calls = []
        if (folder / '.context-tool/calls.jsonl').exists():
            shutil.copyfile(folder / '.context-tool/calls.jsonl', destination / 'helper_calls.jsonl')
            calls = [json.loads(line) for line in (destination / 'helper_calls.jsonl').read_text(encoding='utf-8').splitlines()]
        grade_folder = install_fixture(WORK / 'grading' / identity, identity)
        apply_production_changes(grade_folder, changed)
        grade = run_local_tests(grade_folder)
        write(destination / 'grade.json', grade)
        events = []
        for line in (destination / 'events.jsonl').read_text(encoding='utf-8').splitlines():
            try:
                events.append(json.loads(line))
            except ValueError:
                pass  # parse_events already preserves malformed-line accounting.
        mechanism = inspect_mechanism(identity, calls, events, preflight['source_snapshot_sha256'])
        trusted_passed = grade['exit_code'] == 0 and not grade['timed_out']
        result = {**execution, 'helper_unchanged': immutable, 'public_model_unchanged': model_unchanged,
                  'trusted_patch_passed': trusted_passed, **mechanism,
                  'helper_calls': len(calls),
                  'exposure_passed': execution['known_completion'] and immutable and model_unchanged and
                     trusted_passed and mechanism['mechanism_observed'] and not execution['unsupported_items'] and not execution['errors']}
        write(destination / 'result.json', result)
        print(json.dumps({k: result[k] for k in ('id', 'known_completion', 'trusted_patch_passed', 'mechanism_observed', 'exposure_passed', 'usage')}), flush=True)
        if not continuation_allowed(result):
            raise ValueError('Stop new admissions after infrastructure/access/binding failure')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('setup', 'client', 'freeze', 'collect'))
    globals()[parser.parse_args().action]()


if __name__ == '__main__':
    main()

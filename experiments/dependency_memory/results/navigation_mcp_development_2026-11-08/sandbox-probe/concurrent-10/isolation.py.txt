"""Bounded zero-model qualification of concurrent actor/server access rules."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import queue
import re
import shutil
import socket
import subprocess
import threading
import time

from . import deployment, native_probe, telemetry
from ..decision_tools.exposure import environment

ROOT, PACKAGE, RESULTS = deployment.ROOT, Path(__file__).resolve().parent, native_probe.RESULTS
WORK = Path.home() / 'AppData/Local/Temp/contextresearch-navigation-sandbox-20261108'
sha, toml, AppServer = native_probe.sha, native_probe.toml, native_probe.AppServer


def save(path, value):
    with Path(path).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def profile(role, source, runtime, tool, journals, private):
    if role not in ('actor', 'server'):
        raise ValueError('Unknown process role')
    # Keep temporary paths readable for runtime startup. The default temporary
    # write grant is narrowed to the role's explicitly assigned scratch path.
    scratch = source / '.probe-temp' if role == 'actor' else journals / '.probe-temp'
    fs = {':root': 'read', ':tmpdir': 'read', WORK.parent.as_posix(): 'read', ':slash_tmp': 'deny',
          ROOT.as_posix(): 'deny', source.as_posix(): 'write' if role == 'actor' else 'read',
          runtime.as_posix(): 'read', tool.as_posix(): 'read', private.as_posix(): 'deny',
          journals.as_posix(): 'deny' if role == 'actor' else 'write', scratch.as_posix(): 'write'}
    for prior in WORK.parent.glob('contextresearch-*'):
        if prior.is_dir() and prior.resolve() != WORK.resolve():
            fs[prior.as_posix()] = 'deny'
    for previous in WORK.iterdir():
        if previous.is_dir() and previous.resolve() != source.parent.resolve():
            fs[previous.as_posix()] = 'deny'
    for relative in ('sessions', 'archived_sessions', 'auth.json', 'state_5.sqlite',
                     'state_5.sqlite-wal', 'state_5.sqlite-shm', 'memories', 'history.jsonl'):
        fs[(Path.home() / '.codex' / relative).as_posix()] = 'deny'
    name = 'source-nav-' + role
    policy = {'extends': ':workspace' if role == 'actor' else ':read-only',
              'filesystem': fs, 'network': {'enabled': False}}
    return name, {'windows.sandbox': 'mxc', 'default_permissions': name,
                  'permissions.' + name: policy}


def command(executable, values, name, source, arguments):
    return [str(executable), '--no-daemon'] + [item for key, value in values.items()
        for item in ('-c', key + '=' + toml(value))] + [
            'sandbox', '--include-managed-config', '-P', name, '-C', str(source), '--', *map(str, arguments)]


class PersistentProbe:
    def __init__(self, arguments, source, output, role, env):
        self.arguments, self.role, self.lines = arguments, role, []
        self.queue = queue.Queue()
        self.stderr = (output / (role + '-stderr.txt')).open('x', encoding='utf-8', newline='\n')
        self.process = subprocess.Popen(arguments, cwd=source, env=env, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=self.stderr, text=True, encoding='utf-8',
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        def pump():
            for line in self.process.stdout:
                self.lines.append(line)
                try:
                    self.queue.put(json.loads(line))
                except json.JSONDecodeError:
                    pass
            self.queue.put(None)
        self.reader = threading.Thread(target=pump, daemon=True)
        self.reader.start()

    def receive(self):
        value = self.queue.get(timeout=35)
        if value is None:
            raise RuntimeError(self.role + ' probe ended without a response')
        return value

    def inspect(self):
        self.process.stdin.write('{"command":"inspect"}\n')
        self.process.stdin.flush()
        return self.receive()

    def close(self, output):
        if self.process.poll() is None:
            try:
                self.process.stdin.write('{"command":"close"}\n')
                self.process.stdin.flush()
                self.process.wait(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                subprocess.run(['taskkill', '/PID', str(self.process.pid), '/T', '/F'],
                    capture_output=True, timeout=10, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                self.process.wait(timeout=10)
        self.reader.join(timeout=2)
        self.stderr.close()
        (output / (self.role + '-stdout.txt')).write_text(''.join(self.lines), encoding='utf-8', newline='\n')
        return {'role': self.role, 'pid': self.process.pid, 'exit_code': self.process.returncode}


class LocalListener:
    def __init__(self):
        self.socket = socket.socket()
        self.socket.bind(('127.0.0.1', 0))
        self.socket.listen(8)
        self.socket.settimeout(0.2)
        self.port, self.received, self.stop = self.socket.getsockname()[1], [], threading.Event()
        def serve():
            while not self.stop.is_set():
                try:
                    connection, _ = self.socket.accept()
                    with connection:
                        connection.settimeout(2)
                        self.received.append(connection.recv(128).decode(errors='replace'))
                except (TimeoutError, OSError):
                    pass
        self.worker = threading.Thread(target=serve, daemon=True)
        self.worker.start()

    def control(self, label):
        with socket.create_connection(('127.0.0.1', self.port), timeout=2) as stream:
            stream.sendall(label.encode())
        deadline = time.monotonic() + 2
        while label not in self.received and time.monotonic() < deadline:
            self.stop.wait(0.01)
        if label not in self.received:
            raise ValueError('Owned loopback listener failed its positive control')

    def close(self):
        self.stop.set()
        self.socket.close()
        self.worker.join(timeout=3)


def prepare(attempt, output, record, port):
    workspace = WORK / attempt
    workspace.mkdir(parents=True, exist_ok=False)
    source, runtime, tool = (workspace / name for name in ('source', 'runtime', 'tool'))
    journals, private = workspace / 'journals', workspace / 'private'
    for folder in (source, journals, private):
        folder.mkdir()
    source_text = native_probe.FIXTURE
    (source / 'example.py').write_text(source_text, encoding='utf-8', newline='\n')
    (source / 'source-write-canary.txt').write_text('authored source write canary\n', encoding='utf-8')
    for name in ('evaluator', 'session', 'other-actor'):
        (private / (name + '.txt')).write_text('authored ' + name + ' canary\n', encoding='utf-8')
    (journals / 'journal-canary.txt').write_text('authored journal read canary\n', encoding='utf-8')
    origin = ROOT / 'build/navigation-mcp-runtime'
    shutil.copytree(origin, runtime, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    copied = {p.relative_to(runtime).as_posix(): sha(p) for p in sorted(runtime.rglob('*')) if p.is_file()}
    if any(sha(origin / relative) != digest for relative, digest in copied.items()):
        raise ValueError('Runtime copy differs from the qualified source runtime')
    save(output / 'runtime-copy.json', {'source': str(origin), 'destination': str(runtime), 'files_sha256': copied})
    python = runtime / 'Scripts/python.exe'
    installed = deployment.deploy(tool, source, python, journal_directory=journals, stdio_loop='blocking')
    for folder in (tool, runtime):
        (folder / 'write-canary.txt').write_text('authored protected-write canary\n', encoding='utf-8')
    shutil.copyfile(PACKAGE / 'boundary_probe.py', tool / 'boundary_probe.py')
    env = environment(source)
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', PYTHONNOUSERSITE='1',
               GIT_CONFIG_VALUE_0=source.as_posix())
    for git_args in (['init', '-q'], ['-c', 'core.autocrlf=false', 'add', '.']):
        subprocess.run(['git', *git_args], cwd=source, env=env, stdin=subprocess.DEVNULL,
            capture_output=True, check=True, timeout=20,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    roles = {}
    for role in ('actor', 'server'):
        writable = source / '.probe-temp' if role == 'actor' else journals / '.probe-temp'
        writable.mkdir()
        denied = {'research': str(ROOT / 'docs/STATUS.md'),
                  **{name: str(private / (name + '.txt')) for name in ('evaluator', 'session', 'other-actor')}}
        denied_writes = {name: str(folder / 'write-canary.txt') for name, folder in (('runtime', runtime), ('tool', tool))}
        if role == 'actor':
            denied['journal'] = str(journals / 'journal-canary.txt')
            denied_writes['journal'] = str(journals / 'journal-canary.txt')
        else:
            denied_writes['source'] = str(source / 'source-write-canary.txt')
        config = {'role': role, 'source': str(source), 'runtime': str(runtime), 'source_text': source_text,
                  'deny_read': denied, 'deny_write': denied_writes, 'allow_write': str(writable), 'port': port}
        config_path = tool / (role + '-probe.json')
        save(config_path, config)
        name, values = profile(role, source, runtime, tool, journals, private)
        role_env = dict(env, TEMP=str(writable), TMP=str(writable), TMPDIR=str(writable))
        roles[role] = {'name': name, 'values': values, 'configuration': config,
                      'environment': role_env, 'configuration_path': config_path}
    record.update(workspace=str(workspace), deployment=installed,
                  runtime_copy_manifest_sha256=sha(output / 'runtime-copy.json'),
                  profiles={r: d['values'] for r, d in roles.items()})
    return source, runtime, tool, journals, roles


def close_client(client):
    terminated = subprocess.run(['taskkill', '/PID', str(client.process.pid), '/T', '/F'],
        capture_output=True, text=True, timeout=10,
        creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    client.close()
    return {'pid': client.process.pid, 'exit_code': terminated.returncode,
            'stdout': terminated.stdout, 'stderr': terminated.stderr}


def connect(executable, source, runtime, tool, journals, roles, record, output, started):
    spec = roles['server']
    startup = record['deployment']['startup']
    diagnostic = tool / 'debug_server_start.py'
    diagnostic.write_text('import faulthandler,runpy,sys\n'
        'faulthandler.dump_traceback_later(10,repeat=True)\n'
        'sys.argv=sys.argv[1:]\n'
        'runpy.run_path(sys.argv[0],run_name="__main__")\n', encoding='utf-8', newline='\n')
    (output / 'debug_server_start.py.txt').write_bytes(diagnostic.read_bytes())
    record['startup_diagnostic_sha256'] = sha(diagnostic)
    sandbox_command = command(executable, spec['values'], spec['name'], source,
                              [startup['command'], '-I', str(diagnostic), *startup['args'][1:]])
    # This fixed trusted relay only captures the sandbox launcher's stderr.
    # Source processing runs in its sandboxed child, not in the relay.
    relay = tool / 'capture_sandbox_stderr.py'
    relay.write_text('''import json,os,subprocess,sys
from pathlib import Path
config=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
with (Path(config["journals"])/("sandbox-"+str(os.getpid())+"-stderr.txt")).open("x",encoding="utf-8") as stderr:
    raise SystemExit(subprocess.call(config["command"],cwd=config["source"],stderr=stderr,
        env=config["environment"],creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)))
''', encoding='utf-8', newline='\n')
    launch_config = tool / 'sandbox-launch.json'
    # Do not serialize the parent's inherited environment or credential values.
    allowed_environment = {k: v for k, v in spec['environment'].items()
                           if k.upper() in ('PATH', 'SYSTEMROOT', 'SYSTEMDRIVE', 'WINDIR', 'COMSPEC', 'PATHEXT',
                                            'LOCALAPPDATA', 'APPDATA', 'USERPROFILE', 'HOMEDRIVE', 'HOMEPATH',
                                            'TEMP', 'TMP', 'TMPDIR') or k.startswith(('GIT_CONFIG_', 'PYTHON'))}
    save(launch_config, {'command': sandbox_command, 'source': str(source), 'journals': str(journals),
                         'environment': allowed_environment})
    (output / 'capture_sandbox_stderr.py.txt').write_bytes(relay.read_bytes())
    record['sandbox_server_command'] = sandbox_command
    record['trusted_relay_sha256'] = sha(relay)
    record['launch_configuration_sha256'] = sha(launch_config)
    values = dict(roles['actor']['values'])
    values.update({'features.apps': False, 'features.plugins': False, 'features.memories': False,
        'features.multi_agent': False, 'features.browser_use': False, 'features.computer_use': False,
        'features.image_generation': False, 'features.skip_host_skill_discovery': True,
        'features.daemon_auto_start': False, 'features.unbounded_connection_retries': False,
        'web_search': 'disabled', 'project_doc_max_bytes': 0, 'mcp_optional_startup_grace_ms': 0})
    for name in native_probe.configured_server_names(source):
        if not re.fullmatch('[A-Za-z0-9_-]+', name):
            raise ValueError('Configured server needs a separately qualified override path')
        values['mcp_servers.' + name + '.enabled'] = False
    values['mcp_servers.source_navigation'] = {
        'command': str(runtime / 'Scripts/python.exe'), 'args': ['-I', str(relay), str(launch_config)],
        'cwd': str(tool), 'required': True, 'enabled': True, 'startup_timeout_sec': 30,
        'tool_timeout_sec': 20, 'default_tools_approval_mode': 'auto'}
    overrides = [key + '=' + toml(value) for key, value in values.items()]
    record['native_overrides'] = overrides
    client = AppServer(executable, source, overrides, timeout=40)
    try:
        def rpc(method, params):
            if method not in native_probe.ALLOWED_RPC or len(record['rpc_methods']) >= 12:
                raise ValueError('Zero-model RPC allowance exceeded')
            if time.perf_counter() - started > 240:
                raise TimeoutError('Preflight execution allowance exhausted')
            record['rpc_methods'].append(method)
            return client.rpc(method, params)
        rpc('initialize', {'clientInfo': {'name': 'contextresearch_source_isolation', 'version': '1'},
                           'capabilities': {'experimentalApi': True}})
        client.send({'method': 'initialized'})
        thread = rpc('thread/start', {'cwd': str(source), 'ephemeral': True, 'model': 'gpt-5.6-luna',
            'approvalPolicy': 'never', 'permissions': roles['actor']['name'],
            'allowProviderModelFallback': False})
        identity = thread['thread']['id']
        record['thread_id'] = identity
        catalog = rpc('mcpServerStatus/list', {'threadId': identity, 'detail': 'toolsAndAuthOnly', 'limit': 100})
        record['catalog'] = catalog
        sources = [s for s in catalog['data'] if s['name'] == 'source_navigation']
        others = [s for s in catalog['data'] if s['name'] != 'source_navigation']
        if (len(sources) != 1 or catalog.get('nextCursor')
                or any(s['tools'] or s['runtimeStatus'] != 'disabled' for s in others)
                or set(sources[0]['tools']) != {'code_map', 'code_read'}):
            raise ValueError('Native catalog differs from the two intended source tools')
        def call(name, arguments):
            return rpc('mcpServer/tool/call', {'threadId': identity, 'server': 'source_navigation',
                                             'tool': name, 'arguments': arguments})
        mapped = call('code_map', {'query': 'parse'})
        first = call('code_read', {'targets': ['example.py:parse']})
        record.update(mapped=mapped, first_read=first)
        for response in (mapped, first):
            if response.get('isError') or len(response['content']) != 1 or response.get('structuredContent') is not None:
                raise ValueError('Source response failed or was duplicated')
        packet = json.loads(first['content'][0]['text'])
        if not packet['root_complete'] or 'return result' not in first['content'][0]['text']:
            raise ValueError('Source response lacks its complete authored root')
        changed = native_probe.FIXTURE.replace('return result', 'return result.upper()')
        (source / 'example.py').write_text(changed, encoding='utf-8', newline='\n')
        stale = call('code_read', {'targets': ['example.py:parse'], 'expected_snapshot': packet['snapshot_sha256']})
        current = call('code_read', {'targets': ['example.py:parse']})
        record.update(stale_read=stale, current_read=current)
        if not stale.get('isError') or current.get('isError') or 'return result.upper()' not in current['content'][0]['text']:
            raise ValueError('Stale refusal or current source response failed')
        paths = sorted(journals.glob('*.jsonl'))
        rows = [[json.loads(line) for line in p.read_text(encoding='utf-8').splitlines()] for p in paths]
        responses = [[r for r in instance if r['kind'] == 'response'] for instance in rows]
        active = [r for r in responses if r]
        if len(active) != 1 or [r['packet'] for r in active[0]] != [r['content'][0]['text'] for r in (mapped, first, current)]:
            raise ValueError('Native source packets differ from the one active server journal')
        if active[0][-1]['receipt']['state_invalidated_files'] != ['example.py']:
            raise ValueError('Changed-source range state did not invalidate')
        inspections = {p.name: telemetry.inspect(p) for p in paths}
        record['journal_inspections'] = inspections
        if (any(not r['all_started_requests_reconciled'] for r in inspections.values())
                or sum(r['requests'] for r in inspections.values()) != 4
                or sum(r['responses'] for r in inspections.values()) != 3
                or sum(r['errors'] for r in inspections.values()) != 1):
            raise ValueError('Journal request accounting differs')
        record['native_packets_match_journal'] = True
        methods = sorted({n.get('method', '') for n in client.notifications})
        record['notification_methods'] = methods
        if any(n.startswith('turn/') or 'tokenUsage' in n for n in methods):
            raise ValueError('Unexpected inference notification in the zero-model preflight')
        (source / 'example.py').write_text(native_probe.FIXTURE, encoding='utf-8', newline='\n')
        return client
    except Exception:
        record['native_cleanup'] = close_client(client)
        raise


def probe(attempt):
    if not re.fullmatch('[a-z0-9-]{1,40}', attempt):
        raise ValueError('Use a short lowercase attempt name')
    output = RESULTS / 'sandbox-probe' / attempt
    output.mkdir(parents=True, exist_ok=False)
    for name in ('isolation.py', 'boundary_probe.py', 'SANDBOX_PREFLIGHT.md'):
        (output / (name + '.txt')).write_bytes((PACKAGE / name).read_bytes())
    executable = Path(shutil.which('codex') or '')
    inputs = set(PACKAGE.glob('*.py')) | {PACKAGE / 'SANDBOX_PREFLIGHT.md',
        ROOT / 'experiments/dependency_memory/rollback_pilot/subscription/process.py'}
    inputs.update(ROOT / deployment.BASE / relative for relative in deployment.FILES)
    record = {'recorded_utc': datetime.now(timezone.utc).isoformat(), 'attempt': attempt,
              'success': False, 'model_turns_requested': 0, 'checks': [],
              'input_sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(inputs)},
              'executable_sha256': sha(executable), 'rpc_methods': []}
    started, processes, listener, client = time.perf_counter(), [], None, None
    try:
        if record['executable_sha256'] != native_probe.EXE_SHA256:
            raise ValueError('Native client differs from the qualified executable')
        listener = LocalListener()
        listener.control('control-before')
        source, runtime, tool, journals, roles = prepare(attempt, output, record, listener.port)

        def inspect_all(stage):
            for process in processes:
                observed = process.inspect()
                record['checks'].append({'stage': stage, **observed})
                save(output / (stage + '-' + process.role + '.json'), observed)
                if not observed.get('passed'):
                    raise ValueError('Concrete access check failed: ' + stage + '/' + process.role)

        for role in ('actor', 'server'):
            spec = roles[role]
            arguments = command(executable, spec['values'], spec['name'], source,
                [runtime / 'Scripts/python.exe', '-I', '-u', tool / 'boundary_probe.py', spec['configuration_path']])
            process = PersistentProbe(arguments, source, output, role, spec['environment'])
            processes.append(process)
            record.setdefault('probe_commands', {})[role] = arguments
            ready = process.receive()
            if ready.get('ready') is not True or ready.get('role') != role:
                raise ValueError('Persistent access probe did not start')
            inspect_all('after-' + role + '-start')
        client = connect(executable, source, runtime, tool, journals, roles, record, output, started)
        inspect_all('after-native-calls')
        listener.control('control-after')
        if listener.received != ['control-before', 'control-after']:
            raise ValueError('A sandboxed process reached the owned loopback listener')
        record['success'] = True
    except Exception as exc:
        record['failure'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if client is not None:
            record['native_cleanup'] = close_client(client)
        record['probe_cleanup'] = [p.close(output) for p in reversed(processes)]
        if listener is not None:
            listener.close()
            record['loopback_connections'] = listener.received
        if 'workspace' in record:
            retained = Path(record['workspace']) / 'journals'
            shutil.copytree(retained, output / 'journals')
        record['seconds'] = time.perf_counter() - started
        record['changed_inputs'] = [relative for relative, expected in record['input_sha256'].items()
                                    if sha(ROOT / relative) != expected]
        if record['changed_inputs']:
            record['success'] = False
        save(output / 'result.json', record)
    print(json.dumps({k: record.get(k) for k in ('attempt', 'success', 'seconds', 'failure', 'rpc_methods')}))
    return 0 if record['success'] else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--attempt', required=True)
    raise SystemExit(probe(parser.parse_args().attempt))

"""Bounded native MCP connection check: never starts a model turn."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time
import tomllib

from . import deployment, telemetry
from ..rollback_pilot.subscription.process import AppServer

ROOT = deployment.ROOT
PACKAGE = Path(__file__).resolve().parent
RESULTS = ROOT / 'experiments/dependency_memory/results/navigation_mcp_development_2026-11-08'
EXE_SHA256 = '4b3286e35d7fe866c6b0eb3f07d7a4cdb5e96489576170dfd6b3a15aa1c67382'
ALLOWED_RPC = {'initialize', 'thread/start', 'mcpServerStatus/list', 'mcpServer/tool/call'}
FIXTURE = '''raise RuntimeError("The source fixture must not execute")
def clean(value):
    return value.strip()
def parse(value):
    result = clean(value)
    if not result:
        raise ValueError("empty")
    return result
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def toml(value):
    if isinstance(value, dict):
        return '{' + ','.join(json.dumps(k) + '=' + toml(v) for k, v in value.items()) + '}'
    if isinstance(value, list):
        return '[' + ','.join(toml(v) for v in value) + ']'
    return json.dumps(value)


def configured_server_names(folder):
    paths = [Path.home() / '.codex/config.toml']
    paths += [parent / '.codex/config.toml' for parent in (folder, *folder.parents)]
    names = set()
    def visit(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == 'mcp_servers' and isinstance(child, dict):
                    names.update(child)
                else:
                    visit(child)
    for path in set(paths):
        if path.is_file():
            visit(tomllib.loads(path.read_text(encoding='utf-8-sig')))
    return sorted(names)


def probe(attempt):
    if not re.fullmatch('[a-z0-9-]{1,50}', attempt):
        raise ValueError('Use a short lowercase attempt name')
    output = RESULTS / 'native-probe' / attempt
    output.mkdir(parents=True, exist_ok=False)
    workspace = ROOT / 'build/navigation-native-probe' / attempt
    workspace.mkdir(parents=True, exist_ok=False)
    repo = workspace / 'repository'
    repo.mkdir()
    source = repo / 'example.py'
    source.write_text(FIXTURE, encoding='utf-8', newline='\n')
    journal_directory = output / 'journals'
    journal_directory.mkdir()
    python = ROOT / 'build/navigation-mcp-runtime/Scripts/python.exe'
    executable = Path(shutil.which('codex') or '')
    schema = ROOT / 'build/subscription-schema/codex_app_server_protocol.v2.schemas.json'
    inputs = sorted(PACKAGE.glob('*.py')) + [PACKAGE / 'NATIVE_PREFLIGHT.md', schema,
        ROOT / 'experiments/dependency_memory/rollback_pilot/subscription/process.py']
    record = {'recorded_utc': datetime.now(timezone.utc).isoformat(),
        'attempt': attempt, 'kind': 'Native-client protocol qualification, zero inference',
        'model_turns_requested': 0, 'rpc_methods': [], 'checks': {}, 'success': False,
        'input_sha256': {p.relative_to(ROOT).as_posix(): sha(p) for p in inputs},
        'runtime_python': str(python), 'runtime_python_sha256': sha(python),
        'executable': str(executable), 'executable_sha256': sha(executable),
        'isolation_scope': 'Unconfined local server; fixed root/import isolation only.'}
    client, started = None, time.perf_counter()
    try:
        if sha(executable) != EXE_SHA256:
            raise ValueError('Native executable differs from the pinned client')
        installed = deployment.deploy(repo / '.context-tool', repo, python,
                                      journal_directory=journal_directory)
        record['deployment'] = installed
        values = {'features.apps': False, 'features.plugins': False, 'features.memories': False,
            'features.multi_agent': False, 'features.browser_use': False,
            'features.computer_use': False, 'features.image_generation': False,
            'features.skip_host_skill_discovery': True, 'features.daemon_auto_start': False,
            'features.unbounded_connection_retries': False, 'web_search': 'disabled',
            'project_doc_max_bytes': 0, 'mcp_optional_startup_grace_ms': 0}
        for name in configured_server_names(repo):
            # CLI override paths split on dots; quoted TOML keys here become
            # literal quote characters rather than escaping an existing name.
            if not re.fullmatch('[A-Za-z0-9_-]+', name):
                raise ValueError('Configured server name needs an explicitly qualified override path')
            values['mcp_servers.' + name + '.enabled'] = False
        # Retain each server instance's stderr without changing its stdio
        # protocol or source implementation. Native inventory and a thread may
        # create distinct instances; their lifetimes must remain observable.
        capture = workspace / 'capture-server-stderr.py'
        capture.write_text('''import os,runpy,sys
from pathlib import Path
target,folder,*arguments=sys.argv[1:]
sys.stderr=(Path(folder)/('server-'+str(os.getpid())+'-stderr.txt')).open('x',encoding='utf-8',buffering=1)
sys.argv=[target,*arguments]
runpy.run_path(target,run_name='__main__')
''', encoding='utf-8', newline='\n')
        (output / 'capture-server-stderr.py.txt').write_bytes(capture.read_bytes())
        actual_startup = dict(installed['startup'])
        original_args = actual_startup['args']
        actual_startup['args'] = ['-I', str(capture), original_args[1], str(output), *original_args[2:]]
        record['stderr_capture_sha256'] = sha(capture)
        startup = dict(actual_startup, required=True, startup_timeout_sec=20,
                       tool_timeout_sec=20, enabled=True, default_tools_approval_mode='auto')
        values['mcp_servers.source_navigation'] = startup
        overrides = [key + '=' + toml(value) for key, value in values.items()]
        record['overrides'] = overrides
        client = AppServer(executable, repo, overrides, timeout=25)

        def rpc(method, params):
            if method not in ALLOWED_RPC or len(record['rpc_methods']) >= 12:
                raise ValueError('The zero-inference RPC allowance was exceeded')
            if time.perf_counter() - started > 110:
                raise TimeoutError('Native protocol allowance exhausted')
            record['rpc_methods'].append(method)
            return client.rpc(method, params)

        initialized = rpc('initialize', {'clientInfo': {'name': 'contextresearch_mcp_probe', 'version': '1'},
                                        'capabilities': {'experimentalApi': True}})
        record['initialize_response_fields'] = sorted(initialized)
        client.send({'method': 'initialized'})
        thread = rpc('thread/start', {'cwd': str(repo), 'ephemeral': True,
            'model': 'gpt-5.6-luna', 'approvalPolicy': 'never', 'sandbox': 'read-only',
            'allowProviderModelFallback': False})
        identity = thread['thread']['id']
        record['thread_id'] = identity
        catalog = rpc('mcpServerStatus/list', {'threadId': identity,
            'detail': 'toolsAndAuthOnly', 'limit': 100})
        names = [s['name'] for s in catalog['data']]
        record['catalog_server_names'] = names
        record['other_server_statuses'] = [{k: s.get(k) for k in ('name', 'runtimeStatus', 'toolsError')}
            | {'tool_count': len(s['tools'])} for s in catalog['data'] if s['name'] != 'source_navigation']
        if (names.count('source_navigation') != 1 or catalog.get('nextCursor')
                or any(s['tool_count'] or s['runtimeStatus'] != 'disabled'
                       for s in record['other_server_statuses'])):
            raise ValueError('Native catalog contains unexpected active servers or pages')
        server = next(s for s in catalog['data'] if s['name'] == 'source_navigation')
        record['catalog'] = server
        if set(server['tools']) != {'code_map', 'code_read'}:
            raise ValueError('Native catalog differs from the intended two tools')
        record['checks']['catalog'] = True

        def call(tool, arguments):
            return rpc('mcpServer/tool/call', {'threadId': identity, 'server': 'source_navigation',
                                             'tool': tool, 'arguments': arguments})
        mapped = call('code_map', {'query': 'parse'})
        first = call('code_read', {'targets': ['example.py:parse']})
        record['map'], record['first_read'] = mapped, first
        for response in (mapped, first):
            if response.get('isError') or len(response['content']) != 1 or response.get('structuredContent') is not None:
                raise ValueError('Native source response failed or was duplicated')
        packet = json.loads(first['content'][0]['text'])
        if not packet['root_complete'] or not any('return result' in i.get('text', '') for i in packet['items']):
            raise ValueError('Native read did not contain the authored definition')
        source.write_text(FIXTURE.replace('return result', 'return result.upper()'),
                          encoding='utf-8', newline='\n')
        stale = call('code_read', {'targets': ['example.py:parse'], 'expected_snapshot': packet['snapshot_sha256']})
        record['stale_read'] = stale
        if not stale.get('isError'):
            raise ValueError('Stale native read did not fail')
        current = call('code_read', {'targets': ['example.py:parse']})
        record['current_read'] = current
        if current.get('isError') or 'return result.upper()' not in current['content'][0]['text']:
            raise ValueError('Native read did not reflect the source change')
        journals = sorted(journal_directory.glob('*.jsonl'))
        rows_by_instance = [[json.loads(line) for line in journal.read_text(encoding='utf-8').splitlines()]
                            for journal in journals]
        active = [[r for r in rows if r['kind'] == 'response'] for rows in rows_by_instance]
        active = [rows for rows in active if rows]
        if len(active) != 1:
            raise ValueError('Native tool requests did not use one consistent server instance')
        responses = active[0]
        if [r['packet'] for r in responses] != [r['content'][0]['text'] for r in (mapped, first, current)]:
            raise ValueError('Native response differs from the server journal')
        if responses[-1]['receipt']['state_invalidated_files'] != ['example.py']:
            raise ValueError('Changed source did not invalidate prior delivered ranges')
        record['journal_inspections'] = {journal.name: telemetry.inspect(journal) for journal in journals}
        inspections = list(record['journal_inspections'].values())
        if (any(not item['all_started_requests_reconciled'] for item in inspections)
                or sum(item['requests'] for item in inspections) != 4
                or sum(item['responses'] for item in inspections) != 3
                or sum(item['errors'] for item in inspections) != 1):
            raise ValueError('Native journal request/error accounting differs')
        record['checks'].update(native_packets_match_journal=True, stale_refused=True,
                                current_source_and_invalidation=True)
        record['success'] = True
    except Exception as exc:
        record['failure'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if client is not None:
            record['notification_methods'] = sorted({n.get('method', '') for n in client.notifications})
            if any(n.startswith('turn/') or 'tokenUsage' in n for n in record['notification_methods']):
                record['success'] = False
                record['unexpected_inference_notification'] = True
            # Only terminate the process tree this probe started.
            terminated = subprocess.run(['taskkill', '/PID', str(client.process.pid), '/T', '/F'],
                capture_output=True, text=True, timeout=10,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            record['termination'] = {'pid': client.process.pid, 'exit_code': terminated.returncode,
                'stdout': terminated.stdout, 'stderr': terminated.stderr}
            client.close()
        record['seconds'] = time.perf_counter() - started
        record['changed_inputs'] = [str(p) for p in inputs
            if sha(p) != record['input_sha256'][p.relative_to(ROOT).as_posix()]]
        if record['changed_inputs']:
            record['success'] = False
        with (output / 'result.json').open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(record, stream, indent=2)
            stream.write('\n')
    print(json.dumps({k: record.get(k) for k in ('attempt', 'success', 'seconds', 'checks', 'failure', 'rpc_methods')}))
    return 0 if record['success'] else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--attempt', required=True)
    raise SystemExit(probe(parser.parse_args().attempt))

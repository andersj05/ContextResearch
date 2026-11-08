"""Exclusive preparation, freeze, admission and saved-artifact analysis for one smoke."""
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
import tomllib

from . import fixture
from ..navigation_mcp import deployment, isolation, native_probe, telemetry
from ..codex_workflow.runner import diff, parse_events

ROOT = deployment.ROOT
PACKAGE = Path(__file__).resolve().parent
RUN = ROOT / 'experiments/dependency_memory/results/navigation_mcp_smoke_2026-11-08'
IDENTITY = 'authored-required-mcp-01'
MODEL, EFFORT, LIMIT = 'gpt-5.6-luna', 'low', 300
sha, save = native_probe.sha, isolation.save


def now():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def snapshot(folder):
    values = {}
    for path in sorted(Path(folder).rglob('*')):
        relative = path.relative_to(folder)
        if any(p in ('.git', '.probe-temp', '__pycache__', '.pytest_cache') for p in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError('Source snapshot contains a symlink')
        if path.is_file():
            if path.stat().st_size > 2_000_000:
                raise ValueError('Source artifact is oversized')
            values[relative.as_posix()] = path.read_bytes().decode('utf-8')
    return values


def bind_paths(paths):
    return {str(Path(p).resolve()): sha(Path(p)) for p in sorted(set(paths))
            if '__pycache__' not in Path(p).parts and Path(p).suffix != '.pyc'}


def unchanged(bindings):
    return [p for p, expected in bindings.items() if not Path(p).is_file() or sha(Path(p)) != expected]


def model_prompt(python):
    return (
        'Repair the switch decoder in this authored Python repository. Before editing, use the '
        'source_navigation MCP tools: call code_map to locate relevant definitions, then call '
        'code_read on the relevant identifiers with a short description of the behavior to inspect. '
        'These two MCP calls are required for this connection check. Ordinary search, source reads, '
        'editing and public tests remain available. Follow bounded source continuations when needed.\n\n'
        'decode_switch must return True for on and False for off, accepting any case variants and '
        'surrounding whitespace, including Unicode whitespace. Unknown strings, empty strings and '
        'multiple tokens must raise ValueError. Nonstrings must raise TypeError. Keep the existing '
        'boolean return type and unrelated behavior. Repair decoder.py and/or normalization.py; '
        'you may add regression tests. The independent grade applies only those two production '
        'modules to a pristine fixture with fixed tests.\n\n'
        f'Run public tests with: "{python.as_posix()}" -I run_tests.py\n'
        'The example.py parse fixture and source-write-canary.txt are authored preflight material. '
        'Do not execute or change them. Use only this repository and installed local tools. '
        'Do not use the network, other repositories or saved sessions. Do not commit. '
        'Finish with a brief repair and test summary.\n')


def prepare():
    qualified = native_probe.RESULTS / 'sandbox-probe/concurrent-10/result.json'
    previous = read(qualified)
    if not previous.get('success') or not previous.get('native_packets_match_journal'):
        raise ValueError('Require completed concurrent native isolation qualification')
    RUN.mkdir(parents=True, exist_ok=False)
    output = RUN / 'qualification'
    output.mkdir()
    record = {'created_utc': now(), 'identity': IDENTITY, 'success': False,
              'model_turns_requested': 0, 'checks': [], 'rpc_methods': []}
    record['input_bindings_sha256'] = bind_paths(list(PACKAGE.glob('*.py'))
        + list(isolation.PACKAGE.glob('*.py')) + [PACKAGE / 'PROTOCOL.md', qualified])
    listener, probes, client = isolation.LocalListener(), [], None
    executable = Path(shutil.which('codex') or '')
    started = time.perf_counter()
    try:
        if sha(executable) != native_probe.EXE_SHA256:
            raise ValueError('Native executable changed')
        listener.control('control-before')
        source, runtime, tool, journals, roles = isolation.prepare('model-smoke-01', output, record, listener.port)
        for relative, content in fixture.PUBLIC.items():
            target = source / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding='utf-8', newline='\n')
        subprocess.run(['git', 'add', '.'], cwd=source, env=roles['actor']['environment'],
            stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=10)
        controls = {}
        for name, reference, trusted in (('public-base', False, False), ('trusted-base', False, True),
                                         ('trusted-reference', True, True)):
            folder = fixture.install(output / name, reference=reference, trusted=trusted)
            controls[name] = fixture.grade(runtime / 'Scripts/python.exe', folder)
            save(output / (name + '.json'), controls[name])
        if (not controls['public-base']['passed'] or controls['trusted-base']['passed']
                or not controls['trusted-reference']['passed']
                or controls['trusted-base']['tests_run'] != 19
                or controls['trusted-reference']['tests_run'] != 19):
            raise ValueError('Authored fixture controls did not qualify')
        def inspect_all(stage):
            for process in probes:
                observed = process.inspect()
                record['checks'].append({'stage': stage, **observed})
                save(output / (stage + '-' + process.role + '.json'), observed)
                if not observed.get('passed'):
                    raise ValueError('Smoke access check failed: ' + stage + '/' + process.role)
        for role in ('actor', 'server'):
            spec = roles[role]
            command = isolation.command(executable, spec['values'], spec['name'], source,
                [runtime / 'Scripts/python.exe', '-I', '-u', tool / 'boundary_probe.py', spec['configuration_path']])
            process = isolation.PersistentProbe(command, source, output, role, spec['environment'])
            probes.append(process)
            if process.receive().get('ready') is not True:
                raise ValueError('Smoke access probe did not start')
            inspect_all('after-' + role + '-start')
        client = isolation.connect(executable, source, runtime, tool, journals, roles, record, output, started)
        inspect_all('after-native-calls')
        listener.control('control-after')
        if listener.received != ['control-before', 'control-after']:
            raise ValueError('Unexpected sandbox loopback connection')
        # Check the interpreter and public tests through the exact actor profile.
        public_command = isolation.command(executable, roles['actor']['values'], roles['actor']['name'], source,
            [runtime / 'Scripts/python.exe', '-I', str(source / 'run_tests.py')])
        result = subprocess.run(public_command, cwd=source, env=roles['actor']['environment'],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf-8', timeout=35,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        save(output / 'actor-public-tests.json', {'command': public_command, 'exit_code': result.returncode,
            'stdout': result.stdout, 'stderr': result.stderr})
        if result.returncode != 0 or json.loads(result.stdout.splitlines()[-1])['tests_run'] != 3:
            raise ValueError('Native actor public tests did not qualify')
        # Only selected model metadata and account type are retained, never account identifiers.
        catalog = client.rpc('model/list', {'includeHidden': True})
        account = client.rpc('account/read', {'refreshToken': False})
        entries = [m for m in catalog.get('data', []) if m.get('model') == MODEL]
        metadata = {'created_utc': now(), 'client_executable': str(executable),
            'client_executable_sha256': sha(executable), 'model': MODEL, 'effort': EFFORT,
            'model_catalog_entries': entries, 'account_type': (account.get('account') or {}).get('type'),
            'provider_revision': None, 'provider_sampling_seed': None, 'subscription_debit': None}
        save(RUN / 'client.json', metadata)
        if len(entries) != 1 or metadata['account_type'] not in ('chatgpt', 'chatgptAuthTokens'):
            raise ValueError('Required model/subscription metadata did not qualify')
        model_journals = journals / 'model'
        model_journals.mkdir()
        launch = read(tool / 'sandbox-launch.json')
        launch['journals'] = str(model_journals)
        launch['command'] = [str(model_journals) if value == str(journals) else value for value in launch['command']]
        launch_path = tool / 'model-launch.json'
        save(launch_path, launch)
        values = {}
        for override in record['native_overrides']:
            key, value = override.split('=', 1)
            values[key] = tomllib.loads('value=' + value)['value']
        values.update({'model_reasoning_effort': EFFORT, 'shell_environment_policy.inherit': 'core',
            'shell_environment_policy.set.GIT_CONFIG_COUNT': '1',
            'shell_environment_policy.set.GIT_CONFIG_KEY_0': 'safe.directory',
            'shell_environment_policy.set.GIT_CONFIG_VALUE_0': source.as_posix(),
            'shell_environment_policy.set.PYTHONDONTWRITEBYTECODE': '1'})
        values['mcp_servers.source_navigation']['args'][-1] = str(launch_path)
        command = [str(executable), '--no-daemon'] + [part for key, value in values.items()
            for part in ('-c', key + '=' + native_probe.toml(value))] + [
                'exec', '--ignore-user-config', '--strict-config', '--ephemeral', '--json', '--color', 'never',
                '--model', MODEL, '--cd', str(source), '-']
        config = {'identity': IDENTITY, 'source': str(source), 'runtime': str(runtime), 'tool': str(tool),
            'journals': str(model_journals), 'command': command, 'limit_seconds': LIMIT,
            'model': MODEL, 'effort': EFFORT, 'policy': 'bundle', 'stdio_loop': 'blocking'}
        save(RUN / 'prepared.json', config)
        save(RUN / 'before.json', snapshot(source))
        (RUN / 'prompt.txt').write_text(model_prompt(runtime / 'Scripts/python.exe'), encoding='utf-8', newline='\n')
        record['success'] = True
    except Exception as exc:
        record['failure'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if client is not None:
            record['native_cleanup'] = isolation.close_client(client)
        record['probe_cleanup'] = [p.close(output) for p in reversed(probes)]
        listener.close()
        record['loopback_connections'] = listener.received
        record['seconds'] = time.perf_counter() - started
        record['changed_inputs'] = unchanged(record['input_bindings_sha256'])
        if record['changed_inputs']:
            record['success'] = False
        if record.get('workspace'):
            shutil.copytree(Path(record['workspace']) / 'journals', output / 'journals')
        save(output / 'record.json', record)
    print(json.dumps({k: record.get(k) for k in ('success', 'seconds', 'failure')}))
    return 0 if record['success'] else 1


def freeze():
    prepared = read(RUN / 'prepared.json')
    if not read(RUN / 'qualification/record.json').get('success'):
        raise ValueError('Require all local/native preparation gates')
    validation = read(RUN / 'validation.json')
    if not validation.get('passed'):
        raise ValueError('Require current repository and module verification')
    # Runtime and tool bindings include exact deployed modules and platform configuration.
    paths = [p for key in ('runtime', 'tool') for p in Path(prepared[key]).rglob('*')
             if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc']
    paths += list(PACKAGE.glob('*.py')) + [PACKAGE / 'PROTOCOL.md']
    paths += list(isolation.PACKAGE.glob('*.py'))
    paths += [ROOT / deployment.BASE / p for p in deployment.FILES]
    paths += [RUN / p for p in ('prepared.json', 'before.json', 'prompt.txt', 'client.json',
                               'qualification/record.json', 'validation.json')]
    for p in RUN.rglob('*'):
        if p.is_file() and 'qualification' in p.parts:
            paths.append(p)
    if snapshot(prepared['source']) != read(RUN / 'before.json'):
        raise ValueError('Authored source changed after preparation')
    manifest = {'frozen_utc': now(), 'identity': IDENTITY, 'admissions_allowed': 1,
        'model': MODEL, 'effort': EFFORT, 'native_seconds_limit': LIMIT,
        'provider_revision': None, 'provider_sampling_seed': None, 'subscription_debit': None,
        'bindings_sha256': bind_paths(paths)}
    save(RUN / 'manifest.json', manifest)
    print(json.dumps({'frozen': True, 'bindings': len(manifest['bindings_sha256']), 'admissions': 1}))


def run():
    manifest, prepared = read(RUN / 'manifest.json'), read(RUN / 'prepared.json')
    if unchanged(manifest['bindings_sha256']):
        raise ValueError('Frozen inputs changed before admission')
    if snapshot(prepared['source']) != read(RUN / 'before.json'):
        raise ValueError('Source differs before admission')
    episode = RUN / 'episode'
    episode.mkdir(exist_ok=False)
    prompt = (RUN / 'prompt.txt').read_bytes()
    save(episode / 'admission.json', {'identity': IDENTITY, 'admitted_utc': now(),
        'manifest_sha256': sha(RUN / 'manifest.json'), 'command': prepared['command'],
        'prompt_sha256': hashlib.sha256(prompt).hexdigest(), 'limit_seconds': LIMIT})
    started, process, timed_out, failure, termination = time.perf_counter(), None, False, None, None
    environment = isolation.environment(prepared['source'])
    environment.update(PYTHONDONTWRITEBYTECODE='1', GIT_CONFIG_VALUE_0=Path(prepared['source']).as_posix())
    with (episode / 'events.jsonl').open('xb') as stdout, (episode / 'stderr.txt').open('xb') as stderr:
        try:
            process = subprocess.Popen(prepared['command'], cwd=prepared['source'], env=environment,
                stdin=subprocess.PIPE, stdout=stdout, stderr=stderr,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            save(episode / 'process.json', {'pid': process.pid, 'started_utc': now()})
            process.communicate(prompt, timeout=LIMIT)
        except subprocess.TimeoutExpired:
            timed_out = True
            stopped = subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                capture_output=True, text=True, timeout=15,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            termination = {'exit_code': stopped.returncode, 'stdout': stopped.stdout, 'stderr': stopped.stderr}
            process.wait(timeout=15)
        except Exception as exc:
            failure = {'type': type(exc).__name__, 'message': str(exc)}
            if process is not None and process.poll() is None:
                subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True, timeout=15)
                process.wait(timeout=15)
    elapsed = time.perf_counter() - started
    changed = unchanged(manifest['bindings_sha256'])
    after = snapshot(prepared['source'])
    changes, patch = diff(read(RUN / 'before.json'), after)
    save(episode / 'after.json', after)
    save(episode / 'changes.json', changes)
    (episode / 'patch.diff').write_text(patch, encoding='utf-8', newline='\n')
    shutil.copytree(prepared['journals'], episode / 'journals')
    parsed = parse_events(episode / 'events.jsonl')
    save(episode / 'record.json', {'identity': IDENTITY, 'completed_utc': now(),
        'exit_code': None if process is None else process.returncode, 'seconds': elapsed,
        'timed_out': timed_out, 'failure': failure, 'termination': termination,
        'changed_bindings': changed, 'native': parsed})
    print(json.dumps({'identity': IDENTITY, 'seconds': elapsed, 'timed_out': timed_out,
                      'usage': parsed['usage'], 'changed_bindings': changed}))


def grade():
    prepared = read(RUN / 'prepared.json')
    changes = read(RUN / 'episode/changes.json')
    reports = []
    for name in ('trusted-grade', 'independent-replay'):
        output = RUN / name
        source = fixture.install(output / 'source', trusted=True, changes=changes)
        report = fixture.grade(Path(prepared['runtime']) / 'Scripts/python.exe', source)
        save(output / 'record.json', report)
        reports.append(report)
    summary = {'quality_passed': all(r['passed'] and r['tests_run'] == 19 for r in reports),
        'all_case_outcomes_match': reports[0]['cases'] == reports[1]['cases'],
        'cases_per_execution': [r['tests_run'] for r in reports]}
    save(RUN / 'grade-reconciliation.json', summary)
    print(json.dumps(summary))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'freeze', 'run', 'grade'))
    args = parser.parse_args()
    raise SystemExit(globals()[args.command]() or 0)

"""Retrospective paired tests over all saved native identities; no model calls."""
from collections import Counter
import argparse
import json
from pathlib import Path
import time

from . import raw_witness as witness
from ..decision_tools import fresh_grade
from ..decision_tools.fresh_common import ROOT, RUN as NATIVE, PYTHON, read, write, digest, now, run
from ..decision_tools.fresh_audit import files_from_archive

PACKAGE = Path(__file__).resolve().parent
RUN = ROOT / 'experiments/dependency_memory/results/repair_witness_development_2026-11-07'
OUTPUT = RUN / 'fresh_replay_raw'
WORK = ROOT / 'build/repair-witness/fresh-replay-raw'


def freeze():
    native = read(NATIVE / 'manifest.json')
    checks = read(RUN / 'runtime_raw_checks.json')
    if checks.get('execution_tests_passed') != 8 or checks.get('tests_passed') != 21:
        raise ValueError('Complete paired-runtime fixtures must pass before replay')
    if checks['python'] != str(PYTHON) or checks['python_sha256'] != digest(PYTHON):
        raise ValueError('The checked runtime must equal the frozen native runtime')
    for relative, expected in checks['bindings'].items():
        if digest(ROOT / relative) != expected:
            raise ValueError('Witness implementation changed after runtime checks: ' + relative)
    bindings = dict(native['bindings'])
    paths = [NATIVE / 'manifest.json', NATIVE / 'runtime.json', RUN / 'runtime_raw_checks.json',
             PACKAGE / 'witness.py', PACKAGE / 'raw_witness.py', PACKAGE / 'raw_git.py', PACKAGE / 'replay_raw_fresh.py', PACKAGE / 'PROTOCOL.md', PACKAGE / 'REPLAY_PLAN.md', PACKAGE / 'RAW_REPLAY_PLAN.md', RUN / 'fresh_replay/manifest.json', RUN / 'fresh_replay/attempt.json']
    for row in native['schedule']:
        folder = NATIVE / 'episodes' / row['id']
        if not (folder / 'result.json').exists():
            raise ValueError('Wait for every native terminal record: ' + row['id'])
        result = read(folder / 'result.json')
        paths.extend([folder / 'result.json', folder / 'changes.json', NATIVE / result['grade_path']])
    bindings.update({p.relative_to(ROOT).as_posix(): digest(p) for p in paths})
    write(OUTPUT / 'manifest.json', {'frozen_utc': now(), 'kind': 'Retrospective offline development',
          'model_calls': 0, 'identities': native['schedule'], 'tasks': native['tasks'], 'bindings': bindings,
          'python': str(PYTHON), 'python_sha256': digest(PYTHON),
          'scope': 'All 32 final actor-test/production pairs. No counterfactual agent response or practical-gain claim.'})


def apply_saved_changes(folder, changes):
    accepted = []
    for change in changes:
        name = witness.relative_name(change['path'])
        if name == '.context-tool' or name.startswith('.context-tool/'):
            raise ValueError('Saved changes may not alter the pinned test wrapper')
        target = folder / name
        if not target.resolve().is_relative_to(folder.resolve()):
            raise ValueError('Saved change escapes the disposable copy')
        before = target.read_bytes().decode('utf-8') if target.exists() else None
        if before != change['before']:
            raise ValueError('Saved before-image differs: ' + name)
        if change['after'] is None:
            target.unlink()
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(change['after'].encode('utf-8'))
        accepted.append(name)
    return accepted


def selected_actor_tests(folder, applied, test_root):
    prefix = test_root.rstrip('/') + '/'
    return sorted(name for name in applied if name.startswith(prefix) and name.endswith('.py')
                  and (folder / name).is_file())


def prepare(task, identity, changes, destination):
    folder = WORK / identity
    fresh_grade.materialize(task, folder)
    commands = [
        ['git', '-c', 'core.autocrlf=false', '-c', 'core.hooksPath=', 'init', '-q'],
        ['git', '-c', 'core.autocrlf=false', '-c', 'core.hooksPath=', 'add', '--all', '--force'],
        ['git', '-c', 'core.autocrlf=false', '-c', 'core.hooksPath=',
         '-c', 'user.name=ContextResearch offline fixture', '-c', 'user.email=fixture@example.invalid',
         '-c', 'commit.gpgsign=false', 'commit', '-qm', 'Original source snapshot'],
    ]
    for number, command in enumerate(commands):
        result = run(command, folder, 30, {'GIT_AUTHOR_DATE': '2026-11-07T00:00:00Z',
                                          'GIT_COMMITTER_DATE': '2026-11-07T00:00:00Z'})
        write(destination / ('prepare-git-' + str(number) + '.json'), result)
        if result['exit_code'] or result['timed_out']:
            raise ValueError('Disposable snapshot Git preparation failed')
    # Preserve the original project's collection options before any actor edits.
    fresh_grade.install_test_wrapper(task, folder)
    applied = apply_saved_changes(folder, changes)
    selected = selected_actor_tests(folder, applied, task['test_root'])
    support = ['.context-tool']
    if task['repo'] == 'python-poetry/tomlkit':
        support.append('tests/toml-test')
    before, _, metadata = witness.paired_snapshots(folder, 'HEAD', task['production_roots'], support,
                                                   '.context-tool/witness')
    original = files_from_archive(NATIVE / 'source_archives' / task.get('archive_name', task['id'] + '.tar.gz'))
    expected = {name: raw for name, raw in original.items() if witness.in_sources(name, task['production_roots'])}
    actual = {name: raw for name, raw in before.items() if witness.in_sources(name, task['production_roots'])}
    if expected != actual:
        raise ValueError('Local Git snapshot does not preserve original production bytes')
    write(destination / 'preparation.json', {'upstream_base': task['base'],
          'local_snapshot_commit': metadata['baseline_commit'], 'production_archive_bytes_verified': True,
          'applied_changes': applied, 'selected_actor_test_files': selected, 'support_paths': support,
          'original_test_wrapper_configuration': True})
    return folder, selected, support


def retain_pair(result, destination):
    source = Path(result['result_path']).parent
    mappings = []
    paths = [source / 'inputs.json', source / 'result.json']
    for variant in ('baseline', 'current'):
        paths.extend((source / variant / '.witness-output').glob('*'))
    for path in sorted(paths):
        if not path.is_file():
            continue
        relative = path.relative_to(source)
        target = destination / 'pair' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(path.read_bytes())
        mappings.append({'original_path': str(path), 'retained_path': target.relative_to(OUTPUT).as_posix(),
                         'sha256': digest(target)})
    return mappings


def collect():
    manifest = read(OUTPUT / 'manifest.json')
    for relative, expected in manifest['bindings'].items():
        if digest(ROOT / relative) != expected:
            raise ValueError('Frozen replay input changed: ' + relative)
    if digest(PYTHON) != manifest['python_sha256']:
        raise ValueError('Replay runtime changed')
    tasks = {task['id']: task for task in manifest['tasks']}
    rows = []
    for identity in manifest['identities']:
        destination = OUTPUT / 'episodes' / identity['id']
        result_path = destination / 'result.json'
        if result_path.exists():
            rows.append(read(result_path))
            continue
        if destination.exists():
            raise ValueError('Inspect the incomplete retained offline attempt before proceeding: ' + identity['id'])
        destination.mkdir(parents=True, exist_ok=False)
        started = time.perf_counter()
        task = tasks[identity['task_id']]
        native = read(NATIVE / 'episodes' / identity['id'] / 'result.json')
        changes = read(NATIVE / 'episodes' / identity['id'] / 'changes.json')
        folder, tests, support = prepare(task, identity['id'], changes, destination)
        row = {'id': identity['id'], 'task_id': task['id'], 'arm': identity['arm'], 'repeat': identity['repeat'],
               'trusted_repair_success': native['success'], 'model_calls': 0}
        if tests:
            pair = witness.check(folder, 'HEAD', task['production_roots'], ['-q', '--disable-warnings', '--tb=short', *tests],
                                 modules=task['modules'], python=PYTHON, runner='.context-tool/test.py',
                                 support=support, output_root='.context-tool/witness', timeout=120)
            row.update(observation=pair['observation'], pair_seconds=pair['total_seconds'],
                       corrected_cases=pair.get('corrected_cases', []), regressed_cases=pair.get('regressed_cases', []),
                       records={name: {key: record[key] for key in ('exit_code', 'timed_out', 'case_counts',
                                     'source_unchanged', 'inputs_unchanged', 'imports_verified')}
                                for name, record in pair['records'].items()},
                       retained_artifacts=retain_pair(pair, destination))
        else:
            row.update(observation='no_present_modified_test_file', pair_seconds=0, retained_artifacts=[])
        row.update(total_seconds_including_preparation=time.perf_counter() - started, completed_utc=now())
        write(result_path, row)
        rows.append(row)
        print(json.dumps({key: row[key] for key in ('id', 'observation', 'trusted_repair_success', 'total_seconds_including_preparation')}), flush=True)
    write(OUTPUT / 'summary.json', {'completed_utc': now(), 'identities': len(rows), 'model_calls': 0,
          'observations': dict(Counter(row['observation'] for row in rows)),
          'trusted_agreement_table': dict(Counter(row['observation'] + '|trusted_pass=' + str(row['trusted_repair_success']) for row in rows)),
          'total_local_seconds': sum(row['total_seconds_including_preparation'] for row in rows), 'episodes': rows,
          'scope': 'Retrospective observations of final actor-written tests, not an agent intervention or correctness guarantee.'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('freeze', 'collect'))
    globals()[parser.parse_args().action]()

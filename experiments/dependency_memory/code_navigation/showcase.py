"""Offline development demonstrations on authored and previously pinned source."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import time

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent
OLD = ROOT / 'experiments/dependency_memory/results/codex_workflow_dev_2026-11-05'
OUTPUT = ROOT / 'experiments/dependency_memory/results/code_navigation_2026-11-05'
WORK = ROOT / 'build/code-navigation/snapshots'
CASES = {
    'dev1': ('running_statistics', ['running_mean', 'running_min', 'running_max', 'running_statistics']),
    'dev2': ('constrained_batches', ['constrained_batches']),
    'dev3': ('interpose', ['interpose']),
    'dev4': ('partition_all', ['partition_all']),
    'dev5': ('SpooledStringIO.seek', ['SpooledStringIO.seek', 'SpooledStringIO.write', 'SpooledBytesIO.write']),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(record):
    archive = OLD / 'source_archives' / record['path']
    assert sha(archive.read_bytes()) == record['sha256'], 'Original archive provenance mismatch'
    target = WORK / record['task_id']
    target.mkdir(parents=True, exist_ok=True)
    files = {}
    with tarfile.open(archive, 'r:gz') as tar:
        for member in tar.getmembers():
            if not member.isfile() or not member.name.endswith('.py'):
                continue
            relative = Path(*Path(member.name).parts[1:])
            destination = (target / relative).resolve()
            if not destination.is_relative_to(target.resolve()) or member.size > 2_000_000:
                raise ValueError('Archive member outside the development bound')
            data = tar.extractfile(member).read()
            if destination.exists():
                assert destination.read_bytes() == data, 'Existing development snapshot has changed'
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
            files[relative.as_posix()] = sha(data)
    assert set(files) == {p.relative_to(target).as_posix() for p in target.rglob('*.py')}
    return target, files


def run_case(case, folder, query, targets):
    commands = [
        ['map', '--query', query],
        ['context', targets[0], '--depth', '1'],
        ['impact', targets[0], '--depth', '3'],
        ['tests', targets[0], '--depth', '4'],
        ['batch', *targets, '--depth', '3'],
    ]
    records = []
    for args in commands:
        command = [sys.executable, str(PACKAGE / 'nav.py'), '--root', str(folder), *args, '--max-bytes', '12000']
        start = time.perf_counter()
        run = subprocess.run(command, capture_output=True, timeout=60)
        elapsed = time.perf_counter() - start
        if run.returncode:
            raise ValueError(run.stderr.decode(errors='replace'))
        result = json.loads(run.stdout)
        assert len(run.stdout) == result['response_bytes'] <= 12000
        assert 'error' not in result, result
        file = OUTPUT / 'examples' / f'{case}-{args[0]}.json'
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(run.stdout)
        records.append({'command': args[0], 'argv': command, 'exit_code': run.returncode,
                        'wall_seconds': elapsed, 'response_bytes': len(run.stdout),
                        'index_seconds': result['index']['seconds'],
                        'python_files': result['index']['python_files'],
                        'symbols': result['index']['symbols'], 'skipped_count': result['index']['skipped_count'],
                        'item_count': len(result['items']), 'truncated': result['truncated'],
                        'result_path': file.relative_to(OUTPUT).as_posix(), 'sha256': sha(run.stdout)})
        if args[0] == 'map':
            assert result['items'], f'Empty discovery example {case}'
            records[-1]['top_names'] = [x['name'] for x in result['items'][:5]]
        if args[0] == 'context':
            assert result['items'][0]['role'] == 'requested' and result['items'][0]['text']
            records[-1]['selected_source_bytes'] = sum(len(x.get('text', '').encode('utf-8')) for x in result['items'])
            records[-1]['target_file_bytes'] = (folder / result['items'][0]['path']).stat().st_size
        if args[0] == 'tests':
            records[-1]['static_reference_candidates'] = sum(x['confidence'] == 'static_reference_path' for x in result['items'])
            records[-1]['text_only_candidates'] = sum(x['confidence'] == 'text_match_only' for x in result['items'])
        if args[0] == 'batch':
            assert len(result['roots']) == len(targets)
    return {'case': case, 'query': query, 'targets': targets, 'commands': records}


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    records = json.loads((OLD / 'source_archives/provenance.json').read_text(encoding='utf-8'))
    examples, sources = [], []
    for record in records:
        folder, hashes = snapshot(record)
        query, targets = CASES[record['task_id']]
        examples.append(run_case(record['task_id'], folder, query, targets))
        sources.append({'task_id': record['task_id'], 'archive_sha256': record['sha256'], 'files': hashes})
    examples.append(run_case('authored-shop', PACKAGE / 'example', 'total', ['total', 'checkout', 'preview', 'validate_quantity']))
    report = {'status': 'PASS', 'recorded_utc': datetime.now(timezone.utc).isoformat(),
              'kind': 'offline development demonstrations; not model trials', 'new_model_calls': 0,
              'cli_invocations': sum(len(x['commands']) for x in examples), 'response_byte_limit': 12000,
              'source_sha256': {p.name: sha(p.read_bytes()) for p in PACKAGE.glob('*.py')},
              'inputs': sources, 'examples': examples,
              'limitations': ['Python-only source copies of five previously used public base archives plus one authored example.',
                              'No held-out efficacy, agent adoption, patch quality, provider tokens or monetary cost measured.',
                              'One local timing observation per command; cache state and process startup are uncontrolled.',
                              'AST resolution is incomplete; test matches and batch proposals are candidates.']}
    (OUTPUT / 'development_checks.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': report['status'], 'cli_invocations': report['cli_invocations'],
                      'context_examples': [{'case': x['case'], **{k: v for k, v in x['commands'][1].items() if k in {'selected_source_bytes','target_file_bytes','response_bytes','truncated'}}} for x in examples]}, indent=2))


if __name__ == '__main__':
    main()

"""One declared local recheck after a retained pytest cache cleanup error."""
import argparse
from collections import Counter
import json
from pathlib import Path

from . import stopped
from .common import ROOT, RUN, read, write, digest, now
from .grade import grade


FAILED = 'c4--r1--bundle'
IDENTITY = 'recheck-' + FAILED
MANIFEST = RUN / 'replay-continuation.json'
PLAN = RUN / 'REPLAY_CONTINUATION.md'


def case_match(first, second):
    cases = lambda record: Counter((case['name'], case['status']) for case in record['cases'])
    return first['counts'] == second['counts'] and cases(first) == cases(second)


def matches(first, second):
    return first['success'] == second['success'] and case_match(first, second)


def freeze():
    _, _, schedule = stopped.bound_records()
    if MANIFEST.exists() or (RUN / 'grading' / (IDENTITY + '.json')).exists():
        raise ValueError('Continuation already frozen or recheck already executed')
    paths = [RUN / 'closure.json', PLAN, Path(__file__)]
    receipts = sorted((RUN / 'replay').glob('*.json'))
    expected = {row['id'] for row in schedule[:7]}
    if {path.stem for path in receipts} != expected:
        raise ValueError('Initial seven replay identities changed')
    for path in receipts:
        receipt = read(path)
        if receipt['matched'] != (path.stem != FAILED):
            raise ValueError('Initial replay dispositions changed')
        paths.extend((path, RUN / 'grading' / ('replay-' + path.stem + '.json')))
    first = read(RUN / read(RUN / 'episodes' / FAILED / 'result.json')['grade_path'])
    failed = read(RUN / 'grading' / ('replay-' + FAILED + '.json'))
    if not first['success'] or failed['success'] or not case_match(first, failed):
        raise ValueError('Declared cleanup-only discrepancy changed')
    if failed['timed_out'] or failed['exit_code'] != 1 or any(
            marker not in failed['stderr'] for marker in
            ('pytest_sessionfinish', 'PytestCacheWarning', 'PermissionError: [WinError 5]',
             'pytest-cache-files-', '.pytest_cache')):
        raise ValueError('Declared cleanup traceback changed')
    write(MANIFEST, {'frozen_utc': now(), 'additional_model_calls': 0,
        'sole_recheck': IDENTITY, 'initial_replay_count': 7,
        'remaining_first_replays': 18, 'maximum_additional_grade_executions': 19,
        'bindings': {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}})
    print(json.dumps({'frozen': True, 'sole_recheck': IDENTITY, 'remaining': 18}))


def run():
    contract = read(MANIFEST)
    for relative, expected in contract['bindings'].items():
        if digest(ROOT / relative) != expected:
            raise ValueError('Continuation input changed: ' + relative)
    manifest, closure, schedule = stopped.bound_records()
    tasks = {task['id']: task for task in manifest['tasks']}
    result = read(RUN / 'episodes' / FAILED / 'result.json')
    first = read(RUN / result['grade_path'])
    check_path = RUN / 'grading' / (IDENTITY + '.json')
    checked = read(check_path) if check_path.exists() else grade(tasks['c4'], IDENTITY,
        changes=read(RUN / 'episodes' / FAILED / 'changes.json'))
    check = {'id': FAILED, 'identity': IDENTITY, 'matched': matches(first, checked),
        'case_outcomes': len(checked['cases']), 'original_grade_sha256': digest(RUN / result['grade_path']),
        'recheck_grade_sha256': digest(check_path),
        'initial_replay_grade_sha256': digest(RUN / 'grading' / ('replay-' + FAILED + '.json'))}
    stopped.original.retain_replay_receipt(RUN / 'replay-recheck.json', check)
    print(json.dumps(check), flush=True)
    if not check['matched']:
        raise ValueError('The sole permitted recheck failed; preserve and stop')
    rows = []
    for row in schedule:
        folder = RUN / 'episodes' / row['id']
        result = read(folder / 'result.json')
        first = read(RUN / result['grade_path'])
        path = RUN / 'grading' / ('replay-' + row['id'] + '.json')
        repeated = read(path) if path.exists() else grade(tasks[row['task_id']],
            'replay-' + row['id'], changes=read(folder / 'changes.json'))
        entry = {'id': row['id'], 'matched': matches(first, repeated),
            'success': repeated['success'], 'case_outcomes': len(repeated['cases']),
            'original_grade_sha256': digest(RUN / result['grade_path']),
            'replay_grade_sha256': digest(path)}
        stopped.original.retain_replay_receipt(RUN / 'replay' / (row['id'] + '.json'), entry)
        rows.append({**entry, 'reconciled_by_declared_recheck': row['id'] == FAILED})
        print(json.dumps(rows[-1]), flush=True)
        if not entry['matched'] and row['id'] != FAILED:
            raise ValueError('Another replay discrepancy; no further recheck allocated')
    write(RUN / 'stopped-replay-reconciliation.json', {'completed_utc': now(),
        'scope': 'All 25 admitted patches; one retained cleanup error and one declared recheck',
        'continuation_manifest_sha256': digest(MANIFEST), 'initial_replays_all_passed': False,
        'reconciled': len(rows) == closure['admitted'] and all(
            r['matched'] or r['reconciled_by_declared_recheck'] for r in rows),
        'rows': rows, 'sole_recheck': check, 'unadmitted': 39,
        'first_replay_case_outcomes': sum(row['case_outcomes'] for row in rows),
        'additional_recheck_case_outcomes': check['case_outcomes'],
        'model_calls': 0, 'complete_cost_accounting': False})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('freeze', 'run'))
    globals()[parser.parse_args().action]()

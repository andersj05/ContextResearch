"""Retained continuation of offline patch replay in the original grading environment."""
from collections import Counter
import argparse
import json
from pathlib import Path

from .fresh_common import ROOT, RUN, read, write, digest, now
from .fresh_grade import grade, stable_case_name, verify_clock_parameters
from .fresh_audit import retain_replay_receipt

DESTINATION = RUN / 'replay_unconfined'


def freeze():
    native = read(RUN / 'manifest.json')
    paths = [Path(__file__).resolve(), RUN / 'manifest.json', RUN / 'analysis_freeze.json',
             RUN / 'final_summary.json', RUN / 'artifact_audit.json',
             RUN / 'verification/REPLAY_ENVIRONMENT.md', RUN / 'verification/replay-stop.json',
             RUN / 'grading/replay-b1--r1--reader.json',
             RUN / 'replay/b1--r1--reader.json',
             RUN / 'grading/replay-unconfined-b1--r1--reader.json',
             ROOT / 'experiments/dependency_memory/decision_tools/fresh_audit.py']
    for row in native['schedule']:
        folder = RUN / 'episodes' / row['id']
        paths.extend([folder / 'result.json', folder / 'changes.json',
                      RUN / read(folder / 'result.json')['grade_path']])
    bindings = dict(native['bindings'])
    bindings.update({path.relative_to(ROOT).as_posix(): digest(path) for path in paths})
    write(DESTINATION / 'manifest.json', {'frozen_utc': now(), 'bindings': bindings,
          'schedule': native['schedule'], 'tasks': native['tasks'], 'model_calls': 0,
          'environment': 'Outside parent workspace sandbox, matching original native grading.',
          'existing_pilot': 'replay-unconfined-b1--r1--reader',
          'scope': 'Unchanged production-only grades; all initial replay failures remain retained.'})


def replay():
    manifest = read(DESTINATION / 'manifest.json')
    for relative, expected in manifest['bindings'].items():
        if digest(ROOT / relative) != expected:
            raise ValueError('Frozen continuation input changed: ' + relative)
    tasks = {task['id']: task for task in manifest['tasks']}
    rows = []
    for scheduled in manifest['schedule']:
        task = tasks[scheduled['task_id']]
        if task['repo'] == 'marshmallow-code/marshmallow':
            verify_clock_parameters(task)
        folder = RUN / 'episodes' / scheduled['id']
        original_path = RUN / read(folder / 'result.json')['grade_path']
        original = read(original_path)
        identity = 'replay-unconfined-' + scheduled['id']
        path = RUN / 'grading' / (identity + '.json')
        repeated = read(path) if path.exists() else grade(task, identity, changes=read(folder / 'changes.json'))
        outcomes = lambda record: Counter((stable_case_name(task, case['name']), case['status'])
                                          for case in record['cases'])
        matched = (original['success'] == repeated['success'] and original['counts'] == repeated['counts']
                   and outcomes(original) == outcomes(repeated) and not repeated['timed_out'])
        row = {'id': scheduled['id'], 'matched': matched, 'success': repeated['success'],
               'case_outcomes': len(repeated['cases']), 'original_grade_sha256': digest(original_path),
               'replay_grade_sha256': digest(path), 'replay_grade_path': path.relative_to(RUN).as_posix()}
        retain_replay_receipt(DESTINATION / (scheduled['id'] + '.json'), row)
        rows.append(row)
        print(json.dumps(row), flush=True)
        if not matched:
            raise ValueError('Stop and inspect an unexpected replay disagreement: ' + scheduled['id'])
    write(DESTINATION / 'summary.json', {'completed_utc': now(), 'passed': len(rows) == 32,
          'case_outcomes': sum(row['case_outcomes'] for row in rows), 'episodes': rows,
          'continuation_source_sha256': digest(__file__), 'model_calls': 0,
          'initial_attempt': 'One retained sandbox timeout, then an interrupted second offline grade; no native rerun.'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('freeze', 'replay'))
    globals()[parser.parse_args().action]()

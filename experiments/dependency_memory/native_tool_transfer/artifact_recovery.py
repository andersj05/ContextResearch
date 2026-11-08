"""Reviewed export of generated mypy caches; never repeat an admitted model run.

The original workflow, snapshot, diff, policies and grader remain frozen. This
continuation replaces only the parent process's diff callback after retaining
new, untracked SQLite cache artifacts outside the production patch.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from . import workflow
from .common import ROOT, RUN, WORK, ACTORS, read, write, digest, now, environment
from .grade import production_path
from .audit import independent_usage

RECOVERY = RUN / 'artifact_recovery'
CACHE_PREFIX = 'tests/mypy/.mypy_cache/'
ORIGINAL_DIFF = workflow.diff


def verify_frozen():
    manifest = read(RUN / 'manifest.json')
    changed = [path for path, expected in manifest['bindings'].items() if digest(ROOT / path) != expected]
    if changed or digest(shutil.which('codex')) != manifest['client']['executable_sha256']:
        raise ValueError('Frozen source or native executable changed: ' + repr(changed))
    return manifest


def classify(task, before, after, tracked):
    """Reject every changed binary except new, untracked Typeguard mypy caches."""
    accepted = []
    for path in sorted(before.keys() | after.keys()):
        old, new = before.get(path), after.get(path)
        if old == new or (old is None or isinstance(old, str)) and (new is None or isinstance(new, str)):
            continue
        if not (task['repo'] == 'agronholm/typeguard' and path.startswith(CACHE_PREFIX)
                and '..' not in Path(path).parts and not Path(path).is_absolute()
                and not production_path(task, path) and path not in tracked
                and old is None and isinstance(new, dict) and set(new) == {'binary_sha256'}):
            raise ValueError('Changed binary still requires review: ' + path)
        accepted.append(path)
    return accepted


def git_index(folder):
    result = subprocess.run(['git', '-C', str(folder), 'ls-files', '--stage', '-z'],
        stdin=subprocess.DEVNULL, capture_output=True, timeout=20, check=True,
        env=environment(folder))
    records = {}
    for record in result.stdout.split(b'\0'):
        if not record:
            continue
        metadata, path = record.split(b'\t', 1)
        mode, oid, stage = metadata.split()
        if stage != b'0':
            raise ValueError('Unmerged Git index')
        records[path.decode('utf-8')] = {'mode': mode.decode(), 'oid': oid.decode()}
    return records


def reviewed_diff(before, after, identity):
    manifest = verify_frozen()
    row = next(r for r in manifest['schedule'] if r['id'] == identity)
    task = next(t for t in manifest['tasks'] if t['id'] == row['task_id'])
    folder = Path(row['workspace'])
    tracked = git_index(folder)
    approved = classify(task, before, after, tracked)
    retained = []
    for path in approved:
        raw = (folder / path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != after[path]['binary_sha256'] or not raw.startswith(b'SQLite format 3\0'):
            raise ValueError('Generated cache bytes changed or lack SQLite header: ' + path)
        target = RECOVERY / 'blobs' / (hashlib.sha256(raw).hexdigest() + '.bin')
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if target.read_bytes() != raw:
                raise ValueError('Cache blob identity collision')
        else:
            with target.open('xb') as destination:
                destination.write(raw)
        retained.append({'path': path, 'sha256': digest(target), 'bytes': len(raw),
            'blob': target.relative_to(RUN).as_posix(), 'tracked': False,
            'production': False, 'sqlite_header': True})
    changes, patch = ORIGINAL_DIFF({k: v for k, v in before.items() if k not in approved},
                                  {k: v for k, v in after.items() if k not in approved})
    receipt = {'id': identity, 'recorded_utc': now(), 'new_cache_binaries': retained,
        'text_change_paths': [c['path'] for c in changes],
        'source_sha256': digest(__file__), 'manifest_sha256': digest(RUN / 'manifest.json'),
        'scope': 'Only new untracked nonproduction Typeguard mypy SQLite cache binaries are retained outside the text patch.'}
    destination = RECOVERY / 'exports' / (identity + '.json')
    if destination.exists():
        existing = read(destination)
        if existing['new_cache_binaries'] != retained or existing['text_change_paths'] != receipt['text_change_paths']:
            raise ValueError('Previously saved export differs')
    else:
        write(destination, receipt)
    return changes, patch


def prepare_recovery(identity):
    manifest = verify_frozen()
    row = next(r for r in manifest['schedule'] if r['id'] == identity)
    task = next(t for t in manifest['tasks'] if t['id'] == row['task_id'])
    destination = RUN / 'episodes' / identity
    execution = read(destination / 'execution.json')
    if (destination / 'result.json').exists() or not execution['known_completion']:
        raise ValueError('Recovery requires a known, ungraded existing completion')
    if digest(destination / 'prompt.txt') != row['prompt_sha256']:
        raise ValueError('Original prompt binding changed')
    events = [json.loads(line) for line in (destination / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
    if independent_usage(events) != execution['usage']:
        raise ValueError('Original usage differs from events')
    actor, baseline = Path(row['workspace']), WORK / 'artifact_recovery' / (identity + '-baseline')
    evidence_path = RECOVERY / 'baselines' / (identity + '.json')
    if not evidence_path.exists():
        bindings = workflow.prepare_workspace(task, baseline, row['arm'])
        tracked = git_index(actor)
        mismatches = []
        for path, entry in tracked.items():
            target = baseline / path
            if not target.is_file():
                mismatches.append(path)
                continue
            raw = target.read_bytes()
            oid = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
            if oid != entry['oid']:
                mismatches.append(path)
        if mismatches or bindings != workflow.helper_bindings(actor):
            raise ValueError('Reconstructed original index or installed helpers differ: ' + repr(mismatches))
        before, after = workflow.snapshot(baseline), workflow.snapshot(actor)
        write(RECOVERY / 'snapshots' / (identity + '-before.json'), before)
        write(RECOVERY / 'snapshots' / (identity + '-after.json'), after)
        write(evidence_path, {'id': identity, 'recorded_utc': now(), 'indexed_files_checked': len(tracked),
            'index_mismatches': mismatches, 'helper_bindings': bindings,
            'execution_sha256': digest(destination / 'execution.json'),
            'events_sha256': digest(destination / 'events.jsonl'),
            'before_sha256': digest(RECOVERY / 'snapshots' / (identity + '-before.json')),
            'after_sha256': digest(RECOVERY / 'snapshots' / (identity + '-after.json')),
            'baseline': str(baseline), 'source_sha256': digest(__file__)})
    evidence = read(evidence_path)
    before = read(RECOVERY / 'snapshots' / (identity + '-before.json'))
    after = read(RECOVERY / 'snapshots' / (identity + '-after.json'))
    if workflow.snapshot(actor) != after or workflow.helper_bindings(actor) != evidence['helper_bindings']:
        raise ValueError('Preserved actor changed after recovery inspection')
    changes, patch = reviewed_diff(before, after, identity)
    return row, task, destination, execution, evidence, changes, patch


def recover(identity):
    row, task, destination, execution, evidence, changes, patch = prepare_recovery(identity)
    for name, value in [('changes.json', changes), ('helper_bindings.json', evidence['helper_bindings'])]:
        path = destination / name
        if path.exists():
            if read(path) != value:
                raise ValueError('Retained export differs: ' + name)
        else:
            write(path, value)
    patch_path = destination / 'patch.diff'
    if patch_path.exists():
        if patch_path.read_bytes() != patch.encode('utf-8'):
            raise ValueError('Retained patch differs')
    else:
        with patch_path.open('x', encoding='utf-8', newline='\n') as out:
            out.write(patch)
    actor_calls = Path(row['workspace']) / '.context-tool/calls.jsonl'
    calls = []
    if actor_calls.exists():
        target = destination / 'calls.jsonl'
        if target.exists() and target.read_bytes() != actor_calls.read_bytes():
            raise ValueError('Helper receipts changed')
        if not target.exists():
            shutil.copyfile(actor_calls, target)
        calls = [json.loads(line) for line in target.read_text(encoding='utf-8').splitlines()]
    grade_path = RUN / 'grading' / ('episode-' + identity + '.json')
    trusted = read(grade_path) if grade_path.exists() else workflow.grade(task, 'episode-' + identity, changes=changes)
    first_read = next((call for call in calls if call.get('command') == 'read'), None)
    baseline_index = workflow.nav.Index(evidence['baseline'])
    result = {**execution, 'task_id': row['task_id'], 'arm': row['arm'], 'repeat': row['repeat'],
        'helper_unchanged': True, 'policy_consistent': all(c.get('mode') == row['arm'] for c in calls),
        'success': trusted['success'], 'grade_counts': trusted['counts'],
        'grade_path': grade_path.relative_to(RUN).as_posix(),
        'helper_calls': len(calls), 'read_calls': sum(c.get('command') == 'read' for c in calls),
        'first_read_pristine': bool(first_read and first_read.get('snapshot_sha256') == baseline_index.snapshot),
        'optimizer_reads': sum(c.get('optimizer_states', 0) > 0 for c in calls),
        'public_test_reads': sum(c.get('selected_public_tests', 0) > 0 for c in calls),
        'response_bytes': sum(c.get('response_bytes', 0) for c in calls),
        'helper_seconds': sum(c.get('total_seconds', 0) for c in calls),
        'read_views': [c.get('view') for c in calls if c.get('command') == 'read'],
        'artifact_export_recovery': 'artifact_recovery/exports/' + identity + '.json'}
    write(destination / 'result.json', result)
    print(json.dumps({k: result[k] for k in ('id', 'known_completion', 'success', 'helper_calls', 'grade_counts')}))


def collect():
    verify_frozen()
    def callback(before, after):
        manifest = read(RUN / 'manifest.json')
        pending = [row['id'] for row in manifest['schedule']
            if (RUN/'episodes'/row['id']/'execution.json').exists()
            and not (RUN/'episodes'/row['id']/'result.json').exists()]
        if len(pending) != 1:
            raise ValueError('Export requires exactly one known incomplete identity')
        return reviewed_diff(before, after, pending[0])
    workflow.diff = callback
    workflow.collect()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'recover', 'collect'))
    parser.add_argument('--identity', default='c4--r1--reader')
    args = parser.parse_args()
    if args.action == 'collect':
        collect()
    elif args.action == 'recover':
        recover(args.identity)
    else:
        row, task, destination, execution, evidence, changes, patch = prepare_recovery(args.identity)
        print(json.dumps({'id': row['id'], 'indexed_files_checked': evidence['indexed_files_checked'],
                          'text_changes': [c['path'] for c in changes]}))

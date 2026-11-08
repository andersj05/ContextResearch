"""Read-only case-coverage and optional-tool diagnostics; primary scores stay frozen."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.native_tool_transfer.common import RUN, read, write, digest, now
from experiments.dependency_memory.decision_tools import exposure


def case_coverage(reference, candidate):
    required = Counter(c['name'] for c in reference)
    present = Counter(c['name'] for c in candidate)
    required_execution = Counter(c['name'] for c in reference if c['status'] == 'passed')
    executed = Counter(c['name'] for c in candidate if c['status'] in ('passed', 'failure'))
    missing = required - present
    not_executed = required_execution - executed
    return {'reference_case_count': sum(required.values()), 'observed_case_count': sum(present.values()),
            'missing_case_multiplicities': dict(missing),
            'previously_passing_cases_not_executed': dict(not_executed),
            'extra_case_multiplicities': dict(present - required),
            'reference_coverage_preserved': not missing and not not_executed}


def helper_diagnostics(calls, events):
    starts, completed, ordinal = {}, [], 0
    for event in events:
        item = event.get('item', {})
        if item.get('type') != 'command_execution':
            continue
        if event.get('type') == 'item.started':
            ordinal += 1
            starts[item.get('id')] = ordinal
        elif event.get('type') == 'item.completed':
            completed.append(item)
    captured = {}
    if calls:
        for item in completed:
            for packet in exposure.json_objects(item.get('aggregated_output', '')):
                sha = hashlib.sha256(exposure.bundle.nav.encode(packet)).hexdigest()
                if item.get('id') in starts:
                    captured.setdefault(sha, []).append(starts[item['id']])
    first = captured.get(calls[0].get('response_sha256'), []) if calls else []
    reads = [c for c in calls if c.get('command') == 'read']
    discontinuities = [i for i, call in enumerate(calls) if i > 0
                       and call.get('state_before') != calls[i - 1].get('state_after')]
    return {'helper_calls': len(calls), 'read_calls': len(reads),
            'first_receipt_matching_command_start_ordinal': min(first) if first else None,
            'first_use_wall_seconds': None,
            'optimizer_reads': sum(c.get('optimizer_states', 0) > 0 for c in reads),
            'reported_root_complete': dict(Counter(str(c.get('root_complete')) for c in reads)),
            'selected_view_types': dict(Counter(v['view'] for c in reads for v in c.get('selected_views', []))),
            'fallback_reads': sum(bool(c.get('fallback_reason')) for c in reads),
            'explicit_support_disabled_reads': sum(c.get('explicit_support_disabled') is True
                or c.get('view') == 'explicit_support_disabled' for c in reads),
            'reported_invalidated_files': sum(len(c.get('state_invalidated_files', [])) for c in reads),
            'state_parse_errors': sum(c.get('state_parse_error') is not None for c in calls),
            'nonserial_state_receipt_indices': discontinuities,
            'timing_scope': 'Command-start ordinal for a captured response matching the first receipt; no event-level wall timestamps. Missing capture remains unknown.',
            'state_scope': 'Receipt discontinuities can arise from concurrency or a reset and are not by themselves proof of mutation.'}


def inspect():
    manifest = read(RUN / 'manifest.json')
    qualification = read(RUN / 'qualification/accepted.json')
    references = {row['task_id']: read(RUN / 'grading' / (row['checks']['reference']['identity'] + '.json'))
                  for row in qualification['tasks']}
    rows, pending = [], []
    for row in manifest['schedule']:
        folder = RUN / 'episodes' / row['id']
        if not (folder / 'result.json').exists():
            pending.append({'id': row['id'], 'admitted': (folder / 'admission.json').exists()})
            continue
        result = read(folder / 'result.json')
        trusted = read(RUN / result['grade_path'])
        calls = [json.loads(line) for line in (folder / 'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder / 'calls.jsonl').exists() else []
        events = [json.loads(line) for line in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
        rows.append({'id': row['id'], 'arm': row['arm'], 'original_primary_success': result['success'],
                     'case_coverage': case_coverage(references[row['task_id']]['cases'], trusted['cases']),
                     'helper_diagnostics': helper_diagnostics(calls, events),
                     'grade_sha256': digest(RUN / result['grade_path'])})
    return {'recorded_utc': now(), 'kind': 'Collection-time read-only diagnostic; frozen primary scores are unchanged',
            'complete': len(rows) == len(manifest['schedule']) == 64,
            'all_observed_reference_coverage_preserved': all(r['case_coverage']['reference_coverage_preserved'] for r in rows),
            'rows': rows, 'pending': pending, 'script_sha256': digest(__file__),
            'manifest_sha256': digest(RUN / 'manifest.json'),
            'qualification_sha256': digest(RUN / 'qualification/accepted.json')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = inspect()
    if args.output:
        write(args.output, result)
    print(json.dumps({'complete': result['complete'], 'observed': len(result['rows']),
                      'coverage_preserved': result['all_observed_reference_coverage_preserved'],
                      'helper_calls': sum(r['helper_diagnostics']['helper_calls'] for r in result['rows'])}))

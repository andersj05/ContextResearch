"""Frozen descriptive analysis and candidate practical-gain gate for 8x2x2 runs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import statistics

from .config import RUN, ARMS, REPEATS


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def invalidated_state_files(receipt):
    before=receipt.get('state_before',{}).get('files',{})
    after=receipt.get('state_after',{}).get('files',{})
    return [path for path,record in before.items() if isinstance(record,dict)
            and (path not in after or record.get('sha256')!=after[path].get('sha256'))]


def practical_gate(task_rows, token_ratio, time_ratio, complete, integrity):
    if not complete or not integrity or token_ratio is None or time_ratio is None:
        return {'met': False, 'efficiency_path': False, 'quality_path': False,
                'reason': 'Complete accounting and information/helper integrity are required.'}
    quality_difference = sum(r['quality_success'] - r['reader_success'] for r in task_rows)
    efficiency = all(r['quality_success'] >= r['reader_success'] for r in task_rows) and token_ratio <= .85 and time_ratio <= 1.10
    quality = (quality_difference >= 2 and token_ratio <= 1.10 and time_ratio <= 1.10
               and not any(r['reader_success'] == REPEATS and r['quality_success'] == 0 for r in task_rows))
    return {'met': efficiency or quality, 'efficiency_path': efficiency, 'quality_path': quality,
            'quality_difference_episodes': quality_difference,
            'scope': 'Selected eight-task development gate; independent replay/audit must also pass. Not confirmatory deployment evidence.'}


def summarize(run=RUN):
    run = Path(run)
    manifest = read(run / 'manifest.json')
    expected = {(t['id'], arm, repeat) for t in manifest['tasks'] for arm in ARMS for repeat in range(1, REPEATS+1)}
    actual = [(r['task_id'], r['arm'], r['repeat']) for r in manifest['schedule']]
    if len(actual) != len(set(actual)) or set(actual) != expected or len(actual) != 32:
        raise ValueError('Allocation does not cover exactly eight tasks, two arms and two repetitions')
    records = []
    for row in manifest['schedule']:
        folder = run / 'episodes' / row['id']
        if not (folder / 'result.json').exists():
            records.append({**row, 'disposition': 'admitted_unreconciled' if folder.exists() else 'not_admitted'})
            continue
        value = read(folder / 'result.json')
        receipts = [json.loads(line) for line in (folder / 'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder / 'calls.jsonl').exists() else []
        probe_path = run / 'sandbox_probes' / (row['id'] + '.json')
        probe_ok = probe_path.exists() and read(probe_path)['exit_code'] == 0
        records.append({**row, 'disposition': 'known' if value['known_completion'] else 'unknown_completion',
                        'success': value['success'], 'usage': value.get('usage'), 'wall_seconds': value['wall_seconds'],
                        'grade_counts': value.get('grade_counts'), 'reader_calls': value['reader_calls'],
                        'map_calls': value['map_calls'], 'helper_mutations': value['helper_mutations'],
                        'unsupported_items': value.get('unsupported_items', []), 'boundary_probe_passed': probe_ok,
                        'tool_response_bytes': value['tool_response_bytes'], 'tool_seconds': value['tool_seconds'],
                        'read_views': value['read_views'],
                        'selected_view_types': dict(Counter(v['view'] for r in receipts for v in r.get('selected_views', []))),
                        'calls_using_recorded_source': sum(r.get('known_source_lines', 0) > 0 for r in receipts if r['command'] == 'read'),
                        'state_invalidations': sum(len(invalidated_state_files(r)) for r in receipts),
                        'quality_scores': [r['uncovered_evidence_score'] for r in receipts if 'uncovered_evidence_score' in r],
                        'source_bytes': sum(r['source_bytes'] for r in receipts),
                        'truncated_calls': sum(bool(r['truncated']) for r in receipts)})
    arms = {}
    for arm in ARMS:
        rows = [r for r in records if r['arm'] == arm]
        metered = [r for r in rows if r.get('usage')]
        arms[arm] = {'scheduled': len(rows), 'known_completions': sum(r['disposition'] == 'known' for r in rows),
                     'graded_success': sum(r.get('success', False) for r in rows), 'usage_observed': len(metered),
                     'total_tokens': sum(r['usage']['total_tokens'] for r in metered),
                     'uncached_input_plus_output': sum(r['usage']['uncached_input_plus_output'] for r in metered),
                     'observed_wall_seconds': sum(r.get('wall_seconds', 0) for r in rows),
                     'reader_calls': sum(r.get('reader_calls', 0) for r in rows),
                     'map_calls': sum(r.get('map_calls', 0) for r in rows),
                     'tool_response_bytes': sum(r.get('tool_response_bytes', 0) for r in rows),
                     'source_bytes': sum(r.get('source_bytes', 0) for r in rows),
                     'tool_seconds': sum(r.get('tool_seconds', 0) for r in rows),
                     'calls_using_recorded_source': sum(r.get('calls_using_recorded_source', 0) for r in rows),
                     'state_invalidations': sum(r.get('state_invalidations', 0) for r in rows),
                     'read_views': dict(Counter(v for r in rows for v in r.get('read_views', []))),
                     'selected_view_types': dict(sum((Counter(r.get('selected_view_types', {})) for r in rows), Counter()))}
    complete = all(r['disposition'] == 'known' and r.get('usage') for r in records)
    integrity = complete and all(not r['helper_mutations'] and not r['unsupported_items'] and r['boundary_probe_passed'] for r in records)
    tasks = []
    for task in manifest['tasks']:
        rows = [r for r in records if r['task_id'] == task['id']]
        entry = {'task_id': task['id'], 'repo': task['repo'], 'title': task['title']}
        for arm in ARMS:
            group = [r for r in rows if r['arm'] == arm]
            entry[arm + '_success'] = sum(r.get('success', False) for r in group)
            entry[arm + '_tokens'] = sum(r['usage']['total_tokens'] for r in group if r.get('usage'))
            entry[arm + '_seconds'] = sum(r.get('wall_seconds', 0) for r in group)
        entry['complete'] = all(r['disposition'] == 'known' and r.get('usage') for r in rows)
        entry['token_ratio'] = entry['quality_tokens'] / entry['reader_tokens'] if entry['complete'] and entry['reader_tokens'] else None
        entry['time_ratio'] = entry['quality_seconds'] / entry['reader_seconds'] if entry['complete'] and entry['reader_seconds'] else None
        tasks.append(entry)
    token_ratio = arms['quality']['total_tokens'] / arms['reader']['total_tokens'] if complete and arms['reader']['total_tokens'] else None
    time_ratio = arms['quality']['observed_wall_seconds'] / arms['reader']['observed_wall_seconds'] if complete and arms['reader']['observed_wall_seconds'] else None
    contrast = {'pooled_token_ratio': token_ratio, 'pooled_time_ratio': time_ratio,
                'median_task_token_ratio': statistics.median(r['token_ratio'] for r in tasks) if complete else None,
                'median_task_time_ratio': statistics.median(r['time_ratio'] for r in tasks) if complete else None,
                'task_quality_disagreements': [r['task_id'] for r in tasks if r['reader_success'] != r['quality_success']]}
    return {'kind': 'eight fresh historical tasks, two independent trajectories per policy and task; descriptive',
            'complete': bool(complete), 'integrity_precheck': bool(integrity), 'records': records, 'arms': arms,
            'tasks': tasks, 'contrast': contrast,
            'practical_gate': practical_gate(tasks, token_ratio, time_ratio, complete, integrity),
            'limits': ['Eight selected task clusters, not sixteen independent tasks per policy.',
                       'Combined changes in source views, quality proxy, serialization and helper-range state.',
                       'Static quality scores are not calibrated correctness probabilities.',
                       'Prescribed initial helper use does not establish optional adoption.',
                       'Token counters are not subscription dollars; server revision and sampling seed unavailable.']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    report = summarize()
    destination = RUN / 'report.json'
    if args.check:
        if read(destination) != report:
            raise ValueError('Saved report differs')
    else:
        destination.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('complete', 'arms', 'contrast', 'practical_gate')}, indent=2))


if __name__ == '__main__':
    main()

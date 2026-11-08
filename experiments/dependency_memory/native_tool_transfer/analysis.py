"""Prospective all-arm accounting; no selection on adoption or successful repairs."""
import argparse
from collections import Counter
import json
import statistics
from .common import RUN, ARMS, REPEATS, read, write

COMPARISONS = [('bundle', 'native'), ('reader', 'native'), ('cost', 'native'), ('bundle', 'cost')]


def loss_weight_boundary(delta_tokens, delta_failures):
    """Solve delta_tokens + lambda * delta_failures <= 0 for lambda >= 0."""
    if delta_failures < 0:
        return {'condition': 'lambda >= lower', 'lower': max(0, delta_tokens / -delta_failures),
                'units': 'reported tokens per failed repair'}
    if delta_failures > 0:
        upper = -delta_tokens / delta_failures
        return {'condition': 'no nonnegative lambda' if upper < 0 else '0 <= lambda <= upper',
                'upper': upper if upper >= 0 else None, 'units': 'reported tokens per failed repair'}
    return {'condition': 'all nonnegative lambda' if delta_tokens <= 0 else 'no nonnegative lambda',
            'units': 'reported tokens per failed repair'}


def gate(tasks, treatment, baseline, token_ratio, time_ratio, complete, integrity):
    quality_difference = sum(row[treatment]['passes'] - row[baseline]['passes'] for row in tasks)
    no_task_loss = all(row[treatment]['passes'] >= row[baseline]['passes'] for row in tasks)
    no_collapse = all(not (row[baseline]['passes'] == 2 and row[treatment]['passes'] == 0) for row in tasks)
    ready = bool(complete and integrity and token_ratio is not None and time_ratio is not None)
    efficiency = ready and no_task_loss and token_ratio <= .85 and time_ratio <= 1.10
    quality = ready and quality_difference >= 2 and token_ratio <= 1.10 and time_ratio <= 1.10 and no_collapse
    return {'complete_integrity_precheck': ready, 'additional_passes': quality_difference,
            'no_task_quality_loss': no_task_loss, 'no_two_to_zero_task': no_collapse,
            'efficiency_path': bool(efficiency), 'quality_path': bool(quality),
            'candidate_before_independent_audit': bool(efficiency or quality)}


def summarize():
    manifest = read(RUN / 'manifest.json')
    schedule = manifest['schedule']
    expected = {(t['id'], a, r) for t in manifest['tasks'] for a in ARMS for r in range(1, REPEATS + 1)}
    if len(schedule) != 64 or len({x['id'] for x in schedule}) != 64 or {
            (x['task_id'], x['arm'], x['repeat']) for x in schedule} != expected:
        raise ValueError('Schedule differs from the frozen 8 x 4 x 2 allocation')
    episodes = []
    for row in schedule:
        folder = RUN / 'episodes' / row['id']
        if not (folder / 'result.json').exists():
            episodes.append({**row, 'disposition': 'admitted_unreconciled'
                             if (folder / 'admission.json').exists() else 'not_admitted'})
            continue
        result = read(folder / 'result.json')
        sandbox = read(RUN / 'sandbox' / (row['id'] + '.json'))
        episodes.append({**row, **result, 'disposition': 'known' if result['known_completion'] else 'unknown',
                         'sandbox_passed': sandbox['exit_code'] == 0 and not sandbox['timed_out']})
    complete = all(r['disposition'] == 'known' and r.get('usage') for r in episodes)
    integrity = complete and all(r['helper_unchanged'] and r['policy_consistent'] and r['sandbox_passed'] and not r['errors']
                                and not r['unsupported_items'] for r in episodes)

    def aggregate(rows):
        metered = [r for r in rows if r.get('usage')]
        return {'scheduled': len(rows), 'known': sum(r['disposition'] == 'known' for r in rows),
                'passes': sum(r.get('success', False) for r in rows), 'metered': len(metered),
                'tokens': sum(r['usage']['total_tokens'] for r in metered),
                'uncached_input_plus_output': sum(r['usage']['uncached_input_plus_output'] for r in metered),
                'seconds': sum(r.get('wall_seconds', 0) for r in rows),
                'helper_adopters': sum(r.get('helper_calls', 0) > 0 for r in rows),
                'source_read_adopters': sum(r.get('read_calls', 0) > 0 for r in rows),
                'optimizer_adopters': sum(r.get('optimizer_reads', 0) > 0 for r in rows),
                'helper_calls': sum(r.get('helper_calls', 0) for r in rows),
                'response_bytes': sum(r.get('response_bytes', 0) for r in rows),
                'helper_seconds': sum(r.get('helper_seconds', 0) for r in rows),
                'read_views': dict(Counter(v for r in rows for v in r.get('read_views', [])))}

    arms = {a: aggregate([r for r in episodes if r['arm'] == a]) for a in ARMS}
    tasks = [{'task_id': t['id'], 'repo': t['repo'], **{
        a: aggregate([r for r in episodes if r['task_id'] == t['id'] and r['arm'] == a]) for a in ARMS}}
             for t in manifest['tasks']]
    comparisons = []
    for treatment, baseline in COMPARISONS:
        t, b = arms[treatment], arms[baseline]
        tokens = t['tokens'] / b['tokens'] if complete and b['tokens'] else None
        seconds = t['seconds'] / b['seconds'] if complete and b['seconds'] else None
        comparisons.append({'treatment': treatment, 'baseline': baseline,
            'token_ratio': tokens, 'time_ratio': seconds,
            'median_task_token_ratio': statistics.median(r[treatment]['tokens'] / r[baseline]['tokens'] for r in tasks) if complete else None,
            'median_task_time_ratio': statistics.median(r[treatment]['seconds'] / r[baseline]['seconds'] for r in tasks) if complete else None,
            'gate': gate(tasks, treatment, baseline, tokens, seconds, complete, integrity),
            'failure_loss_sensitivity': loss_weight_boundary(t['tokens'] - b['tokens'],
                b['passes'] - t['passes']) if complete else None})
    frontier = []
    if complete:
        for arm, row in arms.items():
            dominated = any(other != arm and value['passes'] >= row['passes'] and value['tokens'] <= row['tokens']
                            and value['seconds'] <= row['seconds'] and
                            (value['passes'], -value['tokens'], -value['seconds']) != (row['passes'], -row['tokens'], -row['seconds'])
                            for other, value in arms.items())
            if not dominated:
                frontier.append(arm)
    return {'kind': 'Optional tools versus ordinary native tools; selected development cohort',
        'complete_accounting': bool(complete), 'integrity_precheck': bool(integrity),
        'arms': arms, 'tasks': tasks, 'comparisons': comparisons, 'pareto_arms': frontier,
        'bundle_adoption_threshold_met': arms['bundle']['optimizer_adopters'] >= 8,
        'episodes': episodes,
        'limits': ['Eight selected task clusters; repeated trajectories are not new sampled tasks.',
                   'Optional availability includes nonuse; no per-adopter causal comparison.',
                   'Reported tokens and illustrative failure-loss weights are not dollars or calibrated repair loss.',
                   'Candidate gates require independent usage, access, source and patch audits.',
                   'Prior development and multiple comparisons preclude a confirmatory population claim.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output')
    args = parser.parse_args()
    result = summarize()
    if args.output:
        write(RUN / args.output, result)
    print(json.dumps({key: result[key] for key in ('complete_accounting', 'arms', 'comparisons',
                     'bundle_adoption_threshold_met')}, indent=2))

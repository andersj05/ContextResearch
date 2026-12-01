"""Post-run audit/reporting only; never launches or changes the frozen analysis.

Developed during and after the November 16 allocation. Requires all 64 saved dispositions.
Reconciles raw native accounting, two grades and the frozen analysis, then saves
descriptive totals and hashes. This is not a replacement decision rule.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.analysis import analyze
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.runner import verify

RUN = ROOT / 'experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_report(final, audit):
    """Render every planned arm/task/comparison, without changing the analysis."""
    def ratio(value):
        return 'unknown' if value is None else f'{value:.4f}'

    def gate(value):
        return 'unassessable' if value is None else ('pass' if value else 'fail')

    lines = ['# Completed 64-run MCP policy pilot', '',
             'This report is generated from the frozen analysis and the post-run accounting audit.', '',
             f"Common validity: **{'pass' if final['assessable'] else 'unassessable'}**. "
             f"Joint primary gate: **{gate(final['joint_primary_gate'])}**. "
             f"Selector-use gate: **{gate(final['selector_use_gate'])}**. "
             f"Continue selector replication: **{gate(final['continue_selector_replication'])}**.", '',
             'The primary gate requires one common quality or efficiency route against both native and reader. '
             'The separately frozen selector-use requirement is at least 8/16 bundle identities. '
             'These are selected-pilot investment thresholds, not significance or equivalence tests.', '',
             '## Arms', '',
             '| Arm | Passing patches /16 | Reported tokens | Native minutes | Helper users /16 | Support-selection users /16 |',
             '|---|---:|---:|---:|---:|---:|']
    for arm, row in final['arms'].items():
        tokens = 'unknown' if row['tokens'] is None else f"{row['tokens']:,}"
        minutes = 'unknown' if row['elapsed_ms'] is None else f"{row['elapsed_ms']/60000:.3f}"
        lines.append(f"| {arm} | {row['passes']} | {tokens} | {minutes} | "
                     f"{audit['arm_descriptive_totals'][arm]['helper_users']} | {row['support_selection_identities']} |")
    lines += ['', 'Tokens are reported input plus output, with cached input counted once. All attempts remain included. '
              'Native time includes in-episode startup and tool work. Provider revision, sampling seed and actual subscription debit are unavailable.', '',
              '## Task outcomes', '', '| Task | Native /2 | Reader /2 | Cost /2 | Bundle /2 |', '|---|---:|---:|---:|---:|']
    for task in sorted(final['arms']['native']['task_passes']):
        counts = ' | '.join(str(final['arms'][arm]['task_passes'][task]) for arm in ('native', 'reader', 'cost', 'bundle'))
        lines.append(f'| {task} | {counts} |')
    dependency_tasks = {'markdown-1678', 'humanize-465', 'boltons-475', 'cachetools-445', 'cachetools-441'}
    lines += ['', '## Predeclared task strata (descriptive)', '',
              'These are the five dependency-bearing and three local tasks identified in the frozen protocol. '
              'No subgroup replaces the full-cohort gate.', '',
              '| Stratum | Arm | Passing / scheduled | Reported tokens | Native minutes |',
              '|---|---|---:|---:|---:|']
    for dependency, label in ((True, 'Dependency-bearing'), (False, 'Local')):
        for arm in final['arms']:
            rows = [r for r in audit['episode_metrics'] if r['arm'] == arm
                    and (r['task'] in dependency_tasks) == dependency]
            passed = sum(r['passed'] is True for r in rows)
            tokens = f"{sum(r['tokens'] for r in rows):,}" if all(r['usage_known'] for r in rows) else 'unknown'
            lines.append(f"| {label} | {arm} | {passed}/{len(rows)} | {tokens} | "
                         f"{sum(r['elapsed_ms'] for r in rows)/60000:.3f} |")
    lines += ['', '## Observed index coverage', '',
              'Only returned packets describe model-observed index coverage. These counts are not semantic-completeness guarantees.', '',
              '| Identity | Command | Python files | Symbols | Source bytes | Limit hit | Skipped count |',
              '|---|---|---:|---:|---:|---|---:|']
    for row in audit['observed_indexes']:
        index = row['index']
        lines.append(f"| {row['identity']} | {row['command']} | {index.get('python_files', 'unknown')} | "
                     f"{index.get('symbols', 'unknown')} | {index.get('source_bytes', 'unknown')} | "
                     f"{index.get('limit_hit', 'unknown')} | {index.get('skipped_count', 'unknown')} |")
    if not audit['observed_indexes']:
        lines.append('| No index-bearing packets | — | — | — | — | — | — |')
    lines += ['', 'The pre-run checkout inventory is separate. No cost or bundle packet contrast can be inferred from episodes that made no helper calls.']
    lines += ['', '## All directed comparisons', '',
              'A ratio below one favors the first arm on that resource. Ratios are displayed rounded; the gates use exact integer inequalities.', '',
              '| Treatment vs comparator | Pass difference | Pooled tokens | Pooled time | Median task token ratio | Median task time ratio | Quality route | Efficiency route |',
              '|---|---:|---:|---:|---:|---:|---|---|']
    for name, row in final['comparisons'].items():
        if not row['assessable']:
            lines.append(f'| {name} | unknown | unknown | unknown | unknown | unknown | unassessable | unassessable |')
            continue
        lines.append(f"| {name} | {row['pass_difference']:+d} | {ratio(row['pooled_ratios']['tokens'])} | "
                     f"{ratio(row['pooled_ratios']['elapsed_ms'])} | {ratio(row['median_task_ratios']['tokens'])} | "
                     f"{ratio(row['median_task_ratios']['elapsed_ms'])} | {gate(row['quality'])} | {gate(row['efficiency'])} |")
    lines += ['', 'Per-task resource ratios, repository gains, all episode values and missing-outcome bounds are retained in '
              '[the frozen analysis](final-analysis.json). No secondary contrast rescues the joint primary gate.', '',
              '## Accounting and verification', '',
              f"- {audit['complete_records']} saved dispositions; {audit['launch_bindings_verified']:,} launch bindings verified.",
              f"- {audit['distinct_native_thread_ids']} distinct reported native session IDs; no reuse across identities.",
              f"- {audit['case_outcomes']['trusted']:,} named trusted case outcomes and "
              f"{audit['case_outcomes']['replay']:,} independently replayed outcomes match.",
              f"- Native process time: {audit['native_episode_seconds']/60:.3f} minutes.",
              f"- Outside-episode grading: {audit['outside_episode_grade_seconds']['trusted']/60:.3f} minutes trusted, "
              f"{audit['outside_episode_grade_seconds']['replay']/60:.3f} minutes replay.",
              f"- The 26 qualifying control receipts contain {audit['qualified_control_seconds_known']/60:.3f} measured minutes; "
              f"{audit['qualified_controls_without_timing']} lack timing. Complete preparation wall time is not available.",
              '- The approved second smoke is separate: 134,368 reported tokens, 72.750 seconds and two passing 19-case grades. '
              'The original failed smoke remains retained with unknown usage.', '',
              'The Boltons amendment excludes 12 cases from actor public commands only. Full trusted grading remains unchanged. '
              'The audit checks raw native usage, prompt identities, grades, replay, session freshness and the saved frozen analysis; '
              'it also hashes the retained episode/grading evidence. Concrete access probes and bound profiles are not a universal isolation proof.', '',
              '## Failed repairs', '']
    lines += [f"- `{row['identity']}`: {len(row['cases'])} failing/error case outcomes." for row in audit['failed_repairs']]
    if not audit['failed_repairs']:
        lines.append('None.')
    lines += ['', 'Exact case identities and descriptive helper/cost totals are in [the closeout audit](closeout-audit.json).', '',
              '## Scope', '',
              'Eight selected historical public tasks, four repositories, two repetitions per arm. Training exposure is unknown. '
              'The [pre-run size inventory](source-inventory.json) describes these checkouts; it does not identify repository-size scaling. '
              'The current heuristic is not draft 0.4\'s recovery policy, and source remains recoverable. This pilot does not validate that theorem or show a native-compaction gain.', '',
              '[Frozen protocol](../../mcp_policy_transfer/design_2026-11-16/PROTOCOL.md) · '
              '[Approved amendments](../../mcp_policy_transfer/execution_2026_11_16/ADOPTION.md) · '
              '[Launch manifest](launch-manifest.json) · [Source audit script](../../../../scripts/audit_mcp_policy_transfer.py)']
    (RUN / 'REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')


def main():
    manifest = read(RUN / 'launch-manifest.json')
    final = read(RUN / 'final-analysis.json')
    verify(manifest)
    rows = []
    metrics = []
    totals = defaultdict(Counter)
    grade_seconds = Counter()
    case_counts = Counter()
    failures = []
    views = defaultdict(Counter)
    thread_owners = {}
    identities_without_thread_ids = []
    observed_indexes = []
    for spec in manifest['episodes']:
        identity = spec['identity']
        folder = RUN / 'episodes' / identity
        admission = read(folder / 'admission.json')
        raw = read(folder / 'record.json')
        row = read(folder / 'reconciled.json')
        grades = {kind: read(RUN / 'grading' / identity / kind / 'grade.json')
                  for kind in ('trusted', 'replay')}
        require(admission['identity'] == raw['identity'] == row['identity'] == identity,
                'Identity mismatch: ' + identity)
        require(admission['prompt_sha256'] == spec['prompt_sha256'], 'Prompt mismatch: ' + identity)
        require(raw['elapsed_ms'] == row['elapsed_ms'], 'Elapsed mismatch: ' + identity)
        require(raw['timed_out'] == row['timed_out'], 'Timeout mismatch: ' + identity)
        thread_ids = raw['native'].get('thread_ids', [])
        if not thread_ids:
            identities_without_thread_ids.append(identity)
        for thread_id in set(thread_ids):
            require(thread_id not in thread_owners, 'Native session reused across identities')
            thread_owners[thread_id] = identity
        for kind, grade in grades.items():
            require(grade['known'] == row['grade_known'], 'Grade known mismatch: ' + identity)
            require(grade['passed'] == row['passed'], 'Grade mismatch: ' + identity)
            grade_seconds[kind] += grade['seconds']
            case_counts[kind] += len(grade.get('cases', []))
        require(grades['trusted']['cases'] == grades['replay']['cases'], 'Case replay mismatch: ' + identity)
        if row['usage_known']:
            usage = raw['native']['usage']
            require(usage == row['reported_usage'], 'Native usage mismatch: ' + identity)
            require(usage['input_tokens'] + usage['output_tokens'] == row['tokens'],
                    'Token definition mismatch: ' + identity)
        else:
            require(row['tokens'] is None, 'Unknown usage must not become zero: ' + identity)
        selected = any(r['receipt'].get('view') == 'full_roots_selected_support'
                       and r['receipt'].get('optimizer_states', 0) > 0
                       for r in row['helper_receipts'])
        require(selected == row['support_selected'], 'Selector-use mismatch: ' + identity)
        arm = spec['arm']
        totals[arm]['helper_users'] += row['helper_calls'] > 0
        for key in ('helper_calls', 'helper_response_bytes', 'helper_operation_ns'):
            totals[arm][key] += row[key]
        totals[arm]['known_uncached_input_plus_output'] += row.get('uncached_input_plus_output') or 0
        totals[arm]['unknown_usage'] += not row['usage_known']
        for receipt in row['helper_receipts']:
            views[arm][receipt['receipt'].get('view', 'unspecified')] += 1
        for journal in (folder / 'journals').glob('server-*.jsonl'):
            for line in journal.read_text(encoding='utf-8').splitlines():
                entry = json.loads(line)
                if entry.get('kind') == 'response' and entry.get('packet'):
                    packet = json.loads(entry['packet'])
                    if isinstance(packet, dict) and packet.get('index'):
                        observed_indexes.append({'identity': identity, 'command': packet.get('command'),
                                                 'snapshot_sha256': packet.get('snapshot_sha256'),
                                                 'index': packet['index']})
        if not row['passed']:
            failures.append({'identity': identity, 'cases': [c for c in grades['trusted']['cases']
                            if c[1] not in ('passed', 'skipped')], 'timed_out': row['timed_out']})
        metrics.append({**{k: spec[k] for k in ('identity', 'task', 'repository', 'repeat', 'arm')},
                        **{k: row[k] for k in ('passed', 'grade_known', 'usage_known', 'tokens',
                           'elapsed_ms', 'timed_out', 'native_completed', 'helper_calls', 'support_selected')}})
        rows.append(row)
    require(len(rows) == 64, 'Incomplete allocation')
    require(analyze(manifest['episodes'], rows) == final, 'Frozen analysis differs from saved records')
    # A second expression of the exact engineering gate, using task aggregates.
    # Denominators and comparisons are fixed in the pre-admission protocol.
    if final['assessable']:
        b = final['arms']['bundle']
        routes = []
        for comparator in ('native', 'reader'):
            c = final['arms'][comparator]
            deltas = {t: b['task_passes'][t] - c['task_passes'][t] for t in b['task_passes']}
            repositories = Counter()
            for task, delta in deltas.items():
                repository = next(s['repository'] for s in manifest['episodes'] if s['task'] == task)
                repositories[repository] += delta
            time_ok = 10 * b['elapsed_ms'] <= 11 * c['elapsed_ms']
            quality = (sum(deltas.values()) >= 2 and time_ok and 10*b['tokens'] <= 11*c['tokens']
                       and all(delta > -2 for delta in deltas.values())
                       and sum(delta > 0 for delta in repositories.values()) >= 2)
            efficiency = (all(delta >= 0 for delta in deltas.values()) and time_ok
                          and 100*b['tokens'] <= 85*c['tokens'])
            comparison = final['comparisons']['bundle_vs_' + comparator]
            require((quality, efficiency) == (comparison['quality'], comparison['efficiency']),
                    'Independent gate mismatch: ' + comparator)
            routes.append((quality, efficiency))
        require(final['joint_primary_gate'] == (all(r[0] for r in routes) or all(r[1] for r in routes)),
                'Joint route mismatch')
    hashes = {}
    inputs = [RUN / 'launch-manifest.json', RUN / 'final-analysis.json',
              RUN / 'source-inventory.json', Path(__file__).resolve()]
    for branch in ('episodes', 'grading'):
        inputs.extend(p for p in (RUN / branch).rglob('*') if p.is_file())
    for path in sorted(inputs):
        hashes[path.relative_to(ROOT).as_posix()] = sha256(path.read_bytes()).hexdigest()
    control_times = [read(Path(path)).get('seconds') for path in manifest['control_receipts']]
    audit = {'created_utc': datetime.now(timezone.utc).isoformat(), 'passed': True,
             'complete_records': len(rows), 'launch_bindings_verified': len(manifest['bindings_sha256']),
             'saved_analysis_reproduced': True, 'exact_primary_gate_rechecked': bool(final['assessable']),
             'distinct_native_thread_ids': len(thread_owners),
             'identities_without_thread_ids': identities_without_thread_ids,
             'case_outcomes': dict(case_counts), 'outside_episode_grade_seconds': dict(grade_seconds),
             'native_episode_seconds': sum(r['elapsed_ms'] for r in rows) / 1000,
             'qualified_control_seconds_known': sum(t for t in control_times if t is not None),
             'qualified_controls_without_timing': sum(t is None for t in control_times),
             'complete_preparation_wall_time': None,
             'arm_descriptive_totals': dict(totals), 'helper_views': dict(views),
             'observed_indexes': observed_indexes,
             'failed_repairs': failures, 'episode_metrics': metrics, 'evidence_sha256': hashes,
             'scope': 'Post-run accounting verification; not another model trial or altered success criterion.'}
    (RUN / 'closeout-audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8', newline='\n')
    write_report(final, audit)
    print(json.dumps({k: v for k, v in audit.items() if k not in ('episode_metrics', 'evidence_sha256')}))


if __name__ == '__main__':
    main()

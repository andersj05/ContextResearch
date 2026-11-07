"""Recompute descriptive mechanism counts from saved receipts and audited events."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'experiments/dependency_memory/results/context_controller_2026-11-06'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def summarize():
    report = read(RUN / 'report.json')
    audit = read(RUN / 'accounting_audit.json')
    choices = read(RUN / 'choice_replay.json')
    if not report['complete'] or not audit['passed'] or audit.get('partial'):
        raise ValueError('Complete outcomes and final accounting audit required')
    if not choices['all_eligible_actual_choices_reproduced']:
        raise ValueError('Observed helper packets must reproduce before interpreting menu contrasts')
    by_id = {r['id']:r for r in audit['records']}
    arms = {}
    initial_reads = []
    error_kinds = {}
    git_failures = []
    for arm in ('reader', 'batch', 'adaptive'):
        rows = [r for r in report['records'] if r['arm'] == arm]
        receipts = []
        for row in rows:
            folder = RUN / 'episodes' / row['id']
            calls = [json.loads(s) for s in (folder / 'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder / 'calls.jsonl').exists() else []
            receipts.extend(calls)
            reads = [r for r in calls if r['command'] == 'read']
            if reads:
                initial_reads.append(dict(id=row['id'], arm=arm, **reads[0]))
            events = [json.loads(s) for s in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
            for event in events:
                item = event.get('item', {})
                if event.get('type') == 'item.completed' and item.get('type') == 'command_execution' and 'Not a git repository' in item.get('aggregated_output',''):
                    git_failures.append(row['id'])
                if (event.get('type') != 'item.completed' or item.get('type') != 'command_execution'
                    or 'reader.py' not in item.get('command','') or item.get('exit_code') in (None, 0)):
                    continue
                output = item.get('aggregated_output','')
                kind = ('byte_option_position' if 'unrecognized arguments: --max-bytes' in output
                        else 'unknown_symbol' if 'Unknown symbol' in output
                        else 'continuation_outside_definition' if '--start-line must lie inside' in output else 'other')
                error_kinds[kind] = error_kinds.get(kind, 0) + 1
        read_calls = [r for r in receipts if r['command'] == 'read']
        audits = [by_id[r['id']] for r in rows]
        arms[arm] = dict(
            successful_read_calls=len(read_calls),
            successful_map_calls=sum(r['command'] == 'map' for r in receipts),
            read_packet_bytes=sum(r['response_bytes'] for r in read_calls),
            raw_source_bytes_in_read_packets=sum(r['source_bytes'] for r in read_calls),
            map_packet_bytes=sum(r['response_bytes'] for r in receipts if r['command'] == 'map'),
            truncated_read_calls=sum(r['truncated'] for r in read_calls),
            forced_narrow_no_candidates=sum(r['view']=='narrow' and not r['candidates'] for r in read_calls),
            forced_narrow_no_fitting_support=sum(r['view']=='narrow' and bool(r['candidates']) and r.get('options_considered')==1 for r in read_calls),
            cost_selected_narrow=sum(r['view']=='narrow' and r.get('options_considered',0)>1 for r in read_calls),
            calls_with_multiple_feasible_subsets=sum(r.get('options_considered',0)>1 for r in read_calls),
            unsuccessful_reader_commands=sum(r['unsuccessful_reader_command_count'] for r in audits),
            episodes_with_unsuccessful_reader_command=sum(r['unsuccessful_reader_command_count']>0 for r in audits),
            ordinary_search_read_commands_after_initial_read=sum(r['ordinary_search_read_command_heuristic']['after_initial_read'] or 0 for r in audits),
            all_initial_reads_before_production_file_change=all(r['read_before_production_file_change'] is True for r in audits),
            visible_full_packet_matches=sum(r['visible_full_packet_matches'] for r in audits),
            receipt_count=sum(r['receipt_count'] for r in audits))
    eligible = [r for r in choices['records'] if r['eligible']]
    adaptive = [r for r in eligible if r['id'].endswith('--adaptive')]
    return dict(kind='descriptive mechanism analysis; fixed-request menu replay is post hoc',
                arms=arms,initial_reads=initial_reads,unsuccessful_reader_command_kinds=error_kinds,
                actor_git_inspection_failures=dict(commands=len(git_failures),episodes=sorted(set(git_failures))),
                matched_request_replay=dict(eligible=len(eligible),
                    identical_batch_and_adaptive=sum(r['same_batch_and_adaptive'] for r in eligible),
                    all_actual_views_reproduced=choices['all_eligible_actual_choices_reproduced'],
                    adaptive_requests_eligible=len(adaptive),
                    adaptive_requests_different_from_fixed_batch=sum(not r['same_batch_and_adaptive'] for r in adaptive)),
                limits=['Source bytes are raw UTF-8 text; packet bytes also include escaping and metadata.',
                        'Packet-byte totals cover successful helper responses; episode tokens and time retain failed invocation costs.',
                        'Full-packet matches refer to captured CLI output, not independently observed model-side retention.',
                        'Ordinary-read counts use explicit rg/Get-Content/Select-String command heuristics and are not exhaustive.',
                        'A forced narrow view is not evidence of an active cost tradeoff.',
                        'Deterministic menu replay does not infer counterfactual agent outcomes.'])


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    result=summarize();target=RUN/'mechanisms.json'
    if args.check:
        if read(target)!=result:raise ValueError('Saved mechanism counts differ')
    else:target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='initial_reads'},indent=2))

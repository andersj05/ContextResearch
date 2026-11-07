"""Descriptive counts of observed v2 calls, failures and initial-request replay."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.context_controller_v2.analyze import invalidated_state_files
RUN=ROOT/'experiments/dependency_memory/results/context_controller_v2_2026-11-06'


def read(path):return json.loads(path.read_text(encoding='utf-8'))


def summarize():
    report=read(RUN/'report.json');audit=read(RUN/'accounting_audit.json')
    replay=read(RUN/'choice_replay.json')
    if not audit['allocation_closed'] or not audit['data_integrity_passed']:
        raise ValueError('All scheduled terminal records and data-integrity checks required; accounting gaps remain explicit')
    audits={r['id']:r for r in audit['records']}
    arms={};errors=Counter();episodes=[]
    for arm in ('reader','quality'):
        calls=[];checks=[];git_failures=[]
        for row in report['records']:
            if row['arm']!=arm:continue
            folder=RUN/'episodes'/row['id']
            current=[json.loads(s) for s in (folder/'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder/'calls.jsonl').exists() else []
            calls.extend(current);checks.append(audits[row['id']])
            reads=[r for r in current if r['command']=='read']
            episodes.append(dict(id=row['id'],read_views=[r['view'] for r in reads],
                                 actual_view_types=dict(Counter(v['view'] for r in reads for v in r.get('selected_views',[]))),
                                 later_calls_using_state=sum(r.get('known_source_lines',0)>0 for r in reads),
                                 invalidated_files=[p for r in current for p in invalidated_state_files(r)],
                                 quality_scores=[r['uncovered_evidence_score'] for r in reads if 'uncovered_evidence_score' in r]))
            events=[json.loads(s) for s in (folder/'events.jsonl').read_text(encoding='utf-8').splitlines()]
            for event in events:
                item=event.get('item',{})
                if event.get('type')!='item.completed' or item.get('type')!='command_execution':continue
                output=item.get('aggregated_output','')
                if 'Not a git repository' in output or 'detected dubious ownership' in output or 'not a git repository' in output:
                    git_failures.append(row['id'])
                if 'reader.py' not in item.get('command','') or item.get('exit_code') in (None,0):continue
                kind=('unknown_symbol' if 'Unknown symbol' in output else
                      'argument_parse' if 'unrecognized arguments' in output or 'arguments are required' in output else
                      'continuation' if '--start-line must lie inside' in output else 'other_or_mixed_command')
                errors[(arm,kind)]+=1
        reads=[r for r in calls if r['command']=='read']
        fine=[r for r in reads if r['view']=='fine_views']
        arms[arm]=dict(successful_reads=len(reads),successful_maps=sum(r['command']=='map' for r in calls),
            native_completions=sum(r['native_known_completion'] for r in checks),
            completed_and_passed=sum(r['native_known_completion'] and r['success'] for r in checks),
            usage_observed=sum(r['usage_matches'] for r in checks),
            wrapper_phases=dict(Counter(r['wrapper_phase'] for r in checks)),
            read_packet_bytes=sum(r['response_bytes'] for r in reads),
            read_source_bytes=sum(r['source_bytes'] for r in reads),
            map_packet_bytes=sum(r['response_bytes'] for r in calls if r['command']=='map'),
            truncated_reads=sum(r['truncated'] for r in reads),
            view_counts=dict(Counter(r['view'] for r in reads)),
            selected_view_types=dict(Counter(v['view'] for r in fine for v in r['selected_views'])),
            selected_roles=dict(Counter(v['role'] for r in fine for v in r['selected_views'] if v['view']!='deferred')),
            selected_public_tests=sum(v['role']=='public_test' and v['view']!='deferred' for r in fine for v in r['selected_views']),
            calls_with_public_test_candidates=sum(any(c['role']=='public_test' for c in r['candidates']) for r in fine),
            optimizer_states=sum(r.get('optimizer_states',0) for r in reads),
            source_state_used=sum(r.get('known_source_lines',0)>0 for r in reads),
            fine_reads_with_prior_ranges=sum(r.get('known_source_lines',0)>0 for r in fine),
            invalidated_files=sum(len(invalidated_state_files(r)) for r in calls),
            full_visible_packet_matches=sum(r['visible_full_packet_matches'] for r in checks),
            receipt_count=len(calls),
            all_initial_reads_before_observed_production_edit=all(r['read_before_production_file_change'] is True for r in checks),
            unsuccessful_reader_shell_commands=sum(r['unsuccessful_reader_command_count'] for r in checks),
            ordinary_search_read_commands_before_initial_read=sum(r['ordinary_search_read_command_heuristic']['before_initial_read'] or 0 for r in checks),
            ordinary_search_read_commands_after_initial_read=sum(r['ordinary_search_read_command_heuristic']['after_initial_read'] or 0 for r in checks),
            ordinary_file_read_commands_before_initial_read=sum(r['ordinary_file_read_command_heuristic']['before_initial_read'] or 0 for r in checks),
            episodes_with_ordinary_file_reads_before_initial_read=sum((r['ordinary_file_read_command_heuristic']['before_initial_read'] or 0)>0 for r in checks),
            git_failures=dict(commands=len(git_failures),episodes=sorted(set(git_failures))))
    return dict(kind='Descriptive observed mechanisms and offline replay; no causal component attribution',
                complete_accounting=audit['complete_accounting'],
                disclosed_accounting_gaps=audit['disclosed_accounting_gaps'],
                arms=arms,episodes=episodes,
                helper_shell_error_kinds=[dict(arm=a,kind=k,count=n) for (a,k),n in sorted(errors.items())],
                initial_request_replay={k:v for k,v in replay.items() if k!='records'},
                limits=['A nonzero mixed shell command need not mean its reader subcommand failed.',
                        'Ordinary read/search counts use a command-string heuristic, not exhaustive instrumentation.',
                        'State records emitted source, not actual model retention.',
                        'source_state_used is the legacy counter for reads with prior ranges available; full and baseline paths do not use those ranges for selection.',
                        'Initial-request replay does not infer counterfactual downstream repairs or tokens.',
                        'Packet-byte savings alone do not establish a practical gain.'])


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    result=summarize();path=RUN/'mechanisms.json'
    if args.check:
        if read(path)!=result:raise ValueError('Saved mechanism report differs')
    else:path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='episodes'},indent=2))

"""Descriptive accounting under the unchanged prospective practical-gain gate."""
from collections import Counter
import json
from pathlib import Path
import statistics
from .fresh_common import ROOT, RUN, ARMS, REPEATS, read, write, digest, now
from ..context_controller_v2.analyze import practical_gate


def summarize():
    manifest=read(RUN/'manifest.json')
    rows=manifest['schedule']
    expected={(t['id'],a,r) for t in manifest['tasks'] for a in ARMS for r in range(1,REPEATS+1)}
    if len(rows)!=32 or len({r['id'] for r in rows})!=32 or {(r['task_id'],r['arm'],r['repeat']) for r in rows}!=expected:
        raise ValueError('Allocation differs from the prospective 8 x 2 x 2 comparison')
    records=[]
    for row in rows:
        folder=RUN/'episodes'/row['id']
        if not (folder/'result.json').exists():
            records.append({**row,'disposition':'admitted_unreconciled' if (folder/'admission.json').exists() else 'not_admitted'})
            continue
        result=read(folder/'result.json')
        sandbox=read(RUN/'sandbox'/(row['id']+'.json'))
        records.append({**row,**result,'disposition':'known' if result['known_completion'] else 'unknown_completion',
                        'sandbox_passed':sandbox['exit_code']==0 and not sandbox['timed_out']})
    complete=all(r['disposition']=='known' and r.get('usage') for r in records)
    integrity=complete and all(r['helper_unchanged'] and r['sandbox_passed'] and not r['unsupported_items'] and not r['errors'] for r in records)
    arms={}
    for arm in ARMS:
        group=[r for r in records if r['arm']==arm]
        metered=[r for r in group if r.get('usage')]
        arms[arm]={'scheduled':len(group),'known_completions':sum(r['disposition']=='known' for r in group),
            'saved_patch_passes':sum(r.get('success',False) for r in group),'usage_observed':len(metered),
            'reported_input_plus_output':sum(r['usage']['total_tokens'] for r in metered),
            'uncached_input_plus_output':sum(r['usage']['uncached_input_plus_output'] for r in metered),
            'observed_wall_seconds':sum(r.get('wall_seconds',0) for r in group),
            'read_calls':sum(r.get('read_calls',0) for r in group),
            'optimizer_reads':sum(r.get('optimizer_reads',0) for r in group),
            'public_test_reads':sum(r.get('public_test_reads',0) for r in group),
            'first_read_pristine':sum(r.get('first_read_pristine',False) for r in group),
            'response_bytes':sum(r.get('response_bytes',0) for r in group),
            'helper_seconds':sum(r.get('helper_seconds',0) for r in group),
            'read_views':dict(Counter(view for r in group for view in r.get('read_views',[])))}
    task_rows=[]
    for task in manifest['tasks']:
        entry={'task_id':task['id'],'repo':task['repo'],'title':task['title'],'cross_definition':task['cross_definition']}
        group=[r for r in records if r['task_id']==task['id']]
        entry['complete']=all(r['disposition']=='known' and r.get('usage') for r in group)
        for arm in ARMS:
            selected=[r for r in group if r['arm']==arm]
            entry[arm+'_success']=sum(r.get('success',False) for r in selected)
            entry[arm+'_tokens']=sum(r['usage']['total_tokens'] for r in selected if r.get('usage'))
            entry[arm+'_seconds']=sum(r.get('wall_seconds',0) for r in selected)
        entry['token_ratio']=entry['bundle_tokens']/entry['reader_tokens'] if entry['complete'] and entry['reader_tokens'] else None
        entry['time_ratio']=entry['bundle_seconds']/entry['reader_seconds'] if entry['complete'] and entry['reader_seconds'] else None
        task_rows.append(entry)
    token_ratio=arms['bundle']['reported_input_plus_output']/arms['reader']['reported_input_plus_output'] if complete and arms['reader']['reported_input_plus_output'] else None
    time_ratio=arms['bundle']['observed_wall_seconds']/arms['reader']['observed_wall_seconds'] if complete and arms['reader']['observed_wall_seconds'] else None
    # The prior tested gate uses the column name quality_success. Only rename
    # the bundle column; retain both thresholds and per-task safeguards.
    gate=practical_gate([{**row,'quality_success':row['bundle_success']} for row in task_rows],token_ratio,time_ratio,bool(complete),bool(integrity))
    return {'kind':'Selected eight-task reader/bundle development comparison','complete_accounting':bool(complete),
        'integrity_precheck':bool(integrity),'arms':arms,'tasks':task_rows,'episodes':records,
        'pooled_token_ratio':token_ratio,'pooled_time_ratio':time_ratio,
        'median_task_token_ratio':statistics.median(r['token_ratio'] for r in task_rows) if complete else None,
        'median_task_time_ratio':statistics.median(r['time_ratio'] for r in task_rows) if complete else None,
        'practical_gate_before_independent_audit':gate,
        'limits':['Eight selected tasks with repeated trajectories, not sixteen independent tasks per arm.',
                  'Prescribed first use and a combined source/menu/serialization/quality-proxy treatment.',
                  'One declared unrelated Windows case exclusion; two audited clock-dependent case labels.',
                  'Reported tokens are not dollars. Hidden provider revision, seed and subscription debit are unknown.',
                  'Independent artifact audit and every saved-patch replay are required before a gain claim.']}


def freeze_analysis():
    if list((RUN/'episodes').glob('*/admission.json')):
        raise ValueError('Analysis implementation freeze must precede every coding admission')
    files=[Path(__file__).resolve(),ROOT/'experiments/dependency_memory/context_controller_v2/analyze.py',RUN/'manifest.json']
    write(RUN/'analysis_freeze.json',{'frozen_utc':now(),'coding_admissions':0,
        'bindings':{p.relative_to(ROOT).as_posix():digest(p) for p in files}})


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze',action='store_true')
    parser.add_argument('--output')
    args=parser.parse_args()
    if args.freeze:freeze_analysis()
    else:
        result=summarize()
        if args.output:write(RUN/args.output,result)
        print(json.dumps({k:result[k] for k in ('complete_accounting','arms','practical_gate_before_independent_audit')},indent=2))

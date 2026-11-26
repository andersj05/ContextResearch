"""Aggregate saved receipts and compare measured local search and retry costs."""
from collections import Counter
from datetime import datetime
from statistics import median
from time import perf_counter_ns
from .benchmark import POLICIES
from .data import OUT, read, save
from .oracles import LCS, check, optimal_length
from .retry_design import RETRY


def usage(records):
    received=[r for r in records if r.get('usage')]
    fields=('inputTokens','cachedInputTokens','outputTokens','reasoningOutputTokens','totalTokens')
    return dict(n=len(records),metered=len(received),tokens={k:sum(r['usage'][k] for r in received) for k in fields},
        summed_episode_seconds=sum(r['wall_seconds'] for r in records),median_episode_seconds=median(r['wall_seconds'] for r in records),
        median_generation_seconds=median(r['seconds'] for r in records),
        block_seconds=(max(datetime.fromisoformat(r['finished_utc']) for r in records)-
                       min(datetime.fromisoformat(r['utc']) for r in records)).total_seconds())


def main():
    cases=read(OUT/'search.json')['programs']; audit=read(OUT/'audit.json.gz')
    search={}
    for p in POLICIES:
        search[p]=dict(attempts=sum(c[p]['attempts'] for c in cases.values()),
                       executions=sum(c[p]['executions'] for c in cases.values()),
                       seconds=sum(c[p]['median_seconds'] for c in cases.values()),
                       found=sum(c[p]['winner'] is not None for c in cases.values()),
                       all_private=sum(c[p]['private_all'] is True for c in cases.values()))
        difference=search['ordinary']['attempts']-search[p]['attempts']
        search[p]['break_even_extra_seconds_per_materialization']=(max(0,search[p]['seconds']-search['ordinary']['seconds'])/difference
                                                                 if difference else None)
    sites=[s for c in audit.values() for s in c['sites'].values()]
    mutants=[m for c in audit.values() for m in c['candidates'].values()]
    branches=dict(sites=len(sites),coverage=sum(bool(s['coverage']) for s in sites),
                  forcing=sum(bool(s['forcing']) for s in sites),operand_conflicts=sum(bool(s['operands']) for s in sites),
                  truth_conflicts=sum(bool(s['truth']) for s in sites),
                  reentry=sum(any(o['outcome']=='reentry' for t in s['trials'] for o in t['outcomes']) for s in sites),
                  candidates=len(mutants),verdicts=dict(Counter(m['veto'] for m in mutants)))
    old=read(OUT/'agent-grades.json')['assignments']
    receipts=[read(OUT/'episodes'/(r['id']+'.json')) for r in old]
    freeze=read(RETRY/'freeze.json'); retry_rows=freeze['schedule']
    dispatch={r['id']:read(RETRY/'episodes'/(r['id']+'.json')) for r in retry_rows if r['route']}
    native=dict(editors=usage(receipts),calibration=usage([read(OUT/'episodes/calibration.json')]),
                retry=usage(list(dispatch.values())),
                redundant=usage([dispatch[r['id']] for r in retry_rows if r['route'] and r['incumbent']=='alternative']))
    costs={}
    for gate in ('exact','valid'):
        charged=[dispatch[r['id']] for r in retry_rows if r['route'] and r['policy']==gate]
        costs[gate]=usage(charged)
    # The observed result already exists, as it would after running the public test. Time only the decision.
    loops={p:[] for p in ('exact','valid')}
    for repeat in range(100):
        for gate in (('exact','valid') if repeat%2==0 else ('valid','exact')):
            optimal_length.cache_clear()
            start=perf_counter_ns()
            decisions=[]
            for task,info in freeze['tasks'].items():
                chosen=[r for r in info['fixtures'] if r['id'] in info['witness_ids']]
                for incumbent in ('alternative','original'):
                    verdict=all((r['outputs'][incumbent].get('value')==r['reference'] if gate=='exact'
                                 else check(task,r['args'],r['outputs'][incumbent])) for r in chosen)
                    decisions.append(verdict)
            loops[gate].append((perf_counter_ns()-start)/1000)
            if sum(decisions)!=(0 if gate=='exact' else 2): raise ValueError('Retry decisions changed')
    costs['local_decision_microseconds_for_four']=dict(repeats=100,**{p:median(v) for p,v in loops.items()})
    select=read(OUT/'selection.json')['cohorts']['challenges']
    # Only the discovered contract discrepancy is rescored. All other tasks retain their original grades.
    from .selection import aggregate
    from .oracles import program,result
    from .data import sources
    frame=next(c for c in read(OUT/'intake.json')['rows'] if c['program']==LCS)
    new_pairs=[]; regraded={}
    for group in select['pairs']:
        pair=[]
        for r in group['submissions']:
            if r['case']==LCS:
                answer=read(OUT/'episodes'/(r['id']+'.json'))['answer']
                code=program(LCS,answer)
                outcomes={k:[check(LCS,e['args'],result(code,e['args'])) for e in frame[k]] for k in ('public','private')}
                if any(v is None for vals in outcomes.values() for v in vals): raise ValueError('Unresolved fixed grade')
                regraded[r['id']]=outcomes
                pair.append(dict(public=all(outcomes['public']),correct=all(outcomes['public']+outcomes['private'])))
            else: pair.append(r)
        new_pairs.append(pair)
    save(OUT/'accounting.json',dict(search=search,branches=branches,native=native,retry=costs,
        semantic_editor_grades=regraded,corrected_challenge_selection=aggregate(new_pairs)))
    print('branch',branches,'retry',costs,'semantic selection',aggregate(new_pairs))


if __name__=='__main__': main()

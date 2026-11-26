"""Summarize command-level receipts without importing unpublished patch text or executing traces."""
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from .common import OUT, read, save

FAILURES={'test_failure','collection','dependency','timeout','test_error','command_failure'}


def elapsed(a,b):
    if isinstance(a,(float,int)) and isinstance(b,(float,int)):
        return b-a if b>=a else None
    if not isinstance(a,str) or not isinstance(b,str):
        return None
    try:
        sec=(datetime.fromisoformat(b.replace('Z','+00:00'))-datetime.fromisoformat(a.replace('Z','+00:00'))).total_seconds()
        return sec if sec>=0 else None
    except (ValueError,TypeError):
        return None


def summarize(rows):
    tests=[t for r in rows for t in r.get('tests',[])]
    counts=Counter(t['verdict'] for t in tests)
    actions=Counter()
    for r in rows:
        actions.update(r.get('tools',{}))
    result=dict(episodes=len(rows),readable=sum('tests' in r for r in rows),projects=len({r.get('repo') for r in rows if r.get('repo')}),
        instances=len({r.get('instance') for r in rows if r.get('instance')}),tools=dict(actions),
        verdicts=dict(counts),with_test=sum(bool(r.get('tests')) for r in rows),test_invocations=len(tests),
        with_failure=sum(any(t['verdict'] in FAILURES for t in r.get('tests',[])) for r in rows),
        with_truncated_results=sum((r.get('availability') or {}).get('truncated_tool_results',0)>0 for r in rows),
        resolved=Counter(str(r.get('resolved')) for r in rows))
    by_kind={}
    for kind in sorted(FAILURES|{'all_failures'}):
        items=[(r,t) for r in rows for t in r.get('tests',[]) if t['verdict']==kind or
               kind=='all_failures' and t['verdict'] in FAILURES]
        next_action=Counter(t['next_action'] for _,t in items)
        later=[(r,t) for r,t in items if t['same']]
        subsets={}
        for label,pairs in (('any_identical',later),('read_only',[(r,t) for r,t in later if t['same']['read_only']]),
                            ('immediate',[(r,t) for r,t in later if t['same']['immediate']])):
            times=[];durations=[]
            for r,t in pairs:
                s=t['same']
                second=next(b for b in r['tests'] if b['seq']==s['seq'])
                seconds=elapsed(t['end_time'],second['end_time'])
                if seconds is not None:times.append(seconds)
                if isinstance(s['duration_ms'],(int,float)) and s['duration_ms']>=0:durations.append(s['duration_ms']/1000)
            subsets[label]=dict(n=len(pairs),episodes=len({r['id'] for r,_ in pairs}),repos=len({r['repo'] for r,_ in pairs}),
                second_verdicts=dict(Counter(t['same']['verdict'] for _,t in pairs)),
                paired_wall_n=len(times),paired_wall_median=median(times) if times else None,
                second_tool_time_n=len(durations),second_tool_time_sum=round(sum(durations),3),
                second_tool_time_median=median(durations) if durations else None)
        by_kind[kind]=dict(n=len(items),next_action=dict(next_action),**subsets)
    result.update(failures=by_kind,assertion_signatures=sum('assertion signature' in t['evidence'] for t in tests))
    return result


def main():
    rows=read(OUT/'trace-events.json.gz')
    output=dict(overall=summarize(rows))
    for key in ('config','model','scaffold','repo'):
        groups=defaultdict(list)
        for r in rows:groups[str(r.get(key))].append(r)
        output['by_'+key]={k:summarize(v) for k,v in sorted(groups.items())}
    save(OUT/'trace-summary.json.gz',output)
    o=output['overall'];print({k:o[k] for k in ('episodes','projects','instances','tools','verdicts','with_test','with_failure')})
    print(o['failures']['all_failures'])


if __name__=='__main__':
    main()

"""Replay a fixed test budget in replicate order. The selection function sees only history."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb
from .common import OUT, read, save, sha

BAD={'fail','error'}


def choose_tests(methods, previous_failures, budget):
    """Greedily cover earlier proposals. Ties follow upstream method order."""
    remaining=list(previous_failures)
    available=list(methods)
    chosen=[]
    for _ in range(min(len(available),budget)):
        best=max(available,key=lambda m:sum(m in failed for failed in remaining))
        available.remove(best)
        chosen.append(best)
        remaining=[f for f in remaining if best not in f]
    return chosen


def uniform_probability(n, bad, k):
    k=min(k,n)
    return 1-Fraction(comb(n-bad,k),comb(n,k))


def replay(tasks,grades,schedule,distinct):
    history=defaultdict(list)
    seen=set()
    records=[]
    for r in sorted(schedule,key=lambda r:(r['slug'],r['rep'])):
        slug,ident=r['slug'],r['id']
        g=grades.get(ident,{})
        if g.get('official_public') is not True or g.get('heldout') is None:
            continue
        methods=tasks[slug]['private']
        statuses={m:g['methods'][m]['status'] for m in methods}
        if any(v not in BAD|{'pass'} for v in statuses.values()):
            continue
        source=read(OUT/'actors/episodes'/(ident+'.json'))['answer']
        h=sha(source.strip().encode())
        if distinct and (slug,h) in seen:
            continue
        seen.add((slug,h))
        bad={m for m,v in statuses.items() if v in BAD}
        row=dict(id=ident,slug=slug,rep=r['rep'],source_sha=h,prior=len(history[slug]),bad=sorted(bad),budget={})
        for k in (1,3):
            baseline=methods[:k]
            chosen=choose_tests(methods,history[slug],k)
            def spent(selected):
                return next((i+1 for i,m in enumerate(selected) if m in bad),len(selected))
            row['budget'][str(k)]=dict(source=baseline,history=chosen,
                source_catch=bool(bad.intersection(baseline)),history_catch=bool(bad.intersection(chosen)),
                source_spent=spent(baseline),history_spent=spent(chosen),
                uniform_catch=str(uniform_probability(len(methods),len(bad),k)))
        history[slug].append(bad)
        records.append(row)
    stats=dict(eligible=len(records),tasks=len({r['slug'] for r in records}),
               defects=sum(bool(r['bad']) for r in records),
               defect_tasks=len({r['slug'] for r in records if r['bad']}),budget={})
    for k in ('1','3'):
        cells=[r['budget'][k] for r in records]
        stats['budget'][k]=dict(source=sum(v['source_catch'] for v in cells),history=sum(v['history_catch'] for v in cells),
                uniform_expected=float(sum(Fraction(v['uniform_catch']) for v in cells)),
                changed_selection=sum(v['source']!=v['history'] for v in cells),
                history_only=sum(v['history_catch'] and not v['source_catch'] for v in cells),
                source_only=sum(v['source_catch'] and not v['history_catch'] for v in cells),
                total_history_tests=sum(v['history_spent'] for v in cells),total_source_tests=sum(v['source_spent'] for v in cells))
    stats['one_fixed_hindsight_ceiling']=sum(max((sum(m in bad for bad in failures)
        for m in tasks[slug]['private']),default=0) for slug,failures in history.items())
    stats['best_each_patch_ceiling']=stats['defects']
    return dict(summary=stats,rows=records)


def main():
    freeze=read(OUT/'actor-freeze.json')
    tasks={r['slug']:r for r in freeze['frame']}
    grades=read(OUT/'editors-grades.json.gz')
    result={scope:replay(tasks,grades,freeze['schedule'],distinct)
            for scope,distinct in [('all',False),('unique_source_within_task',True)]}
    save(OUT/'next-check.json.gz',result)
    print(result['all']['summary'],result['unique_source_within_task']['summary'])


if __name__=='__main__':
    main()

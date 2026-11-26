"""Count paid turns, downstream grades, paired transitions and resulting repeat signals."""
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from .common import OUT, read, save


def timing(receipts):
    items=[v for v in receipts if v and v.get('status')=='answered']
    walls=[r['wall_seconds'] for r in items]
    tokens=[r['usage']['totalTokens'] for r in items if r.get('usage')]
    interval=None
    if items:
        interval=(max(datetime.fromisoformat(r['finished_utc']) for r in items)-
                  min(datetime.fromisoformat(r['utc']) for r in items)).total_seconds()
    return dict(answered=len(items),metered=len(tokens),tokens=sum(tokens),sum_editor_seconds=round(sum(walls),3),
        median_editor_seconds=round(median(walls),3) if walls else None,elapsed_span_seconds=round(interval,3) if interval is not None else None,
        generation_seconds=round(sum(r.get('seconds') or 0 for r in items),3),
        token_fields={k:sum(r['usage'].get(k,0) for r in items if r.get('usage')) for k in ('inputTokens','cachedInputTokens','outputTokens','reasoningOutputTokens')})


def passed(g):
    if g.get('official_public') is False or g.get('heldout') is False:return False
    if g.get('official_public') is True and g.get('heldout') is True:return True
    return None


def grade_counts(grades):
    return dict(n=len(grades),public_pass=sum(g.get('official_public') is True for g in grades),
        literal_pass=sum(g.get('literal_public') is True for g in grades),
        all_pass=sum(passed(g) is True for g in grades),all_fail=sum(passed(g) is False for g in grades),
        unknown=sum(passed(g) is None for g in grades),public_only_miss=sum(g.get('official_public') is True and g.get('heldout') is False for g in grades),
        literal_reject_upstream_pass=sum(g.get('official_public') is True and g.get('literal_public') is False for g in grades))


def main():
    edits=read(OUT/'actor-freeze.json')
    fix=read(OUT/'repair-freeze.json')
    first=read(OUT/'editors-grades.json.gz')
    last=read(OUT/'repairs-grades.json.gz')
    def receipt(folder,ident):
        p=OUT/folder/'episodes'/(ident+'.json')
        return read(p) if p.is_file() else None
    confirmed={r['slug'] for r in edits['frame'] if r.get('observed_tolerance')}
    base=dict(grades=grade_counts(list(first.values())),assigned=len(edits['schedule']),
        time=timing([receipt('actors',r['id']) for r in edits['schedule']]),
        by_task={slug:grade_counts([first[r['id']] for r in edits['schedule'] if r['slug']==slug]) for slug in edits['tasks']},
        by_enrichment={k:grade_counts([first[r['id']] for r in edits['schedule'] if (r['slug'] in confirmed)==v])
            for k,v in [('previous_tolerance',True),('other',False)]},
        unknown_reasons=Counter(g.get('reason',g.get('status')) for g in first.values() if passed(g) is None))
    result={}
    transitions=[]
    for gate in ('literal','upstream'):
        rows=[r for r in fix['schedule'] if r['gate']==gate]
        final=[];again=Counter();calls=[];extra=[];grouped=defaultdict(list)
        for r in rows:
            incumbent=fix['starting'][r['proposal']]
            g=last.get(r['id'],{}) if r['route'] else incumbent
            if r['route']:
                row=receipt('repairs',r['id']);calls.append(row)
                if incumbent['kind'] in ('confirmed alternative','constructed alternative'):extra.append(row)
            key='literal_public' if gate=='literal' else 'official_public'
            again[str(g.get(key))]+=1
            final.append(g);grouped[incumbent['kind']].append(g)
            transitions.append(dict(id=r['id'],proposal=r['proposal'],slug=r['slug'],gate=gate,kind=incumbent['kind'],
                called=r['route'],initial_all_pass=passed(incumbent),final_all_pass=passed(g),final_public=g.get('official_public'),test_would_route_again=g.get(key) is False))
        result[gate]=dict(proposals=len(rows),calls=len(calls),time=timing(calls),known_good_calls=timing(extra),
            final=grade_counts(final),again=dict(again),by_kind={k:grade_counts(v) for k,v in grouped.items()})
    times=timing([receipt('repairs',r['id']) for r in fix['schedule'] if r['route']])
    pairs=Counter()
    for proposal in fix['starting']:
        pair=[next(t['final_all_pass'] for t in transitions if t['proposal']==proposal and t['gate']==g) for g in ('literal','upstream')]
        pairs[str(tuple(pair))]+=1
    no_retry=grade_counts(list(fix['starting'].values()))
    output=dict(first=base,calibration=timing([receipt('actors','calibration')]),repair=result,
        repair_block_time=times,no_retry=no_retry,paired_final_counts=pairs,transitions=transitions)
    save(OUT/'accounting.json',output)
    print(base['grades'],base['time'],result,no_retry,pairs)


if __name__=='__main__':
    main()

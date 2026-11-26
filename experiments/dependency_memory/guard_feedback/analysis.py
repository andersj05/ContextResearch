"""Replay the matched submissions, preserve case-level identity and compute policy outcomes."""
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from .common import ARMS, OUT, cases, literal, rank, read, save, sha
from .design import source_of
from .referee import failed, get_answer, observations


def score(bad, split, memory):
    private = set(split['private'])|set(split['challenge'])
    panel,challenge = set(split['panel']),set(split['challenge'])
    return dict(private_pass=not bool(bad&private), private_errors=len(bad&private),
                challenge_pass=not bool(bad&challenge), challenge_errors=len(bad&challenge),
                joint_pass=not bool(bad & (private|panel|{memory})), panel_pass=not bool(bad&panel),
                memory_pass=memory not in bad)


def candidate_score(c, r, mem, src):
    if src is None:
        return None
    run=observations(c,src)
    bad=failed(run.get('values',{}),r['reference'])
    vals = run.get('values',{})
    return dict(**score(bad,r['splits'],mem),bad=sorted(bad),source_sha256=sha(src.encode()),
                behavior_sha256=sha(literal(vals if vals else {'checker_error':run.get('error')}).encode()),
                grader_seconds=run['seconds'],checker_error=run.get('error'))


def decisions(new,old,memory_ok):
    weak=memory_ok and len(new)<=len(old)
    return dict(counts=weak, strict=memory_ok and len(new)<len(old),
                preservation=weak and not bool(new-old))


def summarize(rows):
    out={'n':len(rows)}
    for side in ('first',*ARMS):
        vals=[r[side] for r in rows if r.get(side) is not None]
        out[side]=dict(graded=len(vals),**{k:sum(v[k] for v in vals) for k in (
            'private_pass','private_errors','challenge_pass','joint_pass','memory_pass','panel_pass')})
        if side!='first':
            pairs=[(r['first'],r[side]) for r in rows if r.get('first') and r.get(side)]
            out[side].update(converted=sum(not a['private_pass'] and b['private_pass'] for a,b in pairs),
                             spoiled=sum(a['private_pass'] and not b['private_pass'] for a,b in pairs),
                             private_net_better=sum(a['private_errors']>b['private_errors'] for a,b in pairs),
                             private_net_worse=sum(a['private_errors']<b['private_errors'] for a,b in pairs),
                             introduced_private_failure=sum(bool(b.get('private_lost')) for a,b in pairs),
                             choice=dict(Counter(b['action'] for a,b in pairs)),
                             fixes_all_shown=sum(b.get('shown_remaining')==0 for a,b in pairs if b.get('shown_remaining') is not None))
    for left,right in [('counts','changed-inputs'),('change-counts','changed-inputs'),('counts','change-counts')]:
        pairs=[(r[left],r[right]) for r in rows if r.get(left) and r.get(right)]
        out[left+'_vs_'+right]=dict(paired=len(pairs),
            left_only=sum(a['private_pass'] and not b['private_pass'] for a,b in pairs),
            right_only=sum(b['private_pass'] and not a['private_pass'] for a,b in pairs),
            both=sum(b['private_pass'] and a['private_pass'] for a,b in pairs),
            neither=sum(not b['private_pass'] and not a['private_pass'] for a,b in pairs),
            right_fewer_errors=sum(a['private_errors']>b['private_errors'] for a,b in pairs),
            left_fewer_errors=sum(a['private_errors']<b['private_errors'] for a,b in pairs))
    return out


def summarize_policies(rows):
    eligible = [r for r in rows if r.get('first')]
    res={}
    for rule in ('counts','strict','preservation'):
        picks=[(r,r['first'] if r['accept'][rule] else r['original']) for r in eligible]
        res[rule]=dict(n=len(picks), accepted=sum(r['accept'][rule] for r,_ in picks),
                       private_complete=sum(x['private_pass'] for _,x in picks),
                       private_errors=sum(x['private_errors'] for _,x in picks),
                       accepted_new_private_failure=sum(r['accept'][rule] and bool(r['first']['old_private_lost']) for r,_ in picks))
    discordant=[r for r in eligible if r['accept']['counts']!=r['accept']['preservation']]
    res['changed_decisions']=dict(n=len(discordant), proposals=[r['id'] for r in discordant],
        proposal_private_net_better=sum(r['first']['private_errors']<r['original']['private_errors'] for r in discordant),
        proposal_private_net_worse=sum(r['first']['private_errors']>r['original']['private_errors'] for r in discordant),
        proposal_private_net_equal=sum(r['first']['private_errors']==r['original']['private_errors'] for r in discordant),
        proposal_previously_passing_private_lost=sum(bool(r['first']['old_private_lost']) for r in discordant))
    return res


def timing():
    groups=defaultdict(list)
    allocs=list((OUT/'allocations').glob('*.json'))
    for path in allocs:
        f=read(path)
        for item in f['schedule']:
            ep=OUT/'actors/episodes'/(item['id']+'.json')
            if ep.exists():
                rec=read(ep)
                groups[f['stage']].append(rec)
                if 'arm' in item:
                    groups[f['stage']+'/'+item['arm']].append(rec)
                groups['all'].append(rec)
    out={}
    for group,rs in groups.items():
        completed=[r for r in rs if 'wall_seconds' in r]
        starts=[datetime.fromisoformat(r['utc']) for r in rs]
        ends=[datetime.fromisoformat(r['finished_utc']) for r in completed]
        out[group]=dict(admitted=len(rs),answered=sum(r['status']=='answered' for r in rs),
            metered=sum(bool(r.get('usage')) for r in rs),tokens={k:sum(r['usage'][k] for r in rs if r.get('usage'))
            for k in ('inputTokens','cachedInputTokens','outputTokens','reasoningOutputTokens','totalTokens')},
            missing_usage=[r['id'] for r in rs if not r.get('usage')], distinct_threads=len({r['thread'] for r in rs if 'thread' in r}),
            sum_seconds=round(sum(r['wall_seconds'] for r in completed),3),
            sum_generation_seconds=round(sum(r.get('seconds',0) for r in completed),3),
            median_seconds=round(median(r['wall_seconds'] for r in completed),3) if completed else None,
            span_seconds=round((max(ends)-min(starts)).total_seconds(),3) if ends else None)
    return out


def analyze(stage):
    cs,refs,mem=cases(),read(OUT/'references.json.gz'),read(OUT/'memories.json')
    if stage=='final':
        pat=OUT/'panel-pooled.json.gz'
        records=read(pat if pat.exists() else OUT/'panel-first.json.gz')['rows']
    else:
        records=read(OUT/'panel-control.json.gz')
    sched=read(OUT/'allocations'/(stage+'.json'))['schedule']
    finals={(s['first'],s['arm']):s['id'] for s in sched}
    all_rows=[]
    for ident,rec in records.items():
        slug=rec['slug']
        c,r,m=cs[slug],refs[slug],mem[slug]['id']
        sl=r['splits']
        private=set(sl['private'])|set(sl['challenge'])
        historical=set(r['historical_errors'])
        source,kind=source_of(rec['stage'],ident,c)
        first=candidate_score(c,r,m,source)
        row=dict(id=ident,slug=slug,stage=rec['stage'],available=source is not None,
                 original=score(historical,sl,m),first=first,observed_regression=bool(rec.get('lost')),
                 lost=rec.get('lost',[]),gained=rec.get('gained',[]))
        all_rows.append(row)
        if first is None:
            continue
        orig_lost=sorted((set(first['bad'])-historical)&private)
        first['old_private_lost']=orig_lost
        row['accept']=decisions(set(rec['new']),set(rec['old']),rec['memory_ok'])
        row['equal_panel_count_trade']=len(rec['new'])==len(rec['old']) and bool(rec['lost'])
        row['clean_visible']=rec['memory_ok'] and len(rec['new'])==0
        for arm in ARMS:
            final_id=finals[ident,arm]
            src,action=get_answer(final_id,source,c['starter'])
            obj=candidate_score(c,r,m,src)
            row[arm]=obj
            if obj:
                obj.update(action=action,private_lost=sorted(private&(set(obj['bad'])-set(first['bad']))),
                           private_fixed=sorted(private&(set(first['bad'])-set(obj['bad']))))
                if rec['lost']:
                    # Witness selection matches the identities actually printed in the sealed packet.
                    packet=(OUT/'allocations'/stage/(finals[ident,'changed-inputs']+'.txt')).read_text(encoding='utf8')
                    shown=[p for p in rec['lost'] if f'\nNewly failing input {p}. Input:' in packet]
                    if len(shown)!=min(4,len(rec['lost'])):
                        raise ValueError('Incomplete witness identity mapping')
                    obj['shown_remaining']=len(set(shown)&set(obj['bad']))
    save(OUT/(stage+'-grades.json.gz'),all_rows)
    return all_rows


def rollup(rows):
    pooled=[r for r in rows if r.get('first')]
    groups={'all':rows,'exposed':[r for r in pooled if r['observed_regression']],
            'no_new_failure':[r for r in pooled if not r['observed_regression']],
            'clean_visible':[r for r in pooled if r['clean_visible']],
            'visible_remaining_no_loss':[r for r in pooled if not r['clean_visible'] and not r['observed_regression']],
            'initial_private_complete':[r for r in pooled if r['first']['private_pass']]}
    for field in ('source_sha256','behavior_sha256'):
        picks={}
        for r in sorted(pooled,key=lambda r:rank('representative',r['id'])):
            picks.setdefault((r['slug'],r['first'][field]),r)
        groups[field]=list(picks.values())
        groups[field+'_exposed']=[r for r in picks.values() if r['observed_regression']]
    for s in {r['stage'] for r in rows}:
        groups['wave/'+s]=[r for r in rows if r['stage']==s]
    for slug in {r['slug'] for r in rows}:
        groups['review/'+slug]=[r for r in rows if r['slug']==slug]
        groups['exposed/'+slug]=[r for r in pooled if r['slug']==slug and r['observed_regression']]
    return dict(groups={k:summarize(v) for k,v in sorted(groups.items())},
                policies=summarize_policies(rows),unique_rows={k:[r['id'] for r in groups[k]] for k in
                ('source_sha256','behavior_sha256')},ungraded=[r['id'] for r in rows if not r.get('first')])


if __name__=='__main__':
    result={'natural':rollup(analyze('final')),'cost':timing()}
    if (OUT/'allocations/control.json').exists():
        result['control']=rollup(analyze('control'))
    save(OUT/'results.json',result)
    print('natural/control',[(k,v['groups']['all']['n']) for k,v in result.items() if k!='cost'])

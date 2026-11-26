"""Post-evaluation replay of sending another editor only when an observed input still fails."""
from .common import ARMS, OUT, read, save


def route():
    rows=read(OUT/'final-grades.json.gz')
    refs=read(OUT/'references.json.gz')
    result={}
    for arm in ARMS:
        both=[r for r in rows if r.get('first')]
        final={}
        for row in both:
            split=refs[row['slug']]['splits']
            final[row['id']]=row.get(arm) or dict(private_pass=False,private_errors=len(split['private'])+len(split['challenge']))
        clean=[r for r in both if r['clean_visible']]
        retained=[r for r in both if not r['clean_visible']]
        episodes=[read(OUT/'actors/episodes'/(r['id']+'-'+arm+'.json')) for r in clean]
        grades=[r['first'] for r in clean]+[final[r['id']] for r in retained]
        result[arm]=dict(pairs=len(both), skip=len(clean), calls_retained=len(retained),
            all_final_complete=sum(v['private_pass'] for v in final.values()),
            selective_complete=sum(v['private_pass'] for v in grades),
            all_final_errors=sum(v['private_errors'] for v in final.values()),
            selective_errors=sum(v['private_errors'] for v in grades),
            fixes_forgone=sum(not r['first']['private_pass'] and final[r['id']]['private_pass'] for r in clean),
            regressions_avoided=sum(r['first']['private_pass'] and not final[r['id']]['private_pass'] for r in clean),
            observed_skipped_tokens=sum(e['usage']['totalTokens'] for e in episodes if e.get('usage')),
            observed_skipped_editor_seconds=round(sum(e.get('wall_seconds',0) for e in episodes),3))
    save(OUT/'routing.json',result)
    print(result)


if __name__=='__main__':
    route()

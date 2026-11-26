"""Actually run the single selected post-edit check on each main final submission."""
from collections import Counter
from statistics import median
from time import perf_counter
from . import corrected
from .common import OUT,cases,literal,read,save
from .design import source_of
from .referee import get_answer


def main():
    cs,refs=cases(),read(OUT/'references.json.gz')
    pn=read(OUT/'panel-pooled.json.gz')['rows']
    selected=read(OUT/'one-check.json.gz')['final']
    timings=[]
    rejected=Counter()
    projects=Counter()
    evidence=[]
    start=perf_counter()
    for arm,group in selected.items():
        for row in group['rows']:
            ident,k=row['id'],row['selected']
            slug=pn[ident]['slug']
            c=cs[slug]
            base,_=source_of(pn[ident]['stage'],ident,c)
            src,_=get_answer(ident+'-'+arm,base,c['starter'])
            assert src is not None and k is not None
            res=corrected.observations(c,src,{k},refresh=True)
            value=res.get('values',{}).get(k)
            block=value is None or literal(value)!=literal(refs[slug]['reference'][k])
            assert block==row['blocked']
            timings.append(res['seconds'])
            if block:
                reason=res.get('error') or literal(value)
                rejected[reason]+=1
                projects[slug]+=1
            evidence.append(dict(final=ident+'-'+arm,input=k,blocked=block,seconds=res['seconds']))
    result=dict(calls=len(timings),blocked_by_project=dict(projects),reason_counts=dict(rejected),rows=evidence,
                elapsed_seconds=round(perf_counter()-start,4),median_worker_seconds=round(median(timings),4))
    save(OUT/'smoke-timing.json',result)
    print({k:v for k,v in result.items() if k!='rows'})


if __name__=='__main__':
    main()

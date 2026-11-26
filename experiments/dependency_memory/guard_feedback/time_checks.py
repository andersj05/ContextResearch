"""Measure replaying visible checks once per distinct source and the comparison of saved verdicts."""
from statistics import median
from time import perf_counter
from . import amended
from .common import OUT, cases, literal, read, save, sha
from .design import source_of


def measure():
    cs=cases()
    r=read(OUT/'references.json.gz')
    m=read(OUT/'memories.json')
    path=OUT/'panel-pooled.json.gz'
    pn=read(path if path.exists() else OUT/'panel-first.json.gz')['rows']
    unique={}
    for slug,c in cs.items():
        unique[slug,sha(c['starter'].encode())]=c['starter']
    for key,v in pn.items():
        slug=v['slug']
        c=cs[slug]
        src,_=source_of(v['stage'],key,c)
        if src is not None:
            unique.setdefault((slug,sha(src.encode())),src)
    vectors={}
    n=0
    times=[]
    started=perf_counter()
    for (slug,digest),src in sorted(unique.items()):
        c=cs[slug]
        panel=r[slug]['splits']['panel']
        ids=set(panel)|{m[slug]['id']}
        h=amended.observations(c,src,ids,refresh=True)
        n+=len(ids)
        times.append(h['seconds'])
        if 'error' in h:
            raise ValueError(h['error'])
        vectors[slug,digest]=[literal(h['values'][k])==literal(r[slug]['reference'][k]) for k in panel]
    seconds=perf_counter()-started
    panels=[]
    for v in pn.values():
        if 'source_sha256' not in v:
            continue
        slug=v['slug']
        a=vectors[slug,sha(cs[slug]['starter'].encode())]
        b=vectors[slug,v['source_sha256']]
        panels.append((a,b))
    def aggregate(a,b):
        return len(a)-sum(a),len(b)-sum(b)
    def transitions(a,b):
        return ([i for i,(x,y) in enumerate(zip(a,b)) if x and not y],
                [i for i,(x,y) in enumerate(zip(a,b)) if not x and y])
    overhead={}
    for func in (aggregate,transitions):
        repeats=[]
        for _ in range(5):
            start=perf_counter()
            for rep in range(200):
                for a,b in panels:
                    func(a,b)
            repeats.append((perf_counter()-start)/200)
        overhead[func.__name__]=median(repeats)
    result=dict(review_source_pairs=len(unique),input_executions=n,wall_seconds=round(seconds,4),
                summed_worker_seconds=round(sum(times),4),median_worker_seconds=round(median(times),4),
                panels=len(panels),replay_seconds=overhead,method='sequential isolated worker per distinct review/source; excludes authoring tests')
    save(OUT/'check-timing.json',result)
    print(result)


if __name__=='__main__':
    measure()

"""Independently verify whether a selected smoke failure precedes the target call."""
from collections import Counter
from . import corrected
from .common import OUT,cases,read,save
from .design import source_of
from .referee import get_answer


def main():
    cs=cases()
    p=read(OUT/'panel-pooled.json.gz')['rows']
    schedule={r['id']:r for r in read(OUT/'allocations/final.json')['schedule']}
    rows=[]
    for item in read(OUT/'smoke-timing.json')['rows']:
        r=schedule[item['final']]
        key=r['first']
        c=cs[r['slug']]
        base,_=source_of(p[key]['stage'],key,c)
        src,_=get_answer(r['id'],base,c['starter'])
        spec=dict(slug=c['slug']+'-load',adapter='def observe(module,args): return True',
                  probes=[dict(id='module-loaded',args=None)])
        result=corrected.observations(spec,src)
        loaded=result.get('values',{}).get('module-loaded')=={'return':True}
        rows.append(dict(id=r['id'],module_loaded=loaded,smoke_blocked=item['blocked'],
                         reason=result.get('error') or result.get('values',{}).get('module-loaded')))
    data=dict(rows=rows,compared=len(rows),load_failed=sum(not r['module_loaded'] for r in rows),
              load_and_smoke_disagreed=sum((not r['module_loaded'])!=r['smoke_blocked'] for r in rows))
    save(OUT/'import-check.json.gz',data)
    print({k:v for k,v in data.items() if k!='rows'})


if __name__=='__main__':
    main()

"""Execute every distinct graded patch again and compare its exact failing input IDs."""
from collections import Counter
from time import perf_counter
from . import corrected
from .common import ARMS,OUT,cases,literal,read,save,sha
from .design import source_of
from .referee import get_answer


def replay():
    cs,refs=cases(),read(OUT/'references.json.gz')
    natural=read(OUT/'panel-pooled.json.gz')['rows']
    units=[]
    for stage in ('final','control'):
        for row in read(OUT/(stage+'-grades.json.gz')):
            if row.get('first') is None:
                continue
            c=cs[row['slug']]
            key=row['id']
            src,_=source_of(row['stage'],key,c)
            units.append((stage+'/proposal',key,c,src,row['first']))
            for arm in ARMS:
                code,_=get_answer(key+'-'+arm,src,c['starter'])
                units.append((stage+'/editor',key+'-'+arm,c,code,row[arm]))
    c=cs['tabulate-319']
    for row in read(OUT/'replication-results.json')['rows']:
        key=row['id']
        src,_=get_answer(key,c['starter'],c['starter'])
        units.append(('replacement/proposal',key,c,src,row['first']))
        for arm in ARMS:
            code,_=get_answer(key+'-'+arm,src,c['starter'])
            units.append(('replacement/editor',key+'-'+arm,c,code,row[arm]))
    for row in read(OUT/'persistent-grades.json.gz'):
        c=cs[row['slug']]
        key=row['first']
        src,_=source_of(natural[key]['stage'],key,c)
        code,_=get_answer(row['id'],src,c['starter'])
        units.append(('persistent/editor',row['id'],c,code,row['grade']))
    cached={}
    n=0
    start=perf_counter()
    by_stage=Counter()
    for stage,ident,c,source,grade in units:
        if grade is None:
            assert source is None
            continue
        key=c['slug'],sha(source.encode())
        assert key[1]==grade['source_sha256']
        if key not in cached:
            run=corrected.observations(c,source,refresh=True)
            values=run.get('values',{})
            expected=refs[c['slug']]['reference']
            bad=sorted(k for k,v in expected.items() if k not in values or literal(values[k])!=literal(v))
            fingerprint=sha(literal(values if values else {'checker_error':run.get('error')}).encode())
            cached[key]=(bad,fingerprint)
            n+=len(expected)
        bad,fingerprint=cached[key]
        assert bad==grade['bad'] and fingerprint==grade['behavior_sha256'],ident
        by_stage[stage]+=1
    result=dict(graded_instances=sum(by_stage.values()),by_stage=dict(by_stage),distinct_review_sources=len(cached),
                input_slots_checked=n,all_behavior_fingerprints_and_failing_ids_match=True,
                elapsed_seconds=round(perf_counter()-start,3))
    save(OUT/'full-score-replay.json',result)
    print(result)


if __name__=='__main__':
    replay()

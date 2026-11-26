"""Keep every assigned final editor in the denominator, including extraction failures."""
from .common import ARMS,OUT,read,save
from .referee import get_answer
from .common import cases
from .design import source_of


def calculate():
    all_results={}
    cs=cases()
    for stage in ('final','control'):
        gradepath=OUT/(stage+'-grades.json.gz')
        if not gradepath.exists():
            continue
        rows=[r for r in read(gradepath) if r['first']]
        schedule=read(OUT/'allocations'/(stage+'.json'))['schedule']
        assert len(schedule)==len(rows)*3
        groups={'all':rows,'exposed':[r for r in rows if r['observed_regression']],
                'unexposed':[r for r in rows if not r['observed_regression']]}
        stats={}
        for pop,subset in groups.items():
            sub={}
            for arm in ARMS:
                missing=[]
                for r in subset:
                    if r[arm] is None:
                        c=cs[r['slug']]
                        prop,_=source_of(r['stage'],r['id'],c)
                        _,kind=get_answer(r['id']+'-'+arm,prop,c['starter'])
                        missing.append(dict(id=r['id'],reason=kind))
                sub[arm]=dict(assigned=len(subset),missing=missing,
                    private_pass=sum(bool(r[arm] and r[arm]['private_pass']) for r in subset),
                    keep_on_invalid=sum((r[arm] if r[arm] is not None else r['first'])['private_pass'] for r in subset))
            for lft,rgt in ((ARMS[0],ARMS[2]),(ARMS[1],ARMS[2])):
                pairs=[(bool(r[lft] and r[lft]['private_pass']),bool(r[rgt] and r[rgt]['private_pass'])) for r in subset]
                sub[lft+'_vs_'+rgt]=dict(left_only=pairs.count((True,False)),right_only=pairs.count((False,True)),
                                        both=pairs.count((True,True)),neither=pairs.count((False,False)))
            stats[pop]=sub
        all_results[stage]=stats
    save(OUT/'assigned-outcomes.json',all_results)
    print({k:{a:(r['assigned'],r['private_pass'],len(r['missing'])) for a,r in v['all'].items() if a in ARMS}
           for k,v in all_results.items()})


if __name__=='__main__':
    calculate()

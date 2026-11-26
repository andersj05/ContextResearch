"""Exact finite replay of one retained passing input as a post-edit acceptance check."""
from fractions import Fraction
from .common import ARMS,OUT,rank,read,save


def replay(stage):
    rows=[r for r in read(OUT/(stage+'-grades.json.gz')) if r['first']]
    refs=read(OUT/'references.json.gz')
    out={}
    for arm in ARMS:
        records=[]
        for r in rows:
            c=refs[r['slug']]
            first=r['first']
            final=r.get(arm)
            if final is None:
                final=dict(private_pass=False,private_errors=len(c['splits']['private'])+len(c['splits']['challenge']),bad=list(c['reference']))
            retained=set(c['splits']['panel'])-set(c['historical_errors'])-set(first['bad'])
            lost=retained&set(final['bad'])
            prob=Fraction(len(lost),len(retained)) if retained else Fraction(0)
            chosen=min(retained,key=lambda k:rank('one-retained/'+r['slug'],k)) if retained else None
            blocked=chosen in lost
            keep=first if blocked else final
            records.append(dict(id=r['id'],eligible=len(retained),failing=len(lost),selected=chosen,
                blocked=blocked,complete=keep['private_pass'],errors=keep['private_errors'],
                expected_complete=str(prob*first['private_pass']+(1-prob)*final['private_pass']),
                expected_errors=str(prob*first['private_errors']+(1-prob)*final['private_errors']),
                all_choices_detect=bool(retained) and retained==lost))
        out[arm]=dict(n=len(records),rows=records,complete=sum(r['complete'] for r in records),
            errors=sum(r['errors'] for r in records),expected_complete=str(sum(Fraction(r['expected_complete']) for r in records)),
            expected_errors=str(sum(Fraction(r['expected_errors']) for r in records)),every_choice_flags=sum(r['all_choices_detect'] for r in records))
    return out


if __name__=='__main__':
    data={k:replay(k) for k in ('final','control') if (OUT/(k+'-grades.json.gz')).exists()}
    save(OUT/'one-check.json.gz',data)
    print({k:{a:{kk:vv for kk,vv in v.items() if kk!='rows'} for a,v in arms.items()} for k,arms in data.items()})

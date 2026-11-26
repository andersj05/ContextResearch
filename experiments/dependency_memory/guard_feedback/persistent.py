"""Contrast a current persistent failure with aggregate change counts on eligible proposals."""
import argparse
from . import live
from .common import OUT, PACKAGE, cases, literal, rank, read, save, sealed
from .design import EDIT, feedback, source_of
from .analysis import candidate_score
from .referee import get_answer

live.BUDGETS['persistent']=480000


def prepare():
    cs,refs,mem=cases(),read(OUT/'references.json.gz'),read(OUT/'memories.json')
    path=OUT/'panel-pooled.json.gz'
    if not path.exists():
        path=OUT/'panel-first.json.gz'
    nat=read(path)['rows']
    chosen={}
    rows=[]
    for slug,c in cs.items():
        r,m=refs[slug],mem[slug]
        reps={}
        for ident,v in sorted(nat.items(),key=lambda it:rank('persistent-representative',it[0])):
            if v['slug']==slug and v.get('memory_ok') and not v['lost'] and (set(v['new']) & set(v['old'])):
                reps.setdefault(v['behavior_sha256'],ident)
        for ident in sorted(reps.values(),key=lambda k:rank('persistent-order',k))[:2]:
            v=nat[ident]
            p={x['id']:x for x in c['probes']}
            still=set(v['new']) & set(v['old'])
            k=min(still,key=lambda k:(p[k]['family']==p[m['id']]['family'],rank('persistent-example/'+slug,k)))
            src,_=source_of(v['stage'],ident,c)
            base=feedback(c,r,m,v,src,'change-counts')
            suffix='\n\nChoose the best final patch for this review. '+EDIT+'\n'
            assert base.endswith(suffix)
            addition=(f"\nStill-failing input {k}. Input: {literal(p[k]['args'])}\nExpected: {literal(r['reference'][k])}"
                      f"\nOriginal: {literal(r['starter'][k])}\nProposal: {literal(v['observations'][k])}")
            chosen[ident]=dict(slug=slug,shown=k,stage=v['stage'],eligible_patterns=len(reps))
            for rep in (1,2):
                for arm in ('totals','example'):
                    packet=base if arm=='totals' else base[:-len(suffix)]+addition+suffix
                    key=f'{ident}-follow{rep}-{arm}'
                    rows.append((key,dict(slug=slug,first=ident,arm=arm,rep=rep),packet))
    sealed(OUT/'persistent-selection.json',chosen)
    live.allocation('persistent',rows,[PACKAGE/'PERSISTENT.md',PACKAGE/'persistent.py',OUT/'persistent-selection.json',path])


def analyze():
    refs=read(OUT/'references.json.gz')
    mem,cs=read(OUT/'memories.json'),cases()
    selected=read(OUT/'persistent-selection.json')
    out=[]
    for item in read(OUT/'allocations/persistent.json')['schedule']:
        key=item['first']
        v=selected[key]
        slug=v['slug']
        c=cs[slug]
        src,_=source_of(v['stage'],key,c)
        answer,action=get_answer(item['id'],src,c['starter'])
        grade=candidate_score(c,refs[slug],mem[slug]['id'],answer)
        out.append(dict(**item,action=action,grade=grade,shown_fixed=v['shown'] not in grade['bad'] if grade else None))
    save(OUT/'persistent-grades.json.gz',out)
    print(len(out),'follow-up outcomes')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('prepare','run','grade'))
    stage=p.parse_args().stage
    if stage=='prepare':
        prepare()
    elif stage=='run':
        live.launch('persistent')
    else:
        analyze()

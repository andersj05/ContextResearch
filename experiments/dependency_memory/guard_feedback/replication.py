"""Fresh tabulate sensitivity for the memory changed by the compatibility regrade."""
import argparse
from . import amended, analysis, design, live
from .common import ARMS, OUT, PACKAGE, cases, literal, read, save, sealed, sha
from .referee import failed, get_answer

SLUG='tabulate-319'
live.BUDGETS.update(replacement=120000, **{'replacement-final':240000})


def prepare(stage):
    r=read(OUT/'references.json.gz')[SLUG]
    m=read(OUT/'amended-memory-audit.json')[SLUG]
    c=cases()[SLUG]
    files=[PACKAGE/'replication.py',PACKAGE/'REPLICATION.md',OUT/'amended-memory-audit.json',*design.FILES]
    if stage=='replacement':
        rows=[(f'{SLUG}-r{i}',dict(slug=SLUG),design.initial(c,m['text'])) for i in range(1,5)]
    else:
        rows=[]
        results={}
        for i in range(1,5):
            key=f'{SLUG}-r{i}'
            src,kind=get_answer(key,c['starter'],c['starter'])
            rec=dict(submission=kind)
            results[key]=rec
            if src is None:
                continue
            panel=r['splits']['panel']
            o=amended.observations(c,src,{m['id'],*panel})
            if 'error' in o:
                raise ValueError('Unsupported replication proposal: '+o['error'])
            obs=o['values']
            old=set(panel)&set(r['historical_errors'])
            new=failed(obs,{k:r['reference'][k] for k in panel})
            rec.update(old=sorted(old),new=sorted(new),lost=sorted(new-old),gained=sorted(old-new),
                       observations=obs,memory_ok=literal(obs[m['id']])==literal(m['expected']),source_sha256=sha(src.encode()))
            for arm in ARMS:
                rows.append((key+'-'+arm,dict(slug=SLUG,first=key,arm=arm),design.feedback(c,r,m,rec,src,arm)))
        path=OUT/'replication-panel.json.gz'
        sealed(path,results)
        files.append(path)
    live.allocation(stage,rows,files)


def grade():
    c=cases()[SLUG]
    r=read(OUT/'references.json.gz')[SLUG]
    m=read(OUT/'amended-memory-audit.json')[SLUG]
    rows=[]
    for k,v in read(OUT/'replication-panel.json.gz').items():
        src,_=get_answer(k,c['starter'],c['starter'])
        first=analysis.candidate_score(c,r,m['id'],src)
        row=dict(id=k,first=first,exposed=bool(v.get('lost')))
        rows.append(row)
        if src is not None:
            for arm in ARMS:
                ans,kind=get_answer(k+'-'+arm,src,c['starter'])
                w=analysis.candidate_score(c,r,m['id'],ans)
                if w:
                    w['action']=kind
                row[arm]=w
    save(OUT/'replication-results.json',dict(rows=rows,summary=analysis.summarize(rows)))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('act',choices=('prepare','run','prepare-final','run-final','grade'))
    act=p.parse_args().act
    amended.setup()
    if act=='grade':
        grade()
    elif act.startswith('prepare'):
        prepare('replacement-final' if act.endswith('-final') else 'replacement')
    else:
        live.launch('replacement-final' if act.endswith('-final') else 'replacement')

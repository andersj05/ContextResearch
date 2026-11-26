"""Replay every submitted patch on an independent copy and measure matched results."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import gzip
import json
import shutil
from statistics import median
from time import monotonic

from ..trace_repair.runtime import run
from .broker import effective, patch
from .capture import OUT, WORK, read, save
from .navigation import Repository
from .restart import DEST
from .wire import ARMS


def archive_intake():
    frame=read(WORK/'necessity/screen.json'); ledger=[]
    for row in frame:
        entry={k:row[k] for k in ('repo','pr','comment','path','state','created')}
        if row['state']=='inspect': entry.update(outside=row['outside'],before=row['before'],after=row['after'])
        ledger.append(entry)
    (OUT/'necessity-screen.json.gz').write_bytes(gzip.compress(json.dumps(ledger,separators=(',',':')).encode(),mtime=0))
    initial=[]
    for p in sorted((OUT/'episodes').glob('*.json')):
        receipt=read(p); tr=read(WORK/'exchange'/receipt['id']/'transport.json')
        initial.append(dict(id=receipt['id'],status=receipt['status'],error=receipt.get('error'),
                            seconds=receipt['final_seconds'],utc=receipt['utc'],thread=tr.get('thread'),
                            usage=(tr['turns'][-1]['usage'] if tr['turns'] else None),
                            turns=[{k:t[k] for k in ('round','turn','seconds','prompt_sha256')} for t in tr['turns']]))
    save(OUT/'first-launch-accounting.json',initial)


def classify(row,task,receipt,grade):
    paths=set(task['outside']); diff=set(task['diff']); looks=receipt['lookups']; submissions=receipt['submissions']
    found={p for l in looks for p in l['paths']}; opened={p for l in looks if l['op']=='read' for p in l['paths']}
    edited=set(submissions[-1]['paths']) if submissions else set()
    seed={p for l in looks if l['op']=='seed' for p in l['paths']}
    hits={p for l in looks if l['op']=='seed' or (l['op']=='search' and l.get('query')) for p in l['paths']}
    first=grade[0] if grade else {}; final=grade[-1] if grade else {}
    def passed(g,which): return bool(g.get('applied') and g['public']['status']=='pass' and g[which]['status']=='pass')
    return dict(**row,status=receipt['status'],total_seconds=receipt['final_seconds'],
                first_seconds=submissions[0]['submitted_seconds'] if submissions else None,
                first_checked_seconds=submissions[0]['checked_seconds'] if submissions else None,
                final_submitted_seconds=submissions[-1]['submitted_seconds'] if submissions else None,
                tokens=receipt['actions'][-1]['usage']['totalTokens'] if receipt['actions'] else None,
                model_seconds=sum(t['seconds'] for t in receipt['actions']),starter_seconds=receipt.get('starter_seconds'),
                rework=max(0,len(submissions)-1),first_checked=bool(submissions),
                public_first=bool(first and first['public']['status']=='pass' and first['applied']),
                public_final=bool(final and final['public']['status']=='pass' and final['applied']),
                wide_first=passed(first,'hidden'),wide_final=passed(final,'hidden'),
                reference_first=passed(first,'reference' if 'reference' in task else 'hidden'),
                reference_final=passed(final,'reference' if 'reference' in task else 'hidden'),
                target_available=bool(paths),outside_targets=sorted(paths),target_seen=sorted(paths&found),
                target_hit=sorted(paths&hits),target_read=sorted(paths&opened),target_edited=sorted(paths&edited),
                seed_target=sorted(paths&seed),any_outside_seen=bool(found-diff),any_outside_read=bool(opened-diff),
                any_outside_edited=bool(edited-diff),lookups=len(looks),model_turns=len(receipt['actions']))


def score(row,task):
    receipt=read(DEST/'episodes'/(row['id']+'.json')); base=WORK/'trees'/task['before']; root=WORK/'judge'/row['id']
    shutil.copytree(base,root,dirs_exist_ok=True)
    repo=Repository(root); grades=[]; touched=set()
    for proposal in receipt['submissions']:
        applied,message=patch(repo,proposal['edits'])
        assert (applied,message)==(proposal['applied'],proposal['feedback'])
        if applied: touched.update(e['path'] for e in proposal['edits'])
        assert effective(repo,base,touched)==proposal['paths']
        grade={k:run(task,root,'example',check=task[k],timeout=20) for k in ('public','hidden','reference') if k in task}
        assert grade['public']['status']==proposal['public']['status']
        grade['applied']=applied; grades.append(grade)
    return row['id'],grades,classify(row,task,receipt,grades)


def summaries(rows):
    out={}
    for arm in ARMS:
        group=[r for r in rows if r['arm']==arm]
        metrics={k:sum(bool(r[k]) for r in group) for k in ['first_checked','public_first','public_final','wide_first','wide_final',
                 'reference_first','reference_final','rework','target_available','target_seen','target_hit','target_read','target_edited',
                 'seed_target','any_outside_seen','any_outside_read','any_outside_edited']}
        metrics.update(assigned=len(group),status=dict(Counter(r['status'] for r in group)),lookups=sum(r['lookups'] for r in group),
                       turns=sum(r['model_turns'] for r in group))
        for key in ('total_seconds','first_seconds','first_checked_seconds','final_submitted_seconds','model_seconds','starter_seconds','tokens'):
            vals=[r[key] for r in group if r[key] is not None]
            metrics[key]=dict(n=len(vals),sum=sum(vals),median=median(vals) if vals else None)
        out[arm]=metrics
    return out


def main():
    start=monotonic(); archive_intake(); cases=read(OUT/'cases.json'); f=read(DEST/'freeze.json')
    schedule=[r for g in f['blocks'].values() for r in g]
    with ThreadPoolExecutor(3) as pool: results=list(pool.map(lambda r:score(r,cases[r['case']]),schedule))
    save(DEST/'grades.json',{name:g for name,g,_ in results})
    rows=[r for _,_,r in results]; metrics=summaries(rows)
    paired={}
    table={(r['case'],r['rep'],r['arm']):r for r in rows}
    for arm in ('function','test'):
        vals=[]
        for case in cases:
            for rep in (1,2):
                a,b=table[case,rep,arm],table[case,rep,'ordinary']
                vals.append(dict(case=case,rep=rep,seconds=a['total_seconds']-b['total_seconds'],
                                 wide_final=int(a['wide_final'])-int(b['wide_final']),reference_final=int(a['reference_final'])-int(b['reference_final']),
                                 target_seen=int(bool(a['target_seen']))-int(bool(b['target_seen'])),rework=a['rework']-b['rework']))
        paired[arm]=vals
    receipts=[read(DEST/'episodes'/(r['id']+'.json')) for r in rows]
    starts=[datetime.fromisoformat(r['utc']).timestamp() for r in receipts]
    wall=max(s+r['final_seconds'] for s,r in zip(starts,receipts))-min(starts)
    save(DEST/'summary.json',dict(rows=rows,arms=metrics,paired=paired,editor_wave_elapsed_seconds=wall,
                                 offline_evaluation_seconds=monotonic()-start))
    print(json.dumps({a:{k:x[k] for k in ('assigned','wide_first','wide_final','rework','target_hit','target_read','total_seconds','tokens')} for a,x in metrics.items()},indent=2))


if __name__=='__main__': main()

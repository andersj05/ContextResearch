"""Grade the signal and the remaining behaviors on the original historical or exercise runtime."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
from textwrap import dedent
from ..review_examples.restore import evaluate
from ..review_transfer.design import submission
from .accounting import timing
from .actor_grade import grade
from .common import OUT,WORK,read,save
from .track import inspect_source
from .witness import EARLY,initial_review


def one(row,info):
    case=info['task'];selected=info['selected']
    answer=read(OUT/'witness/episodes'/(row['id']+'.json'))['answer']
    if info['group']=='exercise':
        task=next(r for r in read(OUT/'actor-freeze.json')['frame'] if r['slug']==case)
        g=grade(case,answer,task['public'])
        if g.get('status')!='graded':return dict(status=g.get('status'),reason=g.get('reason'))
        bad=[m for m,r in g['methods'].items() if r['status']!='pass']
        return dict(status='graded',public=g['official_public'],witness=selected not in bad,
                    full=not bad,other_failures=[m for m in bad if m!=selected])
    ident=row['proposal']
    _,incumbent=initial_review(case,ident,ident.rsplit('-',1)[1])
    try:
        method=submission(case,answer,incumbent)
        inspect_source(dedent(method))
    except (ValueError,SyntaxError,TypeError):
        return dict(status='invalid',full=False,witness=None)
    start=read(EARLY/'formatting-sources.json')[case]['pins']['start']['commit']
    result=evaluate(case,dict(method=method,start=start))
    mismatches=result['mismatch_indices']
    other=[('primary',i) for i in mismatches['primary'] if i!=selected]+[('extension',i) for i in mismatches['extension']]
    return dict(status='graded',public=result['public'],witness=selected not in mismatches['primary'],
        full=result['public'] and not mismatches['primary'] and not mismatches['extension'],
        other_failures=other,module_sha256=result['module_sha256'],mismatches=mismatches)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--one');arg=parser.parse_args()
    f=read(OUT/'witness-freeze.json')
    if arg.one:
        row=next(r for r in f['schedule'] if r['id']==arg.one)
        save(WORK/'witness-grades'/(arg.one+'.json'),one(row,f['candidates'][row['proposal']]))
        return
    def worker(row):
        path=WORK/'witness-grades'/(row['id']+'.json')
        ep=OUT/'witness/episodes'/(row['id']+'.json')
        if not ep.is_file() or read(ep).get('status')!='answered':return dict(status='unavailable')
        if not path.is_file():
            try:proc=subprocess.run([sys.executable,'-m',__package__+'.witness_grade','--one',row['id']],capture_output=True,timeout=300)
            except subprocess.TimeoutExpired:return dict(status='timeout')
            if proc.returncode:
                return dict(status='worker unavailable',reason=proc.stderr.decode(errors='replace')[-350:])
        return read(path)
    with ThreadPoolExecutor(max_workers=3) as pool:
        grades={r['id']:g for r,g in zip(f['schedule'],pool.map(worker,f['schedule']))}
    summary={}
    for arm in ('notice','witness'):
        rows=[r for r in f['schedule'] if r['arm']==arm]
        summary[arm]=dict(assigned=len(rows),graded=sum(grades[r['id']]['status']=='graded' for r in rows),
            signal_fixed=sum(grades[r['id']].get('witness') is True for r in rows),full=sum(grades[r['id']].get('full') is True for r in rows),
            by_task={task:dict(n=len(group),witness=sum(g.get('witness') is True for g in group),full=sum(g.get('full') is True for g in group))
                for task in sorted({v['task'] for v in f['candidates'].values()})
                if (group:=[grades[r['id']] for r in rows if f['candidates'][r['proposal']]['task']==task])},
            time=timing([read(ep) for r in rows if (ep:=OUT/'witness/episodes'/(r['id']+'.json')).is_file()]))
    save(OUT/'witness-results.json',dict(summary=summary,grades=grades,
        calibration=timing([read(OUT/'witness/episodes/calibration.json')])))
    print(summary)


if __name__=='__main__':
    main()

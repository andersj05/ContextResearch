"""Time the extra local checks on the actual eligible submissions, outside native editor processes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from statistics import median
import subprocess
import sys
from time import perf_counter
from .actor_grade import submitted
from .common import OUT,WORK,rank,read,save
from .track import Runtime, inspect_source


def one(row):
    slug=row['slug'];ident=row['id']
    answer=read(OUT/'actors/episodes'/(ident+'.json'))['answer']
    source=submitted(answer);inspect_source(source,generated=True)
    runtime=Runtime(read(WORK/'track'/slug/'spec.json'),source)
    original=read(OUT/'editors-grades.json.gz')[ident]['methods']
    methods=sorted({m for v in row['budget'].values() for key in ('source','history') for m in v[key]})
    timings={m:[] for m in methods}
    for i in range(3):
        for m in sorted(methods,key=lambda n:rank('check-time',ident+'/'+str(i)+'/'+n)):
            start=perf_counter();status,_=runtime.run(m);spent=perf_counter()-start
            if status!=original[m]['status']:
                return dict(status='unstable',method=m)
            timings[m].append(spent)
    costs={}
    for k,cell in row['budget'].items():
        costs[k]={key:sum(median(timings[m]) for m in cell[key][:cell[key+'_spent']]) for key in ('source','history')}
    return dict(status='timed',method_seconds=timings,budget_seconds=costs)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--one')
    args=parser.parse_args()
    rows=read(OUT/'next-check.json.gz')['all']['rows']
    if args.one:
        row=next(r for r in rows if r['id']==args.one)
        save(WORK/'check-times'/(args.one+'.json'),one(row));return
    def collect(row):
        path=WORK/'check-times'/(row['id']+'.json')
        if not path.exists():
            try:
                result=subprocess.run([sys.executable,'-m',__package__+'.check_time','--one',row['id']],capture_output=True,timeout=120)
                if result.returncode:return dict(status='worker unavailable')
            except subprocess.TimeoutExpired:return dict(status='timeout')
        return read(path)
    with ThreadPoolExecutor(max_workers=3) as pool:
        measured={r['id']:item for r,item in zip(rows,pool.map(collect,rows))}
    totals={k:{key:sum(v['budget_seconds'][k][key] for v in measured.values() if v['status']=='timed')
        for key in ('source','history')} for k in ('1','3')}
    save(OUT/'check-time.json.gz',dict(repeats=3,workers=3,observations=measured,totals=totals))
    print('timed',sum(r['status']=='timed' for r in measured.values()),'of',len(measured),totals)


if __name__=='__main__':
    main()

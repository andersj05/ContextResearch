"""Run the entire practice track; time-limit separate exercise processes and retain exclusions."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
from time import perf_counter
from .common import OUT,WORK,PACKAGE,read,save,sha
from .track import Observe,Runtime,prepare


def binding(slug):
    return sha((WORK/'track'/slug/'spec.json').read_bytes()+(PACKAGE/'track.py').read_bytes()+(PACKAGE/'track_run.py').read_bytes())


def worker(slug):
    spec=read(WORK/'track'/slug/'spec.json'); runtime=Runtime(spec)
    methods=[];start=perf_counter()
    for method in spec['methods']:
        status,detail=runtime.run(method)
        row=dict(method=method,baseline=status,detail=detail)
        if status=='pass':
            a,b=Observe(),Observe()
            observations=[runtime.run(method,o)[0] for o in (a,b)]
            if observations!=['pass','pass']:row['eligibility']='instrumented baseline differed'
            elif not a.record:row['eligibility']='no supported outer return'
            elif a.record!=b.record or a.replacements!=b.replacements:row['eligibility']='unstable return'
            else:
                row.update(eligibility='stable',record=a.record,mutants={})
                for op,change in a.replacements.items():
                    mutated=Observe(op);verdict,message=runtime.run(method,mutated)
                    if mutated.record!=a.record or mutated.replacements.get(op)!=change: verdict='unstable'
                    row['mutants'][op]=dict(change,upstream=verdict,detail=message)
        methods.append(row)
    save(WORK/'track'/slug/'observations.json.gz',dict(slug=slug,status='completed',binding=binding(slug),methods=methods,seconds=perf_counter()-start))


def run():
    rows=prepare(); selected=[r['slug'] for r in rows if r['status']=='prepared']
    def launch(slug):
        path=WORK/'track'/slug/'observations.json.gz'
        if path.exists():
            cached=read(path)
            if cached.get('binding')==binding(slug):return cached
        try:
            proc=subprocess.run([sys.executable,'-m',__package__+'.track_run','--one',slug],
                                capture_output=True,timeout=150)
            if proc.returncode==0 and path.exists():return read(path)
            return dict(slug=slug,status='worker error',detail=proc.stderr.decode(errors='replace')[-250:])
        except subprocess.TimeoutExpired:return dict(slug=slug,status='worker timeout')
    with ThreadPoolExecutor(max_workers=6) as pool:reports=list(pool.map(launch,selected))
    save(OUT/'track-observations.json.gz',reports)
    print('frame',Counter(r['status'] for r in rows),'workers',Counter(r['status'] for r in reports),
          'methods',sum(len(r.get('methods',[])) for r in reports),
          'test interventions',sum(len(t.get('mutants',{})) for r in reports for t in r.get('methods',[])))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--one')
    one=parser.parse_args().one
    if one:worker(one)
    else:run()

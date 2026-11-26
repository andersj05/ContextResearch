"""Grade a complete editor submission offline against the same reference calls and the full upstream suite."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import json
import re
import subprocess
import sys
from .common import OUT,WORK,read,save
from .track import Runtime,Observe,inspect_source

MODULES=set('abc array bisect calendar cmath collections copy dataclasses datetime decimal difflib enum fractions functools heapq itertools json keyword math numbers operator random re statistics string typing unicodedata warnings __future__'.split())


def normalized(value):
    if not isinstance(value,list):return value
    if value and value[0]=='dict':
        pairs=[[normalized(k),normalized(v)] for k,v in value[1]]
        return ['dict',sorted(pairs,key=lambda p:json.dumps(p[0],sort_keys=True))]
    return [normalized(v) for v in value]


def submitted(answer):
    text=answer.strip();m=re.fullmatch(r'```(?:python)?\s*\n(.*?)\n```',text,re.DOTALL)
    return m[1] if m else text


def grade(name,answer,public):
    spec=read(WORK/'track'/name/'spec.json');src=submitted(answer)
    try:
        tree=inspect_source(src,generated=True)
        for n in ast.walk(tree):
            if isinstance(n,(ast.Import,ast.ImportFrom)):
                mods=[v.name for v in n.names] if isinstance(n,ast.Import) else [n.module or '']
                if any(s.split('.')[0] not in MODULES for s in mods):raise ValueError('unavailable module')
        if not any(isinstance(n,(ast.FunctionDef,ast.ClassDef)) for n in tree.body):raise SyntaxError('missing implementation')
        runtime=Runtime(spec,src)
    except SyntaxError as e:return dict(status='invalid',reason=type(e).__name__,official_public=False,literal_public=False,heldout=False)
    except (ValueError,TypeError) as e:return dict(status='unknown',reason=str(e),official_public=None,literal_public=None,heldout=None)
    ref={r['method']:r for r in read(WORK/'track'/name/'observations.json.gz')['methods']}
    methods={}
    for name_ in spec['methods']:
        observer=Observe()
        status,detail=runtime.run(name_)
        r=dict(status=status)
        if status!='pass':r['detail']=detail
        if name_ in public:
            obs_status,_=runtime.run(name_,observer);base=ref[name_].get('record')
            if status==obs_status and observer.record and base and observer.record['call']==base['call']:
                r.update(actual=observer.record['returned'],ref=base['returned'],
                         literal=normalized(observer.record['returned'])==normalized(base['returned']))
            else:r['literal']=None
        methods[name_]=r
    def all_pass(names):
        statuses=[methods[n]['status'] for n in names]
        if any(s in ('fail','error') for s in statuses):return False
        return True if statuses and all(s=='pass' for s in statuses) else None
    official=all_pass(public);matches=[methods[n].get('literal') for n in public]
    literal=False if official is False or False in matches else True if official is True and None not in matches else None
    return dict(status='graded',official_public=official,literal_public=literal,
                heldout=all_pass([k for k in methods if k not in public]),methods=methods)


def grade_stage(stage):
    freeze=read(OUT/('actor-freeze.json' if stage=='editors' else 'repair-freeze.json'))
    folder=OUT/('actors' if stage=='editors' else 'repairs')/'episodes'
    rows=[r for r in freeze['schedule'] if r.get('route',True)]
    def one(r):
        response=folder/(r['id']+'.json')
        if not response.exists() or read(response).get('status')!='answered':return dict(status='unavailable')
        path=WORK/'grades'/stage/(r['id']+'.json')
        path.parent.mkdir(parents=True,exist_ok=True)
        if path.exists():return read(path)
        try:
            run=subprocess.run([sys.executable,'-m',__package__+'.actor_grade','--one',r['id'],'--stage',stage],
                capture_output=True,timeout=105)
            if run.returncode==0 and path.exists():return read(path)
            return dict(status='unavailable',reason='worker exit '+str(run.returncode))
        except subprocess.TimeoutExpired:return dict(status='unknown',reason='worker timeout')
    with ThreadPoolExecutor(max_workers=5) as pool:scores=list(pool.map(one,rows))
    results={r['id']:score for r,score in zip(rows,scores)}
    save(OUT/(stage+'-grades.json.gz'),results)
    print(stage,len(results),'all official and heldout',sum(v.get('official_public') is True and v.get('heldout') is True for v in scores))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--one');parser.add_argument('--stage',default='editors',choices=('editors','repairs'))
    args=parser.parse_args()
    if args.one:
        f=read(OUT/'actor-freeze.json');tasks={r['slug']:r for r in f['frame']}
        s=f if args.stage=='editors' else read(OUT/'repair-freeze.json')
        r=next(v for v in s['schedule'] if v['id']==args.one)
        folder='actors' if args.stage=='editors' else 'repairs'
        reply=read(OUT/folder/'episodes'/(args.one+'.json'))
        save(WORK/'grades'/args.stage/(args.one+'.json'),grade(r['slug'],reply['answer'],tasks[r['slug']]['public']))
    else:grade_stage(args.stage)

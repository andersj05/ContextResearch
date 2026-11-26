"""Freeze and dispatch matched feedback after a history-selected check detects a defect."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from ..handoff_reuse import model_session
from ..repair_feasibility import live
from ..review_transfer.design import submission
from ..trace_repair.transport import CLIENT
from .common import OUT,ROOT,WORK,PACKAGE,read,save,rank,sha
from .fresh import CAL

BASE='Repair the supplied Python method or module. Use only the text provided. Return the complete requested code as the JSON answer string. Tools are disabled.'
PROMPT='An additional regression check failed on this exact submission. Repair the implementation while preserving the behavior requested above.'
CAP=30000
LATER=OUT.parent/'review_examples_2026-11-25'
EARLY=OUT.parent/'review_transfer_2026-11-24'


def initial_review(case,ident,arm):
    old=read(EARLY/'formatting-methods.json')[case]['start']['method']
    src=submission(case,read(LATER/'episodes'/(ident+'.json'))['answer'],old)
    text=(LATER/'packets'/(case+'-'+arm+'.txt')).read_bytes().decode()
    assert text.count(old)==1
    return text.replace(old,src),src


def make():
    candidates={}
    packets={}
    plan=[]
    first=read(OUT/'editors-grades.json.gz')
    for row in read(OUT/'next-check.json.gz')['unique_source_within_task']['rows']:
        selection=row['budget']['1']
        if not selection['history_catch']:continue
        ident=row['id'];slug=row['slug'];name=selection['history'][0]
        spec=read(WORK/'track'/slug/'spec.json')
        node=next(m for c in ast.parse(spec['tests']).body if isinstance(c,ast.ClassDef)
                  for m in c.body if isinstance(m,ast.FunctionDef) and c.name+'.'+m.name==name)
        detail=ast.get_source_segment(spec['tests'],node)+'\nObserved on this submission:\n'+first[ident]['methods'][name]['detail']
        src=read(OUT/'actors/episodes'/(ident+'.json'))['answer']
        base=(OUT/'actor-packets'/(slug+'.txt')).read_text(encoding='utf8')+'\n\nCurrent submitted module:\n'+src
        candidates[ident]=dict(task=slug,group='exercise',selected=name,base=base,detail=detail,source_sha=sha(src.encode()))
    later=read(LATER/'editors.json')
    for case,studies in read(OUT/'review-replay.json')['results'].items():
        rows=studies['new_distinct_source']['budgets']['1']
        index=rows['chosen'][0]
        grade=later[case]
        args=grade['inputs']['primary'][index]
        expected=grade['runs'][grade['labels']['next']]['outputs']['primary'][index]
        if case=='click-2365':
            values,option,required,shown=args
            assert option
            call=f'kind = click.Choice({values!r})\noption = click.Option(["--item"], type=kind, required={required!r}, show_choices={shown!r})\nkind.get_metavar(option)'
        else:
            base,exp,evaluate=args
            call=f'latex(Pow({base!r}, {exp!r}, evaluate={evaluate!r}))'
        for r in rows['paired']:
            if not r['history']:continue
            ident=r['id'];arm=ident.rsplit('-',1)[1]
            base,src=initial_review(case,ident,arm)
            assert sha(src.encode())==grade['labels'][ident]
            actual=grade['runs'][grade['labels'][ident]]['outputs']['primary'][index]
            assert actual!=expected
            detail=f'Failing public call:\n{call}\nExpected string: {expected!r}\nObserved return: {actual!r}'
            candidates[ident]=dict(task=case,group='review',selected=index,base=base,detail=detail,source_sha=sha(src.encode()))
    for ident,c in candidates.items():
        base=c.pop('base');detail=c.pop('detail')
        for arm in ('notice','witness'):
            key=ident+'-'+arm
            raw=(base+'\n\n'+PROMPT+('\n\n'+detail if arm=='witness' else '')+'\n').encode()
            assert len(raw)<=CAP
            path=OUT/'witness-packets'/(key+'.txt');path.parent.mkdir(exist_ok=True);path.write_bytes(raw)
            packets[key]=dict(bytes=len(raw),sha256=sha(raw));plan.append(dict(id=key,proposal=ident,arm=arm))
    assert len(candidates)==7
    plan.sort(key=lambda r:rank('witness-order',r['id']))
    files=[PACKAGE/'WITNESS.md',PACKAGE/'witness.py',PACKAGE/'witness_grade.py',PACKAGE/'fresh.py',
           OUT/'review-replay.json',OUT/'next-check.json.gz',OUT/'editors-grades.json.gz',LATER/'editors.json',
           PACKAGE.parent/'repair_feasibility/live.py',PACKAGE.parent/'handoff_reuse/model_session.py']
    save(OUT/'witness-freeze.json',dict(candidates=candidates,schedule=plan,packets=packets,
        hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in files},global_instruction_sha=sha(BASE.encode()),
        budget=150000,wave=4,cap=CAP))
    print('Sealed',len(candidates),'incumbents',len(plan),'calls')


def dispatch(stage):
    f=read(OUT/'witness-freeze.json')
    rel=(OUT/'witness-freeze.json').relative_to(ROOT).as_posix()
    commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip()
    assert commit and json.loads(subprocess.check_output(['git','show',commit+':'+rel]))==f
    for p,h in f['hashes'].items():assert sha((ROOT/p).read_bytes())==h
    exe,info=model_session.client();assert info==CLIENT
    model_session.BASE=BASE;live.OUT=OUT/'witness';live.OUT.mkdir(exist_ok=True)
    if stage=='calibration':
        live.dispatch(exe,info,'calibration',CAL,commit);return
    cal=read(live.OUT/'episodes/calibration.json')
    assert cal['status']=='answered' and cal['usage'] and 'def triple(' in cal['answer']
    total=cal['usage']['totalTokens']
    with ThreadPoolExecutor(max_workers=f['wave']) as pool:
        for i in range(0,len(f['schedule']),f['wave']):
            if total>=f['budget']:break
            calls=[]
            for row in f['schedule'][i:i+f['wave']]:
                ident=row['id'];raw=(OUT/'witness-packets'/(ident+'.txt')).read_bytes()
                assert len(raw)<=f['cap'] and sha(raw)==f['packets'][ident]['sha256']
                calls.append(pool.submit(live.dispatch,exe,info,ident,raw.decode(),commit))
            done=[c.result() for c in calls]
            total+=sum(r['usage']['totalTokens'] for r in done if r.get('usage'))
            if sum(r['status']!='answered' or not r.get('usage') for r in done)>=2:break


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('freeze','calibration','editors'))
    stage=parser.parse_args().stage
    if stage=='freeze':make()
    else:dispatch(stage)

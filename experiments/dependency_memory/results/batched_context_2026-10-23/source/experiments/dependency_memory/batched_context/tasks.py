"""Reuse every original real-function case; change declared repair granularity."""
import ast
from copy import deepcopy
from itertools import permutations
import random

from . import planner
from ..literal_context import selector
from ..repository_context import tasks as original
from ..inspectable_repair import runner
from ..rollback_pilot.records import wire,strict_loads

BENCHMARK='experiments/dependency_memory/results/repository_context_2026-10-23'
SEED=2026102306
ARMS=('serial_full','batch_full','batch_slice')


def generate():
    m=runner.check_bundle(runner.ROOT/BENCHMARK,current=True);files={};jobs=[];orders=list(permutations(ARMS))
    for t in m['tasks']:files.setdefault(t['file'],[]).append(t)
    for file,members in sorted(files.items()):
        source=members[0]['reference_source'];engine=members[0]['engine'];by_root={t['root']:t for t in members}
        if any(t['reference_source']!=source or t['engine']!=engine for t in members):raise ValueError('Same-file benchmark source differs')
        groups=planner.plan(source,list(by_root))
        for roots in groups['groups']:
            selected=[deepcopy(by_root[r]) for r in roots];project=original.artifact(selected[0],reference=True)
            for t in selected:
                node=next(n for n in ast.parse(t['source']).body if isinstance(n,ast.FunctionDef) and n.name==t['root'])
                project=original.candidate(t,project,wire({'answer':ast.get_source_segment(t['source'],node),'explanation':'Trusted authored benchmark mutation, not a model result.'}))
            bad=original.rules(project);index=selector.index(bad);view=selector.select(index,bad,roots)
            number=len(jobs)+1
            jobs.append({'id':'batch-context-'+str(number).zfill(2),'file':file,'members':selected,'roots':roots,
                'source':bad,'reference_source':source,'engine':engine,'selection':view,'index':index,
                'planner':groups,'arm_order':list(orders[(number-1)%len(orders)])})
    random.Random(SEED).shuffle(jobs)
    if sum(len(j['members']) for j in jobs)!=32:raise ValueError('Benchmark member omitted')
    return jobs


def artifact(job,source=None,reference=False):
    return {'files':[{'path':'engine.py','text':job['engine']},{'path':'rules.py','text':source if source is not None else job['reference_source'] if reference else job['source']}]}


rules=original.rules


def public_tests(job,allowed):
    return [{**case,'id':m['root']+'-'+case['id']} for m in job['members'] if m['root'] in allowed for case in m['tests'][:6]]


def render(job,arm,allowed,step,current,public):
    initial=step==1 and rules(current)==job['source']
    request={'instruction':'Repair the allowed named Python3.11 functions according to all supplied contracts. Preserve working code and argument/default signatures; annotations may be omitted. Return JSON with answer and explanation. In answer put complete replacement def statements for one or more editable_names, no fences or other top-level code. No tools. Make one final submission.',
        'repository_file':job['file'],'all_requested_contracts':{m['root']:m['requirements'] for m in job['members']},
        'editable_names':allowed,'immutable_engine.py':job['engine'],
        'public_examples':[m['tests'][0] for m in job['members']],
        'source.py':job['selection']['text'] if arm=='batch_slice' and initial else rules(current)}
    if public is not None:
        request['instruction']+=' Retain valid partial repairs and fix the current artifact using the public counterexample.'
        request['public_feedback']={k:public.get(k) for k in ('status','disposition','check_id')}
        if public.get('disposition')=='test_failure':request['public_feedback'].update(input=public['input'],difference=original.first_difference(public['expected'],public['observed']))
        else:request['public_feedback']['detail']=str(public.get('detail','Invalid patch'))[:1024]
    return wire(request)


def candidate(job,current,text,allowed):
    obj=strict_loads(text)
    if type(obj) is not dict or set(obj)!={'answer','explanation'} or any(type(v) is not str for v in obj.values()):raise ValueError('Envelope')
    if not obj['answer'] or len(obj['answer'].encode())>24576:raise ValueError('Answer cap')
    nodes=ast.parse(obj['answer']).body;seen=set();proposed=current
    for node in nodes:
        if not isinstance(node,ast.FunctionDef) or node.name not in allowed or node.name in seen:raise ValueError('Allowed unique functions only')
        seen.add(node.name);member=next(m for m in job['members'] if m['root']==node.name)
        proposed=original.candidate(member,proposed,wire({'answer':ast.get_source_segment(obj['answer'],node),'explanation':obj['explanation']}))
    if not seen:raise ValueError('No patch')
    return proposed

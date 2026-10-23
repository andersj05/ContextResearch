"""Fresh executable six-feature libraries; authored defects, not natural LLM failures."""
import ast
from copy import deepcopy
import random
from textwrap import indent
import time

from . import selector
from ..rollback_patch_v9 import tasks as component
from ..rollback_patch_v10.tasks import _without_rules_import
from ..rollback_pilot.records import digest,wire,strict_loads

SEEDS={'calibration':2026102301,'confirmation':2026102302}
COUNTS={'calibration':4,'confirmation':32}
ARMS=('full','slice')


def unit(family,rng):
    policy=component._policy(family,rng.randrange(1,1000000))
    variant=rng.randrange(12);reference,base=component._programs(family,policy,variant)
    public=component._tests(family,policy,rng,False)
    private=component._tests(family,policy,rng,True,{component.sha(t['input']) for t in public})
    return {'family':family,'policy':policy,'requirements':component._requirements(family,policy),
        'reference':reference,'base':base,'public':public,'private':private,'variant':variant}


def library(units,focus,*,reference=False):
    chunks=[]
    for number,u in enumerate(units,1):
        name='feature_'+str(number).zfill(2)
        records=u['reference'] if reference or number not in focus else u['base']
        body=records['rules.py'].rstrip()+'\n\n'+_without_rules_import(records['engine.py']).rstrip()
        chunks.append('def _build_'+name+'():\n'+indent(body,'    ')+'\n    return solve\n')
        chunks.append('def '+name+'(data):\n    return _build_'+name+'()(data)\n')
    chunks.append('def dispatch(name, data):\n    return globals()[name](data)\n')
    return '\n\n'.join(chunks)+'\n'


def generate(phase):
    if phase not in SEEDS:raise ValueError('Frozen phase required')
    seed=SEEDS[phase];out=[]
    for family_index,family in enumerate(component.FAMILIES):
        for number in range(1,COUNTS[phase]+1):
            rng=random.Random(int(digest(wire([seed,family,number]))[:16],16))
            other=component.FAMILIES[(family_index+1+(number%3))%4]
            if other==family:other=component.FAMILIES[(family_index+1)%4]
            families=[family,other,*component.FAMILIES];rng.shuffle(families)
            units=[unit(f,rng) for f in families]
            focus=rng.sample(range(1,7),2)
            # Ensure the leading family really occurs among requested repairs.
            focus[0]=families.index(family)+1
            if focus[1]==focus[0]:focus[1]=next(i for i in range(1,7) if i!=focus[0] and families[i-1]!=family)
            focus=sorted(focus)
            source=library(units,focus);saved=selector.index(source)
            dynamic=number%4==0
            roots=['dispatch'] if dynamic else ['feature_'+str(i).zfill(2) for i in focus]
            selected=selector.select(saved,source,roots)
            names=['_build_feature_'+str(i).zfill(2) for i in focus]
            engine='from rules import dispatch\n\ndef solve(data):\n    return {name: dispatch(name, value) for name, value in data.items()}\n'
            tests=[]
            for private in (False,True):
                for j in range(18 if private else 6):
                    field='private' if private else 'public';inputs={};expected={}
                    for i,u in enumerate(units,1):
                        key='feature_'+str(i).zfill(2);case=u[field][j]
                        inputs[key]=deepcopy(case['input']);expected[key]=deepcopy(case['expected'])
                    tests.append({'id':('reserved-' if private else 'public-')+str(j+1).zfill(2),'input':inputs,'expected':expected})
            public=[]
            for test in tests[:2]:
                ids={'feature_'+str(i).zfill(2) for i in focus}
                public.append({'input':{k:v for k,v in test['input'].items() if k in ids},
                    'expected':{k:v for k,v in test['expected'].items() if k in ids}})
            t={'id':f'context-{phase}-{family}-{number:02d}','phase':phase,'family':family,
                'roots':roots,'focus':focus,'dynamic':dynamic,'source':source,'engine':engine,
                'index':saved,'selection':selected,'editable_names':names,
                'contracts':{'feature_'+str(i).zfill(2):{'family':units[i-1]['family'],'requirements':units[i-1]['requirements'],'policy':units[i-1]['policy']} for i in focus},
                'public_examples':public,'tests':tests,'reference_source':library(units,focus,reference=True),
                'oracle_components':[{'family':u['family'],'policy':u['policy']} for u in units],
                'arm_order':list(ARMS if (number//4+number%4+family_index)%2 else reversed(ARMS))}
            for arm in ARMS:
                if len(render(t,arm).encode('utf-8'))>32768:raise ValueError('Actual request exceeds audited transport limit')
            out.append(t)
    random.Random(seed).shuffle(out)
    return out


def render(t,arm):
    if arm not in ARMS:raise ValueError('Unknown context arm')
    return wire({'instruction':'Repair the two requested features in this Python3.11 library using their complete requirements and examples. Other features must remain unchanged. Return JSON with answer and explanation. In answer put only complete replacement Python def statements for one or both editable_names, with no fences or other top-level code. Keep each zero-argument _build factory signature and return a solve(data) callable. Imports and helpers can be defined inside each factory. Do not call tools. Make one final submission.',
        'requested_features':t['contracts'],'editable_names':t['editable_names'],
        'public_examples':t['public_examples'],'immutable_engine.py':t['engine'],
        'rules.py':t['source'] if arm=='full' else t['selection']['text']})


def candidate(t,text):
    value=strict_loads(text)
    if type(value) is not dict or set(value)!={'answer','explanation'} or any(type(v) is not str for v in value.values()):raise ValueError('Response schema')
    code=value['answer']
    if not code or len(code.encode('utf-8'))>24576:raise ValueError('Replacement size')
    tree=ast.parse(code);seen=set();replacements={}
    for node in tree.body:
        if not isinstance(node,ast.FunctionDef) or node.name not in t['editable_names'] or node.name in seen or node.decorator_list or node.args.args or node.args.posonlyargs or node.args.kwonlyargs or node.args.vararg or node.args.kwarg:
            raise ValueError('Only unique allowed zero-argument factories may be replaced')
        seen.add(node.name);replacements[node.name]='\n'.join(code.splitlines()[node.lineno-1:node.end_lineno])+'\n'
    if not replacements:raise ValueError('No patch')
    lines=t['source'].splitlines(keepends=True);original=ast.parse(t['source']);changes=[]
    for node in original.body:
        if isinstance(node,ast.FunctionDef) and node.name in replacements:changes.append((node.lineno-1,node.end_lineno,replacements[node.name]))
    for start,end,new in sorted(changes,reverse=True):lines[start:end]=[new]
    source=''.join(lines)
    return {'files':[{'path':'engine.py','text':t['engine']},{'path':'rules.py','text':source}]}


def baseline(t,reference=False):
    return {'files':[{'path':'engine.py','text':t['engine']},{'path':'rules.py','text':t['reference_source'] if reference else t['source']}]}

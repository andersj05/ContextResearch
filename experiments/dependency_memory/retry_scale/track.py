"""Prepare one-file exercise modules and execute upstream unittest methods in fresh namespaces."""
import ast
import base64
import copy
import functools
import json
import math
from pathlib import Path
import sys
from types import ModuleType
import unittest

from .common import WORK,OUT,read,save,sha

FORBIDDEN={'os','pathlib','subprocess','socket','shutil','requests','urllib','http','ftplib','ctypes',
           'multiprocessing','threading','shelve','pickle','sqlite3','tempfile','sys','importlib','builtins',
           'signal','resource','asyncio','webbrowser','mmap','pdb'}


def inspect_source(source, generated=False):
    tree=ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            mods=[n.name for n in node.names] if isinstance(node,ast.Import) else [node.module or '']
            if any(m.split('.')[0] in FORBIDDEN for m in mods): raise ValueError('external-state import')
        if isinstance(node,ast.Name) and node.id in {'open','exec','eval','compile','input','__import__','breakpoint'}:
            raise ValueError('external-state call')
        if generated and isinstance(node,ast.Attribute) and (node.attr.startswith('__') or node.attr in {'system','popen'}):
            raise ValueError('unsupported generated attribute')
    return tree


def prepare():
    data=read(OUT/'track-sources.json.gz'); files=data['files']; rows=[]
    def content(path):
        item=files[path]; b=base64.b64decode(item['b64'],validate=True)
        if sha(b)!=item['sha256']: raise ValueError('Source checksum differs')
        return b.decode('utf-8-sig')
    for slug in data['exercises']:
        root='exercises/practice/'+slug+'/'
        row={'slug':slug}
        try:
            conf=json.loads(content(root+'.meta/config.json'))['files']
            solution,=conf['solution']; test,=conf['test']; ref,=conf['example']
            if any('/' in p or not p.endswith('.py') for p in (solution,test)): raise ValueError('nonflat interface')
            name=Path(solution).stem
            original,starter,tests=(content(root+p) for p in (ref,solution,test))
            fixture=inspect_source(tests);inspect_source(original)
            public=[n.name for n in ast.parse(starter).body if isinstance(n,ast.FunctionDef) and not n.name.startswith('_')]
            if not public: raise ValueError('no module-level public function')
            methods=[f'{n.name}.{m.name}' for n in fixture.body if isinstance(n,ast.ClassDef) for m in n.body
                     if isinstance(m,ast.FunctionDef) and m.name.startswith('test')]
            if not methods: raise ValueError('no unittest methods')
            docs='\n\n'.join(content(root+p) for p in ('.docs/introduction.md','.docs/instructions.md','.docs/instructions.append.md') if root+p in files)
            helpers={}
            if root+'test_utils.py' in files:
                helper=content(root+'test_utils.py');inspect_source(helper)
                helpers['test_utils']=helper
            spec=dict(slug=slug,module=name,reference=original,starter=starter,tests=tests,docs=docs,
                      functions=public,methods=methods,helpers=helpers,paths=dict(ref=ref,test=test,solution=solution))
            save(WORK/'track'/slug/'spec.json',spec)
            row.update(status='prepared',methods=len(methods),functions=public)
        except (ValueError,KeyError,SyntaxError,UnicodeError) as e: row.update(status='excluded',reason=str(e))
        rows.append(row)
    save(OUT/'track-frame.json',dict(commit=data['commit'],rows=rows))
    return rows


def encode(x,depth=0):
    if depth>9: raise ValueError('depth')
    if x is None:return ['none']
    if type(x) in (bool,int,str):
        if isinstance(x,str) and len(x)>8000: raise ValueError('long string')
        return [type(x).__name__,x]
    if type(x) is float and math.isfinite(x):return ['float',x.hex()]
    if type(x) in (list,tuple,set,frozenset,dict) and len(x)<=256:
        if type(x) is dict: vals=[[encode(k,depth+1),encode(v,depth+1)] for k,v in x.items()]
        else:
            vals=[encode(v,depth+1) for v in x]
            if type(x) in (set,frozenset):vals.sort(key=lambda v:json.dumps(v,sort_keys=True))
        return [type(x).__name__,vals]
    raise ValueError('unsupported value')


def signature(value):
    buf=json.dumps(value,ensure_ascii=True,separators=(',',':')).encode()
    if len(buf)>48000:raise ValueError('observation too large')
    return sha(buf)


def mutations(value):
    if type(value) in (tuple,list) and value:
        return {'reverse':value[::-1],'rotate':value[1:]+value[:1],'drop':value[:-1],'repeat':value+value[-1:]}
    if type(value) is dict and value:
        return {'reverse_map':dict(reversed(list(value.items()))),'drop':dict(list(value.items())[:-1])}
    if type(value) is str:
        return {'case':value.swapcase(),'space':value+' ','drop':value[:-1]}
    if type(value) is float and math.isfinite(value):
        return {'ulp':math.nextafter(value,math.inf),'shift_float':value+max(1e-4,abs(value)*.1)}
    if type(value) is bool:return {'negate':not value}
    if type(value) is int:return {'increment':value+1}
    return {}


class Observe:
    def __init__(self,operation=None):
        self.operation=operation
        self.depth=0
        self.taken=False
        self.record=None
        self.replacements={}
    def wrap(self,func,name):
        @functools.wraps(func)
        def wrapped(*args,**kwargs):
            outer=self.depth==0 and not self.taken
            payload=None
            if outer:
                try: payload=[encode(args),encode(kwargs)]; signature(payload)
                except (TypeError,ValueError,OverflowError): pass
            self.depth+=1
            try: result=func(*args,**kwargs)
            finally:self.depth-=1
            if not outer:return result
            self.taken=True
            if payload is None:return result
            try:
                encoded=encode(result)
                self.record=dict(function=name,arguments=payload,returned=encoded,
                                 call=signature([name,payload]),output=signature(encoded))
                for op,v in mutations(result).items():
                    rep=encode(v)
                    if rep!=encoded:self.replacements[op]=dict(value=rep,output=signature(rep),literal_equal=type(v) is type(result) and v==result)
                if self.operation in self.replacements:return mutations(result)[self.operation]
            except (ValueError,OverflowError,TypeError): pass
            return result
        return wrapped


class Runtime:
    def __init__(self,spec,source=None):
        self.spec=spec
        source=spec['reference'] if source is None else source
        self.original=compile(source,'<exercise-source>','exec')
        self.tests=compile(spec['tests'],'<exercise-tests>','exec')
        self.helpers={k:compile(v,'<upstream-fixture>','exec') for k,v in spec.get('helpers',{}).items()}
    def run(self,method,observer=None):
        module_name=self.spec['module'];module=ModuleType(module_name);suite=ModuleType('retry_scale_fixture')
        before=sys.modules.get(module_name);previous_fixture=sys.modules.get(suite.__name__)
        previous_helpers={n:sys.modules.get(n) for n in self.helpers}
        try:
            sys.modules[module_name]=module;sys.modules[suite.__name__]=suite
            for n,code in self.helpers.items():
                helper=ModuleType(n);sys.modules[n]=helper;exec(code,helper.__dict__)
            exec(self.original,module.__dict__)
            if observer:
                for n in self.spec['functions']:
                    f=getattr(module,n,None)
                    if callable(f):setattr(module,n,observer.wrap(f,n))
            exec(self.tests,suite.__dict__)
            cls,method_name=method.split('.');case=getattr(suite,cls)(method_name)
            result=unittest.TestResult(); unittest.TestSuite([case]).run(result)
            if result.skipped:return 'skip','skipped'
            if result.errors or result.failures:
                detail=(result.errors or result.failures)[0][1].splitlines()
                return ('error' if result.errors else 'fail'),(' '.join(detail[-4:]))[-600:]
            if result.expectedFailures or result.unexpectedSuccesses:return 'unknown','expected-failure convention'
            return 'pass',''
        except Exception as exc: return 'error',str(type(exc).__name__)+': '+str(exc)[:250]
        finally:
            if before is None:sys.modules.pop(module_name,None)
            else:sys.modules[module_name]=before
            if previous_fixture is None:sys.modules.pop(suite.__name__,None)
            else:sys.modules[suite.__name__]=previous_fixture
            for n,value in previous_helpers.items():
                if value is None:sys.modules.pop(n,None)
                else:sys.modules[n]=value

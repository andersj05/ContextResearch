"""Execute small, trusted, deterministic Python functions and observe branch decisions."""
import ast
import bisect
import builtins
import collections
import copy
import functools
import heapq
import itertools
import json
import math
import string
import sys
from time import perf_counter
from types import GeneratorType, SimpleNamespace

FILENAME = '<repair-candidate>'
LINE_BUDGET = 20000
BUILTINS = {name:getattr(builtins,name) for name in (
    'abs all any bin bool chr dict divmod enumerate filter float frozenset int isinstance iter len list '
    'map max min next ord pow range reversed round set sorted str sum tuple zip type '
    'AssertionError IndexError KeyError TypeError ValueError ZeroDivisionError').split()}
IMPORTS = {'collections': {'Counter','defaultdict','deque'},
           'heapq': {'heapify','heappop','heappush','heappushpop','heapreplace'},
           'bisect': {'bisect','bisect_left','bisect_right','insort','insort_left','insort_right'},
           'functools': {'cache','lru_cache','reduce'},
           'itertools': {'chain','combinations','permutations','accumulate','product','groupby'},
           'math': {'sqrt','isqrt','gcd','ceil','floor','inf','isfinite','factorial'},
           'string': {'ascii_letters','ascii_lowercase','ascii_uppercase','digits','whitespace','punctuation'}}
MODULES = {module.__name__:SimpleNamespace(**{n:getattr(module,n) for n in IMPORTS[module.__name__]})
           for module in (heapq,string,collections,bisect,functools,itertools,math)}
PURE_CALLS = {'len','isinstance','abs'}


def local_import(name, globals=None, locals=None, fromlist=(), level=0):
    if level or name not in MODULES or set(fromlist or ()) - IMPORTS[name]:
        raise ValueError('outside supported imports')
    return MODULES[name]


class Limit(BaseException):
    pass


class Reentry(BaseException):
    pass


def observation(value,depth=0):
    """Value observations exclude identity and alias tests, and preserve type and signed zero."""
    if depth>10: raise ValueError('deep value')
    if value is None or type(value) in (bool,int,str): return [type(value).__name__,value]
    if type(value) is float and math.isfinite(value): return ['float',value.hex()]
    if type(value) in (list,tuple) and len(value)<=128:
        return [type(value).__name__,[observation(x,depth+1) for x in value]]
    if type(value) is dict and len(value)<=128:
        return ['dict',[[observation(k,depth+1),observation(v,depth+1)] for k,v in value.items()]]
    raise ValueError('unsupported value')


def plain(value):
    if isinstance(value,(GeneratorType,list,tuple)):
        result=[]
        for v in value:
            if len(result)>=4096: raise Limit()
            result.append(plain(v))
        return result
    if value is None or type(value) in (str,int,bool,float): return value
    raise Limit()


def safe_expression(expr):
    simple=(ast.Expression,ast.Compare,ast.Name,ast.Load,ast.Constant,ast.BoolOp,ast.boolop,
            ast.cmpop,ast.UnaryOp,ast.unaryop,ast.BinOp,ast.operator,ast.Subscript,ast.Slice,
            ast.Call,ast.Tuple,ast.List)
    for node in ast.walk(expr):
        if not isinstance(node,simple) or isinstance(node,(ast.Is,ast.IsNot)): return False
        if isinstance(node,ast.Call) and not (isinstance(node.func,ast.Name) and node.func.id in PURE_CALLS): return False
    return True


def names(expr):
    return sorted({n.id for n in ast.walk(expr) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)})


def sites(tree):
    return {n.lineno:n for n in sorted((v for v in ast.walk(tree) if isinstance(v,ast.If)),key=lambda v:v.lineno)}


def checked_tree(source):
    tree=ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node,ast.Attribute) and node.attr.startswith('_'): raise ValueError('unsupported attribute')
        if isinstance(node,ast.Name) and (node.id.startswith('__') or node.id in {'locals','globals','open','exec','eval','getattr','setattr','compile'}):
            raise ValueError('unsupported name')
        if isinstance(node,(ast.ClassDef,ast.AsyncFunctionDef,ast.Global,ast.Nonlocal,ast.With,ast.Try,ast.TryStar)):
            raise ValueError('outside supported function scope')
        if isinstance(node,ast.Import) and any(n.name not in MODULES for n in node.names): raise ValueError('unsupported import')
        if isinstance(node,ast.ImportFrom) and (node.level or any(n.name not in IMPORTS.get(node.module,set()) for n in node.names)):
            raise ValueError('unsupported imported symbol')
    if any(not isinstance(n,(ast.FunctionDef,ast.Expr,ast.Import,ast.ImportFrom)) for n in tree.body):
        raise ValueError('unsupported module setup')
    return tree


def compile_program(tree,trace=False):
    tree=copy.deepcopy(tree)
    imports={}; body=[]
    for node in tree.body:
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            for a in node.names:
                imports[a.asname or a.name]=MODULES[a.name] if isinstance(node,ast.Import) else getattr(MODULES[node.module],a.name)
        else: body.append(node)
    tree.body=body
    if trace:
        for line,node in sites(tree).items():
            mark=ast.Call(ast.Name('__rf_visit',ast.Load()),[ast.Constant(line),ast.Call(ast.Name('__rf_locals',ast.Load()),[],[])],[])
            ordinary=ast.Call(ast.Name('__rf_truth',ast.Load()),[ast.Constant(line),node.test],[])
            node.test=ast.copy_location(ast.IfExp(mark,ast.Name('__rf_action',ast.Load()),ordinary),node.test)
    return compile(ast.fix_missing_locations(tree),FILENAME,'exec'),imports


class Recorder:
    def __init__(self,tree,target=None,action=False):
        self.target=target;self.action=action;self.visits={};self.truths={};self.values={}
        self.names={line:names(s.test) for line,s in sites(tree).items() if safe_expression(s.test)}

    def visit(self,line,locals_):
        self.visits[line]=self.visits.get(line,0)+1
        if self.visits[line]==1 and line in self.names:
            try:
                state={}
                for name in self.names[line]:
                    if name in locals_: state[name]=observation(locals_[name])
                    elif name not in BUILTINS: raise ValueError('unobserved binding')
                self.values[line]=state
            except (ValueError,RecursionError): pass
        if line==self.target and self.visits[line]>1: raise Reentry()
        return line==self.target

    def truth(self,line,value):
        decision=bool(value)
        self.truths.setdefault(line,decision)
        return decision


def execute(program,function,example,recorder=None):
    code,imports=program; namespace={'__builtins__':dict(BUILTINS,__import__=local_import),**imports}
    if recorder:
        namespace.update(__rf_visit=recorder.visit,__rf_truth=recorder.truth,__rf_action=recorder.action,__rf_locals=locals)
    steps=0
    def trace(frame,event,arg):
        if frame.f_code.co_filename!=FILENAME: return None
        nonlocal steps
        if event=='line':
            steps+=1
            if steps>LINE_BUDGET: raise Limit()
        return trace
    previous=sys.gettrace(); start=perf_counter()
    try:
        sys.settrace(trace)
        exec(code,namespace)
        result=plain(namespace[function](*copy.deepcopy(example['args'])))
        outcome='pass' if result==example['expected'] else 'fail'
        detail={'returned':result}
    except Reentry: outcome,detail='reentry',{}
    except (Limit,MemoryError,RecursionError): outcome,detail='unknown',{}
    except Exception as exc: outcome,detail='fail',{'exception':type(exc).__name__}
    finally: sys.settrace(previous)
    return dict(outcome=outcome,detail=detail,steps=steps,seconds=perf_counter()-start)


def examples(text):
    rows=[];seen=set()
    for i,line in enumerate(text.splitlines()):
        if not line.strip(): continue
        args,expected=json.loads(line)
        if type(args) is not list: args=[args]
        key=json.dumps(args,sort_keys=True)
        if key in seen: continue
        seen.add(key);rows.append(dict(id=i,args=args,expected=expected))
    return rows

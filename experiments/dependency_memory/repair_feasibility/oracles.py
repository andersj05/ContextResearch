"""Independent validity predicates and original fixture adapters for two multiple-answer tasks."""
import ast
from functools import lru_cache
from itertools import combinations, permutations, product

from .runtime import checked_tree, compile_program, examples, execute

LCS='longest_common_subsequence'
TOPO='topological_ordering'


def subsequence(x,y):
    letters=iter(y)
    return all(c in letters for c in x)


@lru_cache(maxsize=8192)
def optimal_length(a,b):
    prev=[0]*(len(b)+1)
    for x in a:
        cur=[0]
        for j,y in enumerate(b):
            cur.append(prev[j]+1 if x==y else max(cur[-1],prev[j+1]))
        prev=cur
    return prev[-1]


def valid_string(args,result):
    a,b=args
    return (isinstance(result,str) and subsequence(result,a) and subsequence(result,b)
            and len(result)==optimal_length(a,b))


@lru_cache(maxsize=64)
def all_subsequences(s):
    return {''.join(s[j] for j in ix) for k in range(len(s)+1) for ix in combinations(range(len(s)),k)}


def brute_strings(a,b):
    common=all_subsequences(a)&all_subsequences(b)
    largest=max(map(len,common))
    return {s for s in common if len(s)==largest}


def small_strings():
    words=[''.join(p) for length in range(6) for p in product('ab',repeat=length)]
    return product(words,repeat=2)


def valid_graph(args,answer):
    graph=args[0]; vertices=graph['vertices']
    if not isinstance(answer,list) or len(answer)!=len(vertices):
        return False
    if any(type(v) not in (int,str) for v in answer) or set(vertices)!=set(answer):
        return False
    order={v:i for i,v in enumerate(answer)}
    return all(order[u]<order[v] for u,v in graph['edges'])


def graph_domain():
    vertices=list(range(4)); orders=list(permutations(vertices))
    edges=list(permutations(vertices,2))
    # For every ordering, every subset of its six forward edges is compatible.
    by_edges={}
    for order in orders:
        forward=list(combinations(order,2))
        for mask in range(1<<len(forward)):
            selected=tuple(sorted(edge for i,edge in enumerate(forward) if mask&(1<<i)))
            by_edges.setdefault(selected,set()).add(order)
    for edge_list,legal in sorted(by_edges.items()):
        yield {'vertices':vertices,'edges':[list(e) for e in edge_list]},legal


class Node:
    def __init__(self,value):
        self.value=value
        self.incoming_nodes=[]
        self.outgoing_nodes=[]


def graph_nodes(graph):
    nodes={v:Node(v) for v in graph['vertices']}
    for u,v in graph['edges']:
        nodes[u].outgoing_nodes.append(nodes[v])
        nodes[v].incoming_nodes.append(nodes[u])
    return list(nodes.values())


def graph_output(nodes,result):
    by_identity={id(n):n.value for n in nodes}
    return [by_identity.get(id(n),None) for n in result]


def program(task, source, cached=False):
    tree=checked_tree(source)
    if task==TOPO:
        wrapper='def rf_entry(graph):\n    nodes=rf_nodes(graph)\n    return rf_output(list(nodes), topological_ordering(nodes))'
        tree.body.extend(ast.parse(wrapper).body)
        code,imports=compile_program(tree);imports.update(rf_nodes=graph_nodes,rf_output=graph_output)
        return (code,imports),'rf_entry'
    if cached:
        tree.body.extend(ast.parse(f'{task}=rf_cache({task})').body)
        code,imports=compile_program(tree);imports['rf_cache']=lru_cache(maxsize=None)
        return (code,imports),task
    return compile_program(tree),task


def result(compiled,args):
    code,name=compiled
    out=execute(code,name,{'args':args,'expected':None})
    if 'returned' in out['detail']:
        return {'status':'returned','value':out['detail']['returned']}
    return {'status':out['outcome'],'detail':out['detail']}


def check(task,args,actual):
    if actual['status']!='returned':
        return None if actual['status'] in ('unknown','reentry') else False
    return (valid_string if task==LCS else valid_graph)(args,actual['value'])


def graph_fixtures(text):
    body=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='main').body
    labels={}; incoming={}; outgoing={}; fixtures=[]
    for n in body:
        if isinstance(n,ast.Assign):
            target=n.targets[0]
            if isinstance(target,ast.Name):
                labels[target.id]=ast.literal_eval(n.value.args[0])
            elif isinstance(target,ast.Attribute) and target.attr in ('incoming_nodes','outgoing_nodes'):
                store=incoming if target.attr=='incoming_nodes' else outgoing
                store[target.value.id]=[v.id for v in n.value.elts]
            else: raise ValueError('Unexpected fixture assignment')
        if isinstance(n,ast.Try):
            call=next(i for i in ast.walk(n) if isinstance(i,ast.Call) and isinstance(i.func,ast.Name) and i.func.id==TOPO)
            order=[v.id for v in call.args[0].elts]
            edges=[(u,v) for u in order for v in outgoing.get(u,[])]
            if set(edges)!={(u,v) for v in order for u in incoming.get(v,[])}:
                raise ValueError('Fixture adjacency does not reconcile')
            fixtures.append({'id':len(fixtures),'args':[{'vertices':[labels[u] for u in order],
                             'edges':[[labels[u],labels[v]] for u,v in edges]}]})
            labels={};incoming={};outgoing={}
    if not fixtures or labels: raise ValueError('Incomplete graph fixture extraction')
    return fixtures


def inputs(files,task):
    return (examples(files['json_testcases/'+LCS+'.json']) if task==LCS
            else graph_fixtures(files['python_programs/'+TOPO+'_test.py']))

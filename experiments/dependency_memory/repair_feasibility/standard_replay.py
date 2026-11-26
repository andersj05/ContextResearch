"""Regrade the frozen follow-up submissions offline with ordinary CPython built-ins and upstream Node."""
from collections import Counter
from functools import lru_cache

from .data import OUT, read, save, sha, sources
from .oracles import LCS,TOPO,brute_strings,graph_domain,small_strings,valid_graph,valid_string
from .retry_design import RETRY,variants
from .retry_grade import stripped
from .runtime import checked_tree


def load_function(task,source,memo=False):
    # The inputs are the stored study submissions. Apply the same source admission as the frozen grader.
    code=compile(checked_tree(source),'<offline-replay>','exec')
    env={};exec(code,env)
    if memo: env[task]=lru_cache(maxsize=None)(env[task])
    return env[task]


def graph_call(fn,node_class,graph):
    nodes={v:node_class(value=v) for v in graph['vertices']}
    for node in nodes.values():
        node.incoming_nodes=[]
        node.outgoing_nodes=[]
    for u,v in graph['edges']:
        nodes[u].outgoing_nodes.append(nodes[v]);nodes[v].incoming_nodes.append(nodes[u])
    identity={id(n):v for v,n in nodes.items()}
    return [identity.get(id(n)) for n in fn(list(nodes.values()))]


def main():
    files=sources(); freeze=read(RETRY/'freeze.json')
    env={};exec(compile(files['python_programs/node.py'],'<pinned-node>','exec'),env)
    node_class=env['Node']
    old=read(RETRY/'grades.json'); finite=read(RETRY/'finite.json.gz'); summary={}
    for task,config in freeze['tasks'].items():
        submitted=variants(files,task)
        for row in (r for r in freeze['schedule'] if r['task']==task):
            submitted[row['id']]=(stripped(read(RETRY/'episodes'/(row['id']+'.json'))['answer'])
                                   if row['route'] else submitted[row['incumbent']])
        funcs={label:load_function(task,source,memo=task==LCS and label in ('reference','original'))
               for label,source in submitted.items()}
        counts={k:{'fixtures':Counter(),'finite':Counter()} for k in funcs}; corrections=Counter(); samples={}
        fixture_outputs={}
        def validate(args,ref,group,old_grades,legal=None):
            recorded={}
            for label,fn in funcs.items():
                answer=fn(*args) if task==LCS else graph_call(fn,node_class,args[0])
                valid=(valid_string if task==LCS else valid_graph)(args,answer)
                if legal is not None:
                    in_set=(answer if task==LCS else tuple(answer)) in legal
                    if in_set!=valid: raise ValueError('Independent legal-output discrepancy')
                grade='exact' if answer==ref else 'valid alternative' if valid else 'invalid'
                if group=='fixtures': recorded[label]=dict(answer=answer,grade=grade)
                if grade=='exact' and not valid: raise ValueError('Invalid literal reference')
                counts[label][group][grade]+=1
                if old_grades.get(label)!=grade:
                    key='/'.join((group,label,old_grades.get(label,'missing'),grade))
                    corrections[key]+=1
                    samples.setdefault(key,dict(args=args,answer=answer))
            return recorded
        for fixture,prev in zip(config['fixtures'],old[task]['fixtures'],strict=True):
            assert fixture['id']==prev['id']
            fixture_outputs[str(fixture['id'])]=validate(fixture['args'],fixture['reference'],'fixtures',prev['grades'])
        domain=(([a,b],brute_strings(a,b)) for a,b in small_strings()) if task==LCS else (([g],p) for g,p in graph_domain())
        for (args,legal),prev in zip(domain,finite[task],strict=True):
            if list(args)!=prev['args']: raise ValueError('Finite input sequence differs')
            validate(args,prev['target'],'finite',prev['grades'],legal)
        summary[task]=dict(source_sha256={k:sha(v.encode()) for k,v in submitted.items()},counts=counts,
                           grade_changes=corrections,change_examples=samples,fixture_outputs=fixture_outputs)
        for r in freeze['schedule']:
            if r['task']==task: print(r['id'],counts[r['id']])
    save(RETRY/'standard-replay.json',summary)


if __name__=='__main__': main()

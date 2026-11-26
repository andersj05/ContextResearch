"""Independently grade both retry policies on the upstream fixtures and complete finite domains."""
from collections import Counter
from itertools import permutations
import re

from .data import OUT, read, save, sha, sources
from .oracles import (LCS, TOPO, brute_strings, check, graph_domain, program, result,
                      small_strings, valid_graph, valid_string)
from .retry_design import RETRY, variants


def stripped(answer):
    answer=answer.strip()
    fence=re.fullmatch(r'```(?:python)?\s*\n(.*?)\n```',answer,re.DOTALL)
    return fence.group(1) if fence else answer


def classify(actual, target, valid):
    if actual['status']!='returned': return 'unknown' if valid is None else 'invalid'
    if actual['value']==target:
        if valid is not True: raise ValueError('Invalid target')
        return 'exact'
    return 'valid alternative' if valid else 'invalid'


def domain(task):
    if task==LCS:
        words={a for a,b in small_strings()}
        for a,b in small_strings():
            legal=brute_strings(a,b)
            if {w for w in words if valid_string([a,b],w)}!=legal:
                raise ValueError('String property disagrees with subsequence enumeration')
            yield [a,b],len(legal)
    else:
        for graph,legal in graph_domain():
            args=[graph]
            if {p for p in permutations(graph['vertices']) if valid_graph(args,list(p))}!=legal:
                raise ValueError('Graph property disagrees with linear-extension enumeration')
            if any(valid_graph(args,v) for v in ([0,0,1,2],[0,1,2],[0,1,2,7],None)):
                raise ValueError('Malformed graph output accepted')
            yield args,len(legal)


def main():
    files=sources(); freeze=read(RETRY/'freeze.json'); report={}; raw={}
    for task,info in freeze['tasks'].items():
        codes=variants(files,task); rows=[]; lookup={}; compiled={}; stats={}
        for row in [r for r in freeze['schedule'] if r['task']==task]:
            if row['route']:
                path=RETRY/'episodes'/(row['id']+'.json')
                rec=read(path) if path.exists() else {}
                source=stripped(rec['answer']) if rec.get('status')=='answered' else None
            else:
                rec={}; source=codes[row['incumbent']]
            if source is not None: codes[row['id']]=source
            rows.append(dict(row,seconds=rec.get('wall_seconds'),usage=rec.get('usage'),
                             response=rec.get('status','kept' if not row['route'] else 'unavailable')))
        for label,src in codes.items():
            key=sha(src.encode())+('-memo' if task==LCS and label=='reference' else '')
            lookup[label]=key
            if key not in compiled:
                try: compiled[key]=program(task,src,cached=(task==LCS and label=='reference'))
                except (ValueError,SyntaxError,TypeError): compiled[key]=None
            stats[label]={'fixtures':Counter(),'finite':Counter()}
        changes=Counter(); total_legal=multiple=checked=0
        def run(args,group):
            obs={k:result(p,args) if p else {'status':'unknown'} for k,p in compiled.items()}
            ref=obs[lookup['reference']]
            if ref['status']!='returned' or check(task,args,ref) is not True:
                raise ValueError('Indeterminate reference')
            target=ref['value']; grades={}
            for label,key in lookup.items():
                actual=obs[key]; state=classify(actual,target,check(task,args,actual))
                stats[label][group][state]+=1; grades[label]=state
            if task==LCS:
                rev=result(compiled[lookup['reference']],args[::-1])
            else:
                graph=args[0]; rev=result(compiled[lookup['reference']],[dict(graph,vertices=graph['vertices'][::-1])])
            symmetry=classify(rev,target,check(task,args,rev))
            changes[group+' '+symmetry]+=1
            return dict(target=target,grades=grades,symmetry=symmetry)
        observed=[dict(id=r['id'],**run(r['args'],'fixtures')) for r in info['fixtures']]
        finite=[]
        for args,num_legal in domain(task):
            measured=run(args,'finite')
            checked+=1; total_legal+=num_legal; multiple+=num_legal>1
            finite.append(dict(args=args,legal_count=num_legal,**measured))
        report[task]=dict(finite_inputs=checked,multiple_outputs=multiple,legal_input_output_pairs=total_legal,
                          validity_vs_enumeration_disagreements=0,symmetry=dict(changes),candidates=stats,
                          routing=rows,fixtures=observed)
        raw[task]=finite
    save(RETRY/'grades.json',report);save(RETRY/'finite.json.gz',raw)
    for task,r in report.items():
        print(task,r['finite_inputs'],r['multiple_outputs'],r['symmetry'])
        for row in r['routing']:
            print(row['id'],r['candidates'].get(row['id']),row['seconds'])


if __name__=='__main__': main()

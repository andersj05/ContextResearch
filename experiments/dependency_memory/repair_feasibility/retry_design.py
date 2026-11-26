"""Instantiate both retry gates on exactly the same public examples and starting programs."""
import json
from .data import OUT, PACKAGE, ROOT, read, save, sha, sources
from .oracles import LCS, TOPO, check, inputs, program, result

RETRY=OUT/'retry'
CONTRACT={LCS:'Return a longest subsequence common to the two argument strings. When several have equal maximum length, any of them is allowed.',
          TOPO:'Given a list of nodes of an acyclic directed graph, return a list containing each original node once with every node before its outgoing neighbors. Nodes have value, incoming_nodes and outgoing_nodes attributes. Multiple legal orders are allowed.'}


def variants(files,task):
    original=files['python_programs/'+task+'.py']
    reference=files['correct_python_programs/'+task+'.py']
    if task==LCS:
        alt=read(OUT/'episodes'/(LCS+'-1.json'))['answer']
    else:
        key='def topological_ordering(nodes):'
        if reference.count(key)!=1: raise ValueError('Reference entry changed')
        alt=reference.replace(key,key+'\n    nodes = list(reversed(nodes))')
    return dict(original=original,reference=reference,alternative=alt)


def outcomes(files,task):
    sources_=variants(files,task)
    progs={k:program(task,s,cached=(k=='reference' and task==LCS)) for k,s in sources_.items()}
    rows=[]
    for x in inputs(files,task):
        observations={k:result(p,x['args']) for k,p in progs.items()}
        ref=observations['reference']
        if ref['status']!='returned' or not check(task,x['args'],ref):
            raise ValueError('Reference failed validity on fixture '+str(x['id']))
        expected=ref['value']
        if 'expected' in x and expected!=x['expected']:
            raise ValueError('Memoized reference and released answer differ')
        for r in observations.values():
            r['valid']=check(task,x['args'],r)
            r['exact']=r['value']==expected if r['status']=='returned' else r['valid']
        rows.append(dict(id=x['id'],args=x['args'],reference=expected,outputs=observations))
    return rows


def packet(task,code,rows,incumbent,policy):
    intro='A test rejected the current Python module. Resolve the reported behavior while preserving the public interface. Return the complete replacement module in the JSON answer string.\nContract: '+CONTRACT[task]
    lines=[intro,'Current module:',code,'Public observations (graph vertices are shown by value):']
    for row in rows:
        observed=row['outputs'][incumbent]
        example=dict(args=row['args'],observed=observed.get('value',observed['status']),passed=observed[policy])
        if policy=='exact': example['expected']=row['reference']
        elif task==LCS:
            from .oracles import optimal_length
            example['required']='common subsequence of maximum length '+str(optimal_length(*row['args']))
        else: example['required']='each original vertex once, every edge forward'
        lines.append(json.dumps(example,ensure_ascii=False))
    return '\n'.join(lines)+'\n'


def main():
    files=sources(); tasks={}; schedule=[]
    for task in (LCS,TOPO):
        all_rows=outcomes(files,task); codes=variants(files,task)
        alternate=next(r for r in all_rows if r['outputs']['alternative']['valid'] is True and r['outputs']['alternative']['exact'] is False)
        defect=next(r for r in all_rows if r['outputs']['original']['valid'] is False)
        witness_ids=list(dict.fromkeys((alternate['id'],defect['id'])))
        public=[next(r for r in all_rows if r['id']==i) for i in witness_ids]
        tasks[task]=dict(fixtures=all_rows,witness_ids=witness_ids,source_sha256={k:sha(v.encode()) for k,v in codes.items()})
        for incumbent in ('alternative','original'):
            for policy in ('exact','valid'):
                ident=f'{task}-{incumbent}-{policy}'
                if any(r['outputs'][incumbent][policy] is None for r in public):
                    raise ValueError('Indeterminate routing witness')
                routed=any(not r['outputs'][incumbent][policy] for r in public)
                data=packet(task,codes[incumbent],public,incumbent,policy).encode()
                if len(data)>18000: raise ValueError('Packet limit')
                path=RETRY/'packets'/(ident+'.txt');path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(data)
                schedule.append(dict(id=ident,task=task,incumbent=incumbent,policy=policy,route=routed,prompt_sha256=sha(data)))
    schedule.sort(key=lambda r:sha(('retry/20261126/'+r['id']).encode()))
    pins=[PACKAGE/x for x in ('ORACLE.md','oracles.py','retry_design.py','retry_live.py','retry_grade.py','live.py','runtime.py')]
    pins.extend([OUT/'episodes'/(LCS+'-1.json'),OUT/'episodes/calibration.json',OUT/'sources.json.gz',OUT/'freeze.json'])
    save(RETRY/'freeze.json',dict(tasks=tasks,schedule=schedule,token_stop=80000,wave_size=2,
         pinned_files={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in pins}))
    print([(r['id'],r['route']) for r in schedule])


if __name__=='__main__': main()

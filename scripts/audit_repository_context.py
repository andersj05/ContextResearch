"""Independent AST splice, every received patch replay, and direct accounting."""
import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
from statistics import median
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.inspectable_repair import runner
from experiments.dependency_memory.repository_context.runtime import Runtime
from experiments.dependency_memory.repository_context import study
from experiments.dependency_memory.rollback_pilot.records import digest,wire


def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('Duplicate JSON key')
        out[k]=v
    return out


def splice(task,current,text):
    obj=json.loads(text,object_pairs_hook=unique)
    if type(obj) is not dict or set(obj)!={'answer','explanation'} or any(type(v) is not str for v in obj.values()):raise ValueError('Envelope')
    code=obj['answer']
    if not code or len(code.encode())>24576:raise ValueError('Byte bound')
    submitted=ast.parse(code).body
    if len(submitted)!=1 or not isinstance(submitted[0],ast.FunctionDef):raise ValueError('Definition count')
    new=submitted[0];old=next(n for n in ast.parse(current).body if isinstance(n,ast.FunctionDef) and n.name==task['root'])
    if new.name!=old.name or new.decorator_list:raise ValueError('Wrong definition')
    def args(fn):
        a=deepcopy(fn.args)
        for node in ast.walk(a):
            if isinstance(node,ast.arg):node.annotation=None
        return ast.dump(a,include_attributes=False)
    if args(new)!=args(old):raise ValueError('Signature change')
    lines=current.splitlines(keepends=True)
    result=''.join(lines[:old.lineno-1])+ast.get_source_segment(code,new)+'\n'+''.join(lines[old.end_lineno:])
    if len(result.encode())+len(task['engine'].encode())>32768:raise ValueError('Project byte bound')
    return result


def audit(folder):
    folder=Path(folder);m=runner.check_bundle(folder);checked=study.verify(folder);calls=runner.receipts(folder/'collection')
    runtime=Runtime();runtime.audit()
    def one(task):
        row={'task_id':task['id'],'file':task['file'],'conditions':{}}
        for arm in ('full','slice'):
            source=task['source'];outcomes=[]
            for c in sorted((c for c in calls.values() if c['task_id']==task['id'] and c['arm']==arm),key=lambda c:c['step']):
                if c['status']!='received' or c.get('grading_error'):
                    outcomes.append({'call_id':c['call_id'],'replayed':False,'status':c['status']});continue
                try:proposed=splice(task,source,c['text'])
                except (ValueError,SyntaxError,TypeError,KeyError,RecursionError):
                    assert c['artifact_accepted'] is False
                    public={'score':0,'status':'invalid_patch','disposition':'invalid_patch','detail':'Return one bounded named function with its original argument/default signature.'}
                else:
                    assert c['artifact_accepted'] is True;source=proposed
                    artifact={'files':[{'path':'engine.py','text':task['engine']},{'path':'rules.py','text':source}]}
                    public=runtime.check(artifact,task['tests'][:6],public=True)
                artifact={'files':[{'path':'engine.py','text':task['engine']},{'path':'rules.py','text':source}]}
                assert digest(wire(artifact))==c['candidate_sha256']
                private=runtime.check(artifact,task['tests'],public=False)
                assert public==c['public'] and private==c['grade']
                outcomes.append({'call_id':c['call_id'],'replayed':True,'public_score':public['score'],'private_score':private['score']})
            row['conditions'][arm]=outcomes
        return row
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,m['tasks']))
    terminal={};by_file={};cells=Counter();totals={};uncached={};correct={};ratios=[]
    for arm in ('full','slice'):
        known=[c for c in calls.values() if c['arm']==arm and c['status']=='received']
        totals[arm]=sum(c['usage']['input_tokens']+c['usage']['output'] for c in known)
        uncached[arm]=sum(c['usage']['input_tokens']+c['usage']['output']-c['usage']['cached_input'] for c in known)
        correct[arm]=0
    for task in m['tasks']:
        record={}
        for arm in ('full','slice'):
            chain=sorted((c for c in calls.values() if c['task_id']==task['id'] and c['arm']==arm),key=lambda c:c['step'])
            last=chain[-1] if chain else {};score=(last.get('grade') or {}).get('score');record[arm]=score
            correct[arm]+=score==1
        f,s=record['full'],record['slice'];key='incomplete' if None in (f,s) else 'both_correct' if f and s else 'both_wrong' if not(f or s) else 'full_only' if f else 'slice_only'
        cells[key]+=1;by_file.setdefault(task['file'],Counter())[key]+=1;terminal[task['id']]=record
        chains={a:[c for c in calls.values() if c['task_id']==task['id'] and c['arm']==a] for a in ('full','slice')}
        if all(chains.values()) and all(c['status']=='received' for cs in chains.values() for c in cs):
            cost={a:sum(c['usage']['input_tokens']+c['usage']['output'] for c in cs) for a,cs in chains.items()}
            ratios.append(cost['slice']/cost['full'])
    saved=runner.read(folder/'collection/analysis.json')
    assert totals==saved['total_tokens'] and uncached==saved['uncached_input_plus_output'] and correct==saved['correct']
    assert dict(cells)=={k:v for k,v in saved['paired_cells'].items() if v}
    assert len(calls)==saved['admissions'] and sum(c['status']=='received' for c in calls.values())==saved['received']
    complete=cells['incomplete']==0 and len(ratios)==32
    ratio=totals['slice']/totals['full'] if complete else None;uc=uncached['slice']/uncached['full'] if complete else None
    if complete:
        assert ratio==saved['aggregate_total_token_ratio'] and uc==saved['aggregate_uncached_input_plus_output_ratio'] and median(ratios)==saved['median_paired_total_token_ratio']
    # At n=32, a <=10% one-sided95% full-only bound is equivalent to zero full-only cases.
    # Check that threshold using an independent closed form at zero and the exact CDF at k=1.
    zero_upper=1-.05**(1/32)
    cdf_at_one=.9**32+32*.1*.9**31
    assert zero_upper<.1 and cdf_at_one>.05
    gate=bool(complete and min(correct.values())>=29 and cells['full_only']==0 and ratio<=.85 and median(ratios)<=.85 and uc<=.85)
    assert gate==saved['candidate_gate_passed']
    out={'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'source_sha256':digest(Path(__file__).read_bytes()),
        'metadata_verification':checked,'received_patches_independently_reconstructed_and_replayed':sum(v['replayed'] for r in rows for cs in r['conditions'].values() for v in cs),
        'paired_cells':dict(cells),'by_file':by_file,'correct':correct,'total_tokens':totals,'uncached_input_plus_output':uncached,
        'candidate_gate_passed':gate,'zero_harm_upper_independent_closed_form':zero_upper,'rows':rows,
        'scope':'Every received patch independently spliced and executed; direct metering/terminal counts and a separately checked threshold. Controlled mutations in selected real functions; no natural-production or population guarantee.'}
    runner.write_new(folder/'collection/independent_audit.json',out)
    return {k:v for k,v in out.items() if k!='rows'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);a=p.parse_args();print(json.dumps(audit(a.run),indent=2))

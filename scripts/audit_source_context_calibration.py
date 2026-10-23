"""Replay every calibration patch and inspect public detection without model calls."""
import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.dependency_slice import study
from experiments.dependency_memory.inspectable_repair import runner
from experiments.dependency_memory.rollback_patch_v9.runtime import PatchRuntime
from experiments.dependency_memory.rollback_pilot.records import strict_loads,wire,digest


def reconstruct(t,c):
    value=strict_loads(c['text']);patch=value['answer'];tree=ast.parse(patch)
    assert set(value)=={'answer','explanation'} and len(patch.encode('utf-8'))<=24576
    replacements={}
    for node in tree.body:
        assert isinstance(node,ast.FunctionDef) and node.name in t['editable_names'] and node.name not in replacements
        assert not node.decorator_list and not(node.args.args or node.args.posonlyargs or node.args.kwonlyargs or node.args.vararg or node.args.kwarg)
        replacements[node.name]=ast.get_source_segment(patch,node)+'\n'
    assert replacements
    original=ast.parse(t['source']);lines=t['source'].splitlines(keepends=True)
    edits=[(n.lineno-1,n.end_lineno,replacements[n.name]) for n in original.body if isinstance(n,ast.FunctionDef) and n.name in replacements]
    for a,b,text in sorted(edits,reverse=True):lines[a:b]=[text]
    candidate={'files':[{'path':'engine.py','text':t['engine']},{'path':'rules.py','text':''.join(lines)}]}
    assert digest(wire(candidate))==c['candidate_sha256']
    return candidate


def audit(folder):
    folder=Path(folder).resolve();m=runner.check_bundle(folder)
    replay=study.verify(folder,'calibration',replay=True)
    calls=runner.receipts(folder/'calibration');cohort=[t for t in m['tasks'] if t['phase']=='calibration']
    assert len(calls)==32 and all(c['status']=='received' and c.get('grade') is not None for c in calls.values())
    runtime=PatchRuntime();runtime.audit()
    def one(t):
        result={'task_id':t['id'],'family':t['family'],'dynamic':t['dynamic'],'conditions':{}}
        for arm in ('full','slice'):
            c=calls[t['id']+'--'+arm];candidate=reconstruct(t,c)
            public=runtime.check(candidate,t['tests'][:6],public=True)
            result['conditions'][arm]={'original_terminal_score':c['grade']['score'],'public_receipt':public,
                'generation_seconds':c['generation_seconds'],'tokens':c['usage']['input_tokens']+c['usage']['output']}
        return result
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,cohort))
    cells=Counter();by_regime={};by_family={}
    for t in cohort:
        a,b=[calls[t['id']+'--'+arm]['grade']['score'] for arm in ('full','slice')]
        key='both_correct' if a and b else 'both_wrong' if not a and not b else 'full_only' if a else 'slice_only'
        cells[key]+=1
        by_regime.setdefault('dynamic_fallback' if t['dynamic'] else 'static_selection',Counter())[key]+=1
        by_family.setdefault(t['family'],Counter())[key]+=1
    total={a:sum(c['usage']['input_tokens']+c['usage']['output'] for c in calls.values() if c['arm']==a) for a in ('full','slice')}
    uncached={a:sum(c['usage']['input_tokens']-c['usage']['cached_input']+c['usage']['output'] for c in calls.values() if c['arm']==a) for a in ('full','slice')}
    saved=runner.read(folder/'calibration/analysis.json')
    assert dict(cells)=={k:v for k,v in saved['paired_cells'].items() if v}
    assert total==saved['paired_known_total_tokens'] and uncached==saved['paired_known_uncached_input_plus_output']
    assert total['slice']/total['full']==saved['aggregate_total_token_ratio']
    gate=(sum(calls[t['id']+'--full']['grade']['score'] for t in cohort)>=8 and cells['full_only']<=2 and total['slice']/total['full']<=.9)
    assert gate==saved['gate_passed']
    detection={arm:{'public_failures':sum(r['conditions'][arm]['public_receipt']['score']==0 for r in rows),
        'terminal_failures':sum(r['conditions'][arm]['original_terminal_score']==0 for r in rows),
        'public_pass_terminal_fail':sum(r['conditions'][arm]['public_receipt']['score']==1 and r['conditions'][arm]['original_terminal_score']==0 for r in rows)} for arm in ('full','slice')}
    result={'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'replay':replay,'paired_cells':dict(cells),'by_regime':by_regime,'by_family':by_family,
        'total_token_volume':total,'uncached_input_plus_output':uncached,'calibration_gate_passed':gate,
        'public_detection':detection,'rows':rows,
        'interpretation':'All32 actual replies retained and independently reconstructed/re-executed. Public detection is a posthoc diagnostic, not an adaptive-policy outcome or permission to run the gated-off confirmation.'}
    runner.write_new(folder/'calibration/independent_audit.json',result)
    return {k:v for k,v in result.items() if k!='rows'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);a=p.parse_args()
    print(json.dumps(audit(a.run),indent=2))

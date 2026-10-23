"""Independent multi-def splice, every public patch and terminal suite replay."""
import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from statistics import median
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.audit_repository_context import splice,unique
from experiments.dependency_memory.batched_context import study,tasks
from experiments.dependency_memory.repository_context.runtime import Runtime
from experiments.dependency_memory.inspectable_repair import runner
from experiments.dependency_memory.rollback_pilot.records import digest,wire


def reconstruct(job,source,c):
    obj=json.loads(c['text'],object_pairs_hook=unique)
    if type(obj) is not dict or set(obj)!={'answer','explanation'} or any(type(v) is not str for v in obj.values()):raise ValueError('Envelope')
    if not obj['answer'] or len(obj['answer'].encode())>24576:raise ValueError('Byte bound')
    proposed=source;seen=set()
    for n in ast.parse(obj['answer']).body:
        if not isinstance(n,ast.FunctionDef) or n.name not in c['allowed_names'] or n.name in seen:raise ValueError('Allowed definitions')
        seen.add(n.name);member=next(m for m in job['members'] if m['root']==n.name)
        proposed=splice(member,proposed,wire({'answer':ast.get_source_segment(obj['answer'],n),'explanation':obj['explanation']}))
    if not seen:raise ValueError('Empty patch')
    return proposed


def audit(folder):
    folder=Path(folder);m=runner.check_bundle(folder);meta=study.verify(folder);d=folder/'collection';calls=runner.receipts(d);ends=study.terminals(d)
    assert len(calls)==76 and len(ends)==60 and all(c['status']=='received' and not c.get('grading_error') for c in calls.values())
    runtime=Runtime();runtime.audit()
    def one(job):
        row={'job_id':job['id'],'file':job['file'],'roots':job['roots'],'conditions':{}}
        for arm in tasks.ARMS:
            source=job['source'];replayed=[]
            chain=sorted((c for c in calls.values() if c['job_id']==job['id'] and c['arm']==arm),key=lambda c:(c['stage'],c['attempt']))
            for c in chain:
                try:proposed=reconstruct(job,source,c)
                except (ValueError,SyntaxError,TypeError,KeyError,RecursionError):
                    assert c['artifact_accepted'] is False
                    public={'score':0,'status':'invalid_patch','disposition':'invalid_patch','detail':'Return bounded unique allowed defs with their original argument/default signatures.'}
                else:
                    assert c['artifact_accepted'] is True;source=proposed
                    project={'files':[{'path':'engine.py','text':job['engine']},{'path':'rules.py','text':source}]}
                    public=runtime.check(project,tasks.public_tests(job,c['allowed_names']),public=True)
                project={'files':[{'path':'engine.py','text':job['engine']},{'path':'rules.py','text':source}]}
                assert digest(wire(project))==c['candidate_sha256'] and public==c['public']
                replayed.append({'call_id':c['call_id'],'public_score':public['score']})
            end=ends[job['id']+'--'+arm]
            assert end['artifact']==project and end['candidate_sha256']==digest(wire(project))
            grades={member['id']:runtime.check(project,member['tests'],public=False) for member in job['members']}
            assert grades==end['member_grades']
            row['conditions'][arm]={'calls':replayed,'member_scores':{k:v['score'] for k,v in grades.items()}}
        return row
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,m['tasks']))
    token={};uncached={};correct={};whole={};counts={};cells=Counter();by_file={}
    for arm in tasks.ARMS:
        known=[c for c in calls.values() if c['arm']==arm]
        counts[arm]=len(known);token[arm]=sum(c['usage']['input_tokens']+c['usage']['output'] for c in known)
        uncached[arm]=sum(c['usage']['input_tokens']+c['usage']['output']-c['usage']['cached_input'] for c in known)
        correct[arm]=sum(v==1 for r in rows for v in r['conditions'][arm]['member_scores'].values())
        whole[arm]=sum(all(v==1 for v in r['conditions'][arm]['member_scores'].values()) for r in rows)
    for r in rows:
        for identity,f in r['conditions']['serial_full']['member_scores'].items():
            s=r['conditions']['batch_slice']['member_scores'][identity]
            key='both_correct' if f and s else 'both_wrong' if not(f or s) else 'serial_only' if f else 'batch_slice_only'
            cells[key]+=1;by_file.setdefault(r['file'],Counter())[key]+=1
    contrasts={}
    for label,a,b in (('combined_vs_serial','batch_slice','serial_full'),('batching_with_full_source','batch_full','serial_full'),('context_with_batching','batch_slice','batch_full')):
        ratios=[]
        for job in m['tasks']:
            total={arm:sum(c['usage']['input_tokens']+c['usage']['output'] for c in calls.values() if c['job_id']==job['id'] and c['arm']==arm) for arm in (a,b)}
            ratios.append(total[a]/total[b])
        contrasts[label]={'aggregate_total_token_ratio':token[a]/token[b],'median_job_paired_total_token_ratio':median(ratios),'aggregate_uncached_input_plus_output_ratio':uncached[a]/uncached[b]}
    saved=runner.read(d/'analysis.json')
    assert token==saved['total_tokens'] and uncached==saved['uncached_input_plus_output'] and contrasts==saved['contrasts']
    assert correct==saved['correct_members'] and whole==saved['correct_whole_jobs']
    assert dict(cells)=={k:v for k,v in saved['paired_member_cells_combined_vs_serial'].items() if v}
    zero_upper=1-.05**(1/32);assert zero_upper<.1 and .9**32+32*.1*.9**31>.05
    main=contrasts['combined_vs_serial']
    gate=bool(min(correct.values())>=29 and min(whole.values())>=18 and cells['serial_only']==0 and main['aggregate_total_token_ratio']<=.75 and main['median_job_paired_total_token_ratio']<=.75 and main['aggregate_uncached_input_plus_output_ratio']<=.75)
    assert gate==saved['candidate_gate_passed']
    assert len(saved['planned_call_dispositions'])==216 and sum(x['disposition']=='received' for x in saved['planned_call_dispositions'])==76
    unique_inputs={member['id']:len({wire(c['input']) for c in member['tests']}) for job in m['tasks'] for member in job['members']}
    controller={'index_seconds':sum(job['index']['index_seconds'] for job in m['tasks']),
        'selection_seconds':sum(job['selection']['selection_seconds'] for job in m['tasks']),
        'scope':'Measured once during frozen preparation and charged to batch-slice; source I/O and general controller wall overhead are not isolated. Full collection wall time is reported separately.'}
    out={'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'source_sha256':digest(Path(__file__).read_bytes()),
        'metadata_verification':meta,'independent_public_patch_replays':sum(len(c['calls']) for r in rows for c in r['conditions'].values()),
        'independent_terminal_artifacts_replayed':60,'independent_member_suites_replayed':96,
        'model_calls_by_policy':counts,'correct_members':correct,'correct_whole_jobs':whole,'paired_member_cells':dict(cells),'by_file':by_file,
        'total_tokens':token,'uncached_input_plus_output':uncached,'contrasts':contrasts,'candidate_gate_passed':gate,
        'selector_controller_telemetry':controller,'unique_case_inputs_within_member':unique_inputs,
        'rows':rows,'scope':'Separate AST-splice reconstruction, every public patch replay, every final member suite, direct token/score counts and independently checked zero-harm threshold. Deliberately reused32-function controlled benchmark; no new-task/population/native/deployed/debit/novelty claim.'}
    runner.write_new(d/'independent_audit.json',out)
    return {k:v for k,v in out.items() if k not in ('rows','unique_case_inputs_within_member')}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);a=p.parse_args();print(json.dumps(audit(a.run),indent=2))

"""A separately frozen authored-context probe, not natural model failures."""
from collections import Counter, deque, defaultdict
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from itertools import combinations_with_replacement
from pathlib import Path
import argparse
import json
import os
import random
import re
import time

from . import tasks as natural, analysis
from ..inspectable_repair import runner, client, math_tasks
from ..inspectable_repair.tasks import INSTRUCTION, FEEDBACK
from ..inspectable_math_batch.batch import recoverable
from ..rollback_pilot.records import digest, strict_loads, wire

ARMS=("correct_frame","wrong_frame","answer_only","remove")
SEED=2026101902
PROTOCOL=Path(__file__).with_name("PROTOCOL_FRAME_PROBE.md")


def weak_count(n,k,m,r):
    offset=k*(k-1)//2
    return sum((sum(s)+offset)%m==r for s in combinations_with_replacement(range(1,n-k+2),k))


def weak_dp(n,k,m,r):
    states={(0,0):1}
    for value in range(1,n-k+2):
        following=defaultdict(int)
        for (size,remainder),count in states.items():
            for multiplicity in range(k-size+1):
                following[size+multiplicity,(remainder+value*multiplicity)%m]+=count
        states=following
    return states.get((k,(r-k*(k-1)//2)%m),0)


def generate(excluded):
    rng=random.Random(SEED)
    pool=[]
    excluded_equal=[]
    for n in range(10,17):
        for modulus in range(5,10):
            for residue in range(modulus):
                prompt=(f"How many 4-element subsets S of {{1,2,...,{n}}} satisfy BOTH conditions?\n"
                    "No two elements of S are consecutive integers.\n"
                    f"The sum of the elements of S is congruent to {residue} modulo {modulus}.\n"
                    "Each unordered subset is counted once.\nReturn the exact count as an integer string in answer.")
                if prompt in excluded:
                    continue
                expected,certificate=natural.independent(prompt)
                wrong=weak_count(n,4,modulus,residue)
                if wrong!=weak_dp(n,4,modulus,residue):
                    raise ValueError("Independent weak-coordinate count mismatch")
                if str(wrong)==expected:
                    excluded_equal.append(dict(n=n,modulus=modulus,residue=residue))
                    continue
                t=math_tasks._task("subsets",1,len(pool)+1,dict(n=n,k=4,modulus=modulus,residue=residue),prompt)
                if math_tasks.oracle(t)[0]!=expected:
                    raise ValueError("Independent true oracle mismatch")
                t.update(authored_wrong_answer=str(wrong),pre_live_certificate={"expected":expected,**certificate})
                pool.append(t)
    rng.shuffle(pool)
    cohort=pool[:48]
    if len(cohort)!=48:
        raise ValueError("Fresh parameter pool exhausted")
    orders=[]
    for _ in range(12):
        base=list(ARMS);rng.shuffle(base)
        block=[base[i:]+base[:i] for i in range(4)];rng.shuffle(block);orders.extend(block)
    for i,t in enumerate(cohort,1):
        t.update(id=f"frame-{i:03d}",suite="frame-probe-v1",arm_order=orders[i-1])
    return cohort,{"available_pool":len(pool),"equal_count_exclusions":excluded_equal}


def render(task,arm):
    if arm not in ARMS:
        raise ValueError("Unknown frame arm")
    d=task["data"]
    explanation=None
    if arm in ("correct_frame","wrong_frame"):
        relation="<" if arm=="correct_frame" else "<="
        kind="distinct" if arm=="correct_frame" else "repeated"
        explanation=(f"List the chosen elements as x1 < x2 < x3 < x4 and set yi = xi - (i-1). "
            f"Then 1 <= y1 {relation} y2 {relation} y3 {relation} y4 <= {d['n']-3}, so count {kind} transformed values. "
            f"The sum condition becomes sum(yi) congruent to {(d['residue']-6)%d['modulus']} modulo {d['modulus']}.")
    return wire({"instruction":INSTRUCTION,"task":task["prompt"],"feedback":FEEDBACK,
        "failed_attempt":{"answer":task["authored_wrong_answer"] if arm!="remove" else None,"explanation":explanation}})


def prepare(folder,checked=None,fixture=False):
    folder=Path(folder)
    if folder.exists(): raise ValueError("New probe directory required")
    if not fixture and (not checked or checked.get("audit_passed") is not True or (checked.get("model"),checked.get("effort"),checked.get("model_listed"))!=(client.MODEL,client.EFFORT,True)):
        raise ValueError("Fresh matching preflight required")
    excluded,bindings=set(),{}
    results=runner.ROOT/"experiments/dependency_memory/results"
    paths=sorted(set(results.glob("inspectable_*/manifest.json"))|set(results.glob("explanation_ablation_*/manifest.json")))
    for path in paths:
        m=runner.read(path)
        if m["evidence_kind"]=="model":
            excluded.update(t["prompt"] for t in m["tasks"])
            bindings[path.relative_to(runner.ROOT).as_posix()]=digest(path.read_bytes())
    cohort,exclusions=generate(excluded)
    sources=runner.source_bindings(PROTOCOL)
    for path in Path(__file__).parent.glob("*.py"):
        sources[path.relative_to(runner.ROOT).as_posix()]=digest(path.read_bytes())
    m=dict(schema_version=1,suite="frame-probe-v1",id=folder.name,title="Strict versus weak derivation · authored-context probe",
        created_utc=runner.now(),evidence_kind="fixture" if fixture else "model",context_kind="authored_counterfactual_failed_attempt",model=client.MODEL,effort=client.EFFORT,
        seed=SEED,task_count=48,max_calls=192,workers=8,tasks=cohort,tasks_sha256=digest(wire(cohort)),source_bindings=sources,
        preflight=checked,exclusion_manifests=bindings,exclusions=exclusions,protocol=PROTOCOL.read_text(encoding="utf-8"),
        limitations=["Authored incorrect records, not naturally generated failed attempts.","One selected mathematical framing error and Core parameter ranges; no population or native-compaction claim.","Private reasoning and provider internals unobserved; revision, sampling seed and subscription debit unavailable."])
    folder.mkdir(parents=True)
    for relative in sources:
        dst=folder/"source"/relative;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/"manifest.json",m)
    runner.write_new(folder/"manifest.sha256.json",{"sha256":digest((folder/"manifest.json").read_bytes())})
    return m


def receive(transport,task,arm):
    request=render(task,arm)
    c=dict(call_id=task["id"]+"--"+arm,task_id=task["id"],stage=arm,request=request,started_utc=runner.now())
    start=time.monotonic()
    try:
        response=transport.generate(request)
        c.update(response,status="received",grade=math_tasks.grade(task,response["text"]))
    except Exception as error:
        detail={"error_type":type(error).__name__}
        if isinstance(error,client.ProtocolError):
            try:
                safe=strict_loads(str(error))
                if type(safe) is dict and set(safe)<={"reason_code","rpc_method","rpc_numeric_code","observation"}:detail.update(safe)
            except ValueError: pass
        c.update(status="unknown",error=detail)
    c["elapsed_seconds"]=round(time.monotonic()-start,4)
    return c


def summarize(m,calls,events):
    rows={}
    for arm in ARMS:
        received=[c for c in calls.values() if c['stage']==arm and c['status']=='received']
        rows[arm]={"correct":sum(c['grade']['correct'] for c in received),"received":len(received),"missing":48-len(received),"invalid":sum(c['grade']['status']=='invalid' for c in received),"matches_authored_wrong":sum(c['grade'].get('answer')==next(t['authored_wrong_answer'] for t in m['tasks'] if t['id']==c['task_id']) for c in received)}
    primary=analysis.contrast(m['tasks'],calls,'correct_frame','wrong_frame')
    primary['candidate_effect']=bool(primary['complete_pairs']>=40 and primary['effect'] is not None and primary['effect']>=.20 and primary['conservative_p']<=.05 and primary['completion_bounds'][0]>0)
    known=[c for c in calls.values() if c['status']=='received']
    return {"admissions":sum(e['type']=='admitted' for e in events),"known_calls":len(known),"unknown_calls":len(calls)-len(known),"arms":rows,"primary":primary,
        "secondary_descriptive":[analysis.contrast(m['tasks'],calls,a,b) for a,b in (('wrong_frame','answer_only'),('correct_frame','answer_only'),('answer_only','remove'))],
        "usage":{k:sum(c.get('usage',{}).get(k,0) for c in known) for k in ('input_tokens','cached_input','output','reasoning')},"summed_call_seconds":sum(c.get('elapsed_seconds',0) for c in calls.values())}


def run(folder,transport=None):
    folder=Path(folder);m=runner.check_bundle(folder,current=True)
    if (folder/'run.lock').exists() or runner.journal(folder):raise ValueError('Started probe cannot restart')
    for relative,expected in m['exclusion_manifests'].items():
        if digest((runner.ROOT/relative).read_bytes())!=expected:raise ValueError('Exclusion manifest changed')
    with (folder/'run.lock').open('x',encoding='utf-8') as f:f.write(str(os.getpid()))
    transport=transport or client.Transport(m['preflight'],runner.ROOT/'tmp/frame-probe-live')
    events=folder/'events.jsonl';runner.append(events,{'type':'started','at':runner.now()})
    queue=deque((t,0) for t in m['tasks']);calls={};pending={};admitted=errors=0;halt=False;start=time.monotonic()
    with ThreadPoolExecutor(max_workers=8) as pool:
        while queue or pending:
            while queue and len(pending)<8 and not halt:
                task,index=queue.popleft();arm=task['arm_order'][index]
                if admitted>=192:raise ValueError('Probe cap exceeded')
                runner.append(events,{'type':'admitted','call_id':task['id']+'--'+arm,'request_sha256':digest(render(task,arm)),'at':runner.now()});admitted+=1
                pending[pool.submit(receive,transport,task,arm)]=(task,index)
            if not pending:break
            done,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in sorted(done,key=lambda f:pending[f][0]['id']):
                task,index=pending.pop(future);c=future.result();path=folder/'calls'/(c['call_id']+'.json')
                runner.write_new(path,c);calls[c['call_id']]=c
                runner.append(events,{'type':c['status'],'call_id':c['call_id'],'receipt_sha256':digest(path.read_bytes()),'at':runner.now()})
                if c['status']=='unknown':errors+=1;halt |= not recoverable(c) or errors>=10
                print(wire({'call':c['call_id'],'status':c['status'],'admissions':admitted}),flush=True)
                if not halt and index<3:queue.appendleft((task,index+1))
    runner.append(events,{'type':'stopped' if halt else 'completed_with_gaps' if errors else 'completed','at':runner.now()})
    result=summarize(m,calls,runner.journal(folder));result['collection_wall_seconds']=round(time.monotonic()-start,4)
    runner.write_new(folder/'analysis.json',result);runner.write_new(folder/'verification.json',verify(folder))
    return result


def verify(folder):
    folder=Path(folder);m=runner.check_bundle(folder);calls=runner.receipts(folder);events=runner.journal(folder)
    admitted={};completed={};active=peak=errors=0;halt=False
    for index,e in enumerate(events):
        if e['type']=='admitted':
            if halt or e['call_id'] in admitted:raise ValueError('Duplicate or post-stop admission')
            admitted[e['call_id']]=(index,e);active+=1;peak=max(peak,active)
        elif e['type'] in {'received','unknown'}:
            if e['call_id'] not in admitted or e['call_id'] in completed:raise ValueError('Unmatched completion')
            completed[e['call_id']]=(index,e);active-=1
            if e['type']=='unknown':errors+=1;halt |= not recoverable(calls[e['call_id']]) or errors>=10
    if active or peak>8 or len(admitted)>192 or set(calls)!=set(admitted) or set(calls)!=set(completed):raise ValueError('Admission reconciliation or cap failed')
    for t in m['tasks']:
        expected,cert=natural.independent(t['prompt']);d=t['data']
        if expected!=math_tasks.oracle(t)[0] or int(t['authored_wrong_answer'])!=weak_dp(d['n'],4,d['modulus'],d['residue']) or expected==t['authored_wrong_answer']:raise ValueError('Oracle or authored record mismatch')
        actual=[i for i in admitted if i.startswith(t['id']+'--')];schedule=[t['id']+'--'+a for a in t['arm_order']]
        if actual!=schedule[:len(actual)] or (events[-1]['type']!='stopped' and actual!=schedule):raise ValueError('Frozen arm order changed')
        if any(completed[a][0]>=admitted[b][0] for a,b in zip(actual,actual[1:])):raise ValueError('Overlapping task requests')
        for identity in actual:
            c=calls[identity]
            if c['request']!=render(t,c['stage']) or digest(c['request'])!=admitted[identity][1]['request_sha256'] or digest((folder/'calls'/(identity+'.json')).read_bytes())!=completed[identity][1]['receipt_sha256']:raise ValueError('Request or receipt changed')
            if c['status']!=completed[identity][1]['type']:raise ValueError('Disposition mismatch')
            if c['status']!='received':continue
            try:
                v=strict_loads(c['text']);valid=(type(v) is dict and set(v)=={'answer','explanation'} and all(type(x) is str for x in v.values()) and len(c['text'].encode())<=8192 and re.fullmatch(r'(?:0|[1-9][0-9]{0,29})',v['answer']) is not None);correct=bool(valid and v['answer']==expected)
            except (ValueError,KeyError,TypeError):valid=correct=False
            if c['grade']['expected']!=expected or c['grade']['status']!=('correct' if correct else 'incorrect' if valid else 'invalid'):raise ValueError('Independent grade mismatch')
            if m['evidence_kind']=='model':
                meta=c['metadata'];inv=meta['mcp_inventory'];items=meta.get('protocol_observation',{}).get('item_counts',{})
                if (meta.get('requested_model'),meta.get('session_model'),meta.get('effort'))!=(m['model'],m['model'],m['effort']) or not inv.get('complete_inventory') or any(inv.get(k)!=0 for k in ('tool_count','resource_count','resource_template_count')) or not items or set(items)-{'userMessage','reasoning','agentMessage'}:raise ValueError('Model or information channel mismatch')
    return {'passed':True,'verified_utc':runner.now(),'admissions_reconciled':len(calls),'received_regraded':sum(c['status']=='received' for c in calls.values()),'unknown':errors,'peak_in_flight':peak,'new_model_calls':0}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=('prepare','run','verify'));p.add_argument('--run',type=Path,required=True);p.add_argument('--preflight',type=Path);a=p.parse_args()
    if a.command=='prepare':
        m=prepare(a.run,runner.read(a.preflight));result={k:m[k] for k in ('id','task_count','max_calls','workers')}
    elif a.command=='run':result=run(a.run)
    else:result=verify(a.run)
    print(json.dumps(result,indent=2))

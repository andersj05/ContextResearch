"""One separately frozen continuation of never-admitted natural repair identities."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
from pathlib import Path
import argparse
import json
import os
import re
import time

from . import study,tasks
from ..inspectable_repair import runner,client
from ..inspectable_math_batch.batch import recoverable
from ..rollback_pilot.records import digest,strict_loads,wire

PROTOCOL=Path(__file__).with_name('PROTOCOL_CONTINUATION.md')


def gap_allowed(c):
    if recoverable(c):return True
    e=c.get('error',{});o=e.get('observation',{})
    return bool(c.get('status')=='unknown' and e.get('error_type')=='ProtocolError' and e.get('reason_code')=='appserver_timeout' and
        not o.get('server_error_codes') and o.get('item_counts') and
        not set(o['item_counts'])-{'userMessage','reasoning','agentMessage'})


def pending_plan(m,prior):
    partial=[];untouched=[];schedule={}
    for t in m['tasks']:
        arms=m['schedule'].get(t['id'],[])
        remaining=[a for a in arms if t['id']+'--'+a not in prior]
        if not remaining:continue
        schedule[t['id']]=remaining
        (partial if len(remaining)<len(arms) else untouched).append(t['id'])
    return partial+untouched,schedule


def original_calls(m):
    for relative,expected in m['interrupted_bindings'].items():
        if digest((runner.ROOT/relative).read_bytes())!=expected:
            raise ValueError('Interrupted repair evidence changed')
    prior=runner.receipts(runner.ROOT/m['interrupted_directory'])
    if len(prior)!=m['interrupted_admissions']:raise ValueError('Parent count changed')
    return prior


def prepare(folder,parent,checked=None,fixture=False):
    study.matching(checked,fixture)
    folder,parent=Path(folder).resolve(),Path(parent).resolve()
    original=runner.check_bundle(parent);study.verify(parent)
    if original['phase']!='repairs' or original.get('administrative_continuation') or runner.journal(parent)[-1]['type']!='stopped':
        raise ValueError('Only a terminal stopped original repair allocation may continue')
    prior=runner.receipts(parent)
    if not fixture and (len(prior)!=116 or sum(c['status']=='unknown' for c in prior.values())!=1 or
            prior.get('natural-L3-075--remove',{}).get('error',{}).get('reason_code')!='appserver_timeout'):
        raise ValueError('Actual interruption boundary changed')
    order,schedule=pending_plan(original,prior)
    count=sum(map(len,schedule.values()))
    if count+len(prior)!=original['max_calls']:raise ValueError('Fixed repair cap changed')
    paths=[parent/n for n in ('manifest.json','events.jsonl','analysis.json','verification.json')]
    if (parent/'pre_repair_screen_review.json').exists():paths.append(parent/'pre_repair_screen_review.json')
    paths.extend((parent/'calls').glob('*.json'))
    sources=runner.source_bindings(PROTOCOL)
    sources[study.PROTOCOL.relative_to(runner.ROOT).as_posix()]=digest(study.PROTOCOL.read_bytes())
    for path in Path(__file__).parent.glob('*.py'):sources[path.relative_to(runner.ROOT).as_posix()]=digest(path.read_bytes())
    m={**original,'id':folder.name,'created_utc':runner.now(),'administrative_continuation':True,
        'title':original['title']+' · post-timeout administrative continuation',
        'evidence_kind':'fixture' if fixture else 'model','preflight':checked,
        'source_bindings':sources,'protocol':PROTOCOL.read_text(encoding='utf-8'),
        'interrupted_directory':parent.relative_to(runner.ROOT).as_posix(),
        'interrupted_bindings':{p.relative_to(runner.ROOT).as_posix():digest(p.read_bytes()) for p in paths},
        'interrupted_admissions':len(prior),'original_max_calls':original['max_calls'],
        'historical_unknowns':sum(c['status']=='unknown' for c in prior.values()),
        'pending_task_order':order,'pending_schedule':schedule,'max_calls':count}
    if folder.exists():raise ValueError('New immutable continuation directory required')
    folder.mkdir(parents=True)
    for relative in sources:
        target=folder/'source'/relative;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/'manifest.json',m)
    runner.write_new(folder/'manifest.sha256.json',{'sha256':digest((folder/'manifest.json').read_bytes())})
    return m


def run(folder,transport=None):
    folder=Path(folder);m=runner.check_bundle(folder,current=True)
    prior=original_calls(m);initials=study.parent_calls(m)
    if (folder/'run.lock').exists() or runner.journal(folder):raise ValueError('Started continuation cannot restart')
    if pending_plan(m,prior)!=(m['pending_task_order'],m['pending_schedule']):raise ValueError('Pending schedule changed')
    with (folder/'run.lock').open('x',encoding='utf-8') as f:f.write(str(os.getpid()))
    transport=transport or client.Transport(m['preflight'],runner.ROOT/'tmp/natural-derivation-continuation-live')
    cohort={t['id']:t for t in m['tasks']};schedule=m['pending_schedule']
    queue=deque((cohort[identity],0) for identity in m['pending_task_order'])
    calls={};pending={};events=folder/'events.jsonl'
    runner.append(events,{'type':'started','at':runner.now()})
    admitted=errors=0;halt=False;start=time.monotonic()
    with ThreadPoolExecutor(max_workers=8) as pool:
        while queue or pending:
            while queue and len(pending)<8 and not halt:
                t,index=queue.popleft();stage=schedule[t['id']][index];identity=t['id']+'--'+stage
                if identity in prior or identity in calls or admitted>=m['max_calls']:raise ValueError('Duplicate identity or cap exceeded')
                request=tasks.render(t,stage,initials[t['id']+'--initial'],m['decisions'][t['id']])
                runner.append(events,{'type':'admitted','call_id':identity,'request_sha256':digest(request),'at':runner.now()});admitted+=1
                pending[pool.submit(study.receive,transport,t,stage,initials[t['id']+'--initial'],m['decisions'][t['id']])]=(t,index)
            if not pending:break
            done,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in sorted(done,key=lambda f:pending[f][0]['id']):
                t,index=pending.pop(future);c=future.result();path=folder/'calls'/(c['call_id']+'.json')
                runner.write_new(path,c);calls[c['call_id']]=c
                runner.append(events,{'type':c['status'],'call_id':c['call_id'],'receipt_sha256':digest(path.read_bytes()),'at':runner.now()})
                if c['status']=='unknown':errors+=1;halt |= not gap_allowed(c) or errors+m['historical_unknowns']>=10
                print(wire({'call':c['call_id'],'status':c['status'],'continuation_admissions':admitted,
                    'continuation_received':sum(v['status']=='received' for v in calls.values()),
                    'continuation_unknown':errors,'cumulative_unknown':errors+m['historical_unknowns']}),flush=True)
                if not halt and index+1<len(schedule[t['id']]):queue.appendleft((t,index+1))
    runner.append(events,{'type':'stopped' if halt else 'completed_with_gaps' if errors+m['historical_unknowns'] else 'completed','at':runner.now()})
    result=study.summarize(m,{**prior,**calls},initials)
    wall=round(time.monotonic()-start,4)
    result.update(administrative_amendment=True,interrupted_admissions=len(prior),
        continuation_admissions=len(calls),continuation_unknown=errors,continuation_wall_seconds=wall,
        collection_wall_seconds=runner.read(runner.ROOT/m['interrupted_directory']/'analysis.json')['collection_wall_seconds']+wall)
    runner.write_new(folder/'analysis.json',result);runner.write_new(folder/'verification.json',verify(folder))
    return result


def verify(folder):
    folder=Path(folder);m=runner.check_bundle(folder)
    prior=original_calls(m);initials=study.parent_calls(m)
    parent_check=study.verify(runner.ROOT/m['interrupted_directory'])
    calls=runner.receipts(folder);events=runner.journal(folder)
    if set(prior)&set(calls) or set(initials)&set(calls):raise ValueError('Repeated parent identity')
    order,schedule=pending_plan(m,prior)
    if (order,schedule)!=(m['pending_task_order'],m['pending_schedule']):raise ValueError('Pending allocation changed')
    cohort={t['id']:t for t in m['tasks']};queue=deque((cohort[i],0) for i in order)
    active={};admissions={};completions={};peak=errors=0;halt=False
    for e in events:
        if e['type']=='admitted':
            if halt or not queue:raise ValueError('Post-stop or extra admission')
            t,index=queue.popleft();identity=t['id']+'--'+schedule[t['id']][index]
            if identity!=e['call_id'] or identity in prior or identity in admissions:raise ValueError('Identity/order mismatch')
            request=tasks.render(t,schedule[t['id']][index],initials[t['id']+'--initial'],m['decisions'][t['id']])
            if calls[identity]['request']!=request or digest(request)!=e['request_sha256']:raise ValueError('Actor input changed')
            admissions[identity]=e;active[identity]=(t,index);peak=max(peak,len(active))
        elif e['type'] in {'received','unknown'}:
            identity=e['call_id']
            if identity not in active or identity in completions:raise ValueError('Unmatched completion')
            t,index=active.pop(identity);c=calls[identity];completions[identity]=e
            if c['status']!=e['type'] or digest((folder/'calls'/(identity+'.json')).read_bytes())!=e['receipt_sha256']:
                raise ValueError('Receipt integrity mismatch')
            if c['status']=='unknown':errors+=1;halt |= not gap_allowed(c) or errors+m['historical_unknowns']>=10
            if not halt and index+1<len(schedule[t['id']]):queue.appendleft((t,index+1))
    if active or set(calls)!=set(admissions) or set(calls)!=set(completions) or peak>8 or len(calls)>m['max_calls'] or len(calls)+len(prior)>m['original_max_calls']:
        raise ValueError('Reconciliation/cap failure')
    if not events or events[0]['type']!='started' or events[-1]['type'] not in {'completed','completed_with_gaps','stopped'}:
        raise ValueError('Nonterminal continuation')
    if events[-1]['type']!='stopped' and (queue or halt):raise ValueError('Unsent work labeled complete')
    checked=0;truth={}
    for identity,c in calls.items():
        if c['status']!='received':continue
        t=cohort[c['task_id']]
        if t['id'] not in truth:truth[t['id']]=tasks.independent(t['prompt'])[0]
        expected=truth[t['id']]
        try:
            v=strict_loads(c['text']);valid=(type(v) is dict and set(v)=={'answer','explanation'} and all(type(x) is str for x in v.values()) and len(c['text'].encode('utf-8'))<=8192 and re.fullmatch(r'(?:0|[1-9][0-9]{0,29})',v['answer']) is not None)
            correct=bool(valid and v['answer']==expected)
        except (ValueError,KeyError,TypeError):valid=correct=False
        if c['grade']!=tasks.grade(t,c['text']) or c['grade']['expected']!=expected or c['grade']['status']!=('correct' if correct else 'incorrect' if valid else 'invalid'):
            raise ValueError('Independent regrading mismatch')
        if m['evidence_kind']=='model':
            meta=c['metadata'];inv=meta['mcp_inventory'];items=meta.get('protocol_observation',{}).get('item_counts',{})
            if (meta.get('requested_model'),meta.get('session_model'),meta.get('effort'))!=(m['model'],m['model'],m['effort']) or not inv.get('complete_inventory') or any(inv.get(k)!=0 for k in ('tool_count','resource_count','resource_template_count')) or not items or set(items)-{'userMessage','reasoning','agentMessage'}:
                raise ValueError('Model/information channel mismatch')
        checked+=1
    return {'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'continuation_admissions':len(calls),
        'cumulative_repair_admissions':len(prior)+len(calls),'received_regraded':checked+parent_check['received_regraded'],
        'historical_unknowns':m['historical_unknowns'],'continuation_unknowns':errors,'peak_in_flight':peak,'duplicate_identities':0}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=('prepare','run','verify'))
    p.add_argument('--run',type=Path,required=True);p.add_argument('--parent',type=Path);p.add_argument('--preflight',type=Path)
    a=p.parse_args()
    if a.command=='prepare':
        m=prepare(a.run,a.parent,runner.read(a.preflight));r={k:m[k] for k in ('id','interrupted_admissions','max_calls','original_max_calls','historical_unknowns')}
    elif a.command=='run':r=run(a.run)
    else:r=verify(a.run)
    print(json.dumps(r,indent=2))

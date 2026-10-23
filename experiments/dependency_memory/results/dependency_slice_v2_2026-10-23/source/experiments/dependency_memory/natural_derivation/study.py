"""Two frozen phases, append-only coordinator, no resending admitted identities."""
from collections import Counter,deque
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
from pathlib import Path
import os
import time
import re

from . import tasks,screen
from ..inspectable_repair import runner,client
from ..inspectable_math_batch.batch import recoverable
from ..inspectable_explanation import analysis as paired
from ..rollback_pilot.records import digest,strict_loads,wire

PROTOCOL=Path(__file__).with_name('PROTOCOL.md')


def matching(checked,fixture):
    if not fixture and (not checked or checked.get('audit_passed') is not True or
            (checked.get('model'),checked.get('effort'),checked.get('model_listed'))!=(client.MODEL,client.EFFORT,True)):
        raise ValueError('Fresh matching model/effort preflight required')


def save_bundle(folder,m):
    folder=Path(folder)
    if folder.exists():raise ValueError('New immutable allocation directory required')
    sources=runner.source_bindings(PROTOCOL)
    for path in Path(__file__).parent.glob('*.py'):sources[path.relative_to(runner.ROOT).as_posix()]=digest(path.read_bytes())
    m.update(source_bindings=sources,protocol=PROTOCOL.read_text(encoding='utf-8'))
    folder.mkdir(parents=True)
    for relative in sources:
        dst=folder/'source'/relative;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/'manifest.json',m)
    runner.write_new(folder/'manifest.sha256.json',{'sha256':digest((folder/'manifest.json').read_bytes())})
    return m


def prepare_initials(folder,checked=None,fixture=False):
    matching(checked,fixture)
    root=runner.ROOT/'experiments/dependency_memory/results'
    excluded=set();exclusions={}
    paths=set(root.glob('inspectable_*/manifest.json'))|set(root.glob('explanation_ablation_*/manifest.json'))|set(root.glob('frame_probe_*/manifest.json'))
    for path in sorted(paths):
        m=runner.read(path)
        if m['evidence_kind']=='model':
            excluded.update(t['prompt'] for t in m['tasks'])
            exclusions[path.relative_to(runner.ROOT).as_posix()]=digest(path.read_bytes())
    cohort=tasks.generate(excluded)
    cert=[]
    for t in cohort:
        expected,proof=tasks.independent(t['prompt'])
        if expected!=tasks.oracle(t)[0]:raise ValueError('Pre-live independent oracle mismatch')
        cert.append({'task_id':t['id'],'expected':expected,**proof})
    m=dict(schema_version=1,suite='natural-derivation-v1',phase='initials',id=Path(folder).name,
        title='Fresh natural derivation errors · 768 unprompted initials',created_utc=runner.now(),
        evidence_kind='fixture' if fixture else 'model',model=client.MODEL,effort=client.EFFORT,
        seed=tasks.SEED,task_count=768,tasks=cohort,tasks_sha256=digest(wire(cohort)),max_calls=768,
        cumulative_cap=3840,workers=8,preflight=checked,exclusion_manifests=exclusions,
        limitations=['One authored task family; natural means unprompted model-generated initial mistakes, not real workflows.',
            'Conservative local frame screen has incomplete coverage and does not certify entire explanations.',
            'Visible text edits, not private reasoning or native compaction. Provider revision, seed and actual debit unavailable.'])
    save_bundle(folder,m)
    runner.write_new(Path(folder)/'pre_live_oracles.json',{'passed':True,'tasks_checked':768,'new_model_calls':0,'tasks':cert})
    return m


def parent_calls(m):
    if m['phase']=='initials':return {}
    for relative,expected in m['parent_bindings'].items():
        if digest((runner.ROOT/relative).read_bytes())!=expected:raise ValueError('Frozen initial evidence changed')
    return runner.receipts(runner.ROOT/m['parent_directory'])


def prepare_repairs(folder,parent,checked=None,fixture=False):
    matching(checked,fixture);parent=Path(parent).resolve();p=runner.check_bundle(parent)
    verify(parent)
    if p['phase']!='initials' or runner.journal(parent)[-1]['type'] not in {'completed','completed_with_gaps'}:
        raise ValueError('Only a completed initial phase can admit repairs')
    previous=runner.receipts(parent);decisions={};schedule={}
    for t in p['tasks']:
        c=previous.get(t['id']+'--initial',{})
        if c.get('grade',{}).get('status')!='incorrect':continue
        v=strict_loads(c['text']);s=screen.inspect(t,v['explanation'])
        decisions[t['id']]=s
        schedule[t['id']]=[a for a in t['arm_order'] if a!='frame_fixed' or s['eligible']]
    count=sum(map(len,schedule.values()))
    if count>3072 or len(previous)+count>3840:raise ValueError('Cumulative cap exceeded')
    paths=[parent/'manifest.json',parent/'events.jsonl',*(parent/'calls').glob('*.json')]
    m={**p,'phase':'repairs','id':Path(folder).name,'created_utc':runner.now(),
        'title':'Natural failed records · original versus local frame edit and removal controls',
        'preflight':checked,'evidence_kind':'fixture' if fixture else 'model','max_calls':count,
        'parent_directory':parent.relative_to(runner.ROOT).as_posix(),
        'parent_bindings':{f.relative_to(runner.ROOT).as_posix():digest(f.read_bytes()) for f in paths},
        'decisions':decisions,'schedule':schedule,'parent_admissions':len(previous)}
    return save_bundle(folder,m)


def receive(transport,task,stage,initial=None,decision=None):
    text=tasks.render(task,stage,initial,decision)
    c=dict(call_id=task['id']+'--'+stage,task_id=task['id'],stage=stage,request=text,started_utc=runner.now())
    start=time.monotonic()
    try:
        reply=transport.generate(text);c.update(reply,status='received',grade=tasks.grade(task,reply['text']))
    except Exception as error:
        detail={'error_type':type(error).__name__}
        if isinstance(error,client.ProtocolError):
            try:
                value=strict_loads(str(error))
                if type(value) is dict and set(value)<={'reason_code','rpc_method','rpc_numeric_code','observation'}:detail.update(value)
            except ValueError:pass
        c.update(status='unknown',error=detail)
    c['elapsed_seconds']=round(time.monotonic()-start,4)
    return c


def run(folder,transport=None):
    folder=Path(folder);m=runner.check_bundle(folder,current=True);previous=parent_calls(m)
    if (folder/'run.lock').exists() or runner.journal(folder):raise ValueError('Started phase cannot restart')
    for relative,expected in m['exclusion_manifests'].items():
        if digest((runner.ROOT/relative).read_bytes())!=expected:raise ValueError('Exclusion source changed')
    with (folder/'run.lock').open('x',encoding='utf-8') as f:f.write(str(os.getpid()))
    transport=transport or client.Transport(m['preflight'],runner.ROOT/'tmp/natural-derivation-live')
    schedule={t['id']:['initial'] for t in m['tasks']} if m['phase']=='initials' else m['schedule']
    queue=deque((t,0) for t in m['tasks'] if t['id'] in schedule);pending={};calls={}
    events=folder/'events.jsonl';runner.append(events,{'type':'started','at':runner.now()})
    admitted=errors=0;halt=False;start=time.monotonic()
    with ThreadPoolExecutor(max_workers=8) as pool:
        while queue or pending:
            while queue and len(pending)<8 and not halt:
                t,index=queue.popleft();stage=schedule[t['id']][index];identity=t['id']+'--'+stage
                if identity in previous or admitted>=m['max_calls']:raise ValueError('Duplicate original identity or cap exceeded')
                initial=previous.get(t['id']+'--initial');decision=m.get('decisions',{}).get(t['id'])
                request=tasks.render(t,stage,initial,decision)
                runner.append(events,{'type':'admitted','call_id':identity,'request_sha256':digest(request),'at':runner.now()});admitted+=1
                pending[pool.submit(receive,transport,t,stage,initial,decision)]=(t,index)
            if not pending:break
            done,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in sorted(done,key=lambda f:pending[f][0]['id']):
                t,index=pending.pop(future);c=future.result();path=folder/'calls'/(c['call_id']+'.json')
                runner.write_new(path,c);calls[c['call_id']]=c
                runner.append(events,{'type':c['status'],'call_id':c['call_id'],'receipt_sha256':digest(path.read_bytes()),'at':runner.now()})
                if c['status']=='unknown':errors+=1;halt |= not recoverable(c) or errors>=10
                print(wire({'call':c['call_id'],'status':c['status'],'admissions':admitted,'received':sum(v['status']=='received' for v in calls.values()),'unknown':errors}),flush=True)
                if not halt and index+1<len(schedule[t['id']]):queue.appendleft((t,index+1))
    runner.append(events,{'type':'stopped' if halt else 'completed_with_gaps' if errors else 'completed','at':runner.now()})
    result=summarize(m,calls,previous);result['collection_wall_seconds']=round(time.monotonic()-start,4)
    runner.write_new(folder/'analysis.json',result);runner.write_new(folder/'verification.json',verify(folder))
    return result


def summarize(m,calls,previous):
    originals=calls if m['phase']=='initials' else previous
    known=[c for c in originals.values() if c['status']=='received']
    failures=[t for t in m['tasks'] if originals.get(t['id']+'--initial',{}).get('grade',{}).get('status')=='incorrect']
    out={'phase':m['phase'],'admissions':len(calls),'known_calls':sum(c['status']=='received' for c in calls.values()),
        'unknown_calls':sum(c['status']=='unknown' for c in calls.values()),'initial_known':len(known),
        'initial_correct':sum(c['grade']['correct'] for c in known),'initial_invalid':sum(c['grade']['status']=='invalid' for c in known),
        'natural_failures':len(failures)}
    if m['phase']=='repairs':
        target=[t for t in failures if m['decisions'][t['id']]['eligible']]
        arms={}
        for arm in tasks.ARMS:
            selected=target if arm=='frame_fixed' else failures
            received=[calls[t['id']+'--'+arm] for t in selected if calls.get(t['id']+'--'+arm,{}).get('status')=='received']
            arms[arm]={'correct':sum(c['grade']['correct'] for c in received),'received':len(received),'missing':len(selected)-len(received),
                'invalid':sum(c['grade']['status']=='invalid' for c in received),
                'repeated_wrong':sum(c['grade'].get('answer')==previous[c['task_id']+'--initial']['grade']['answer'] for c in received)}
        primary=paired.contrast(target,calls,'frame_fixed','keep')
        primary['replication_candidate']=bool(primary['complete_pairs']>=40 and primary['effect'] is not None and primary['effect']>=.20 and primary['conservative_p']<=.05 and primary['completion_bounds'][0]>0)
        primary['interpretation']='insufficient_certified_pairs' if primary['complete_pairs']<40 else 'candidate' if primary['replication_candidate'] else 'criterion_failed'
        out.update(targeted_errors=len(target),screen_reasons=dict(Counter(d['reason'] for d in m['decisions'].values())),arms=arms,primary=primary,
            controls=[paired.contrast(failures,calls,a,b) for a,b in (('answer_only','keep'),('remove','keep'),('answer_only','remove'))],
            targeted_controls=[paired.contrast(target,calls,a,b) for a,b in (('answer_only','keep'),('remove','keep'))])
        out['by_arm_position']={str(pos+1):{arm:{
            'eligible':sum(len(m['schedule'][t['id']])>pos and m['schedule'][t['id']][pos]==arm for t in failures),
            'received':sum(len(m['schedule'][t['id']])>pos and m['schedule'][t['id']][pos]==arm and calls.get(t['id']+'--'+arm,{}).get('status')=='received' for t in failures),
            'correct':sum(len(m['schedule'][t['id']])>pos and m['schedule'][t['id']][pos]==arm and calls.get(t['id']+'--'+arm,{}).get('grade',{}).get('correct',False) for t in failures)} for arm in tasks.ARMS} for pos in range(4)}
    received=[c for c in calls.values() if c['status']=='received']
    out['usage']={k:sum(c.get('usage',{}).get(k,0) for c in received) for k in ('input_tokens','cached_input','output','reasoning')}
    out['summed_call_seconds']=sum(c.get('elapsed_seconds',0) for c in calls.values())
    out['by_level']={str(l):{'planned':sum(t['level']==l for t in m['tasks']),
        'initial_known':sum(t['level']==l and originals.get(t['id']+'--initial',{}).get('status')=='received' for t in m['tasks']),
        'initial_correct':sum(t['level']==l and originals.get(t['id']+'--initial',{}).get('grade',{}).get('correct',False) for t in m['tasks']),
        'natural_failures':sum(t['level']==l for t in failures)} for l in (1,2,3)}
    if m['phase']=='repairs':
        for l in (1,2,3):out['by_level'][str(l)]['targeted_errors']=sum(t['level']==l for t in target)
    return out


def verify(folder):
    folder=Path(folder);m=runner.check_bundle(folder);previous=parent_calls(m)
    calls=runner.receipts(folder);events=runner.journal(folder)
    if set(previous)&set(calls):raise ValueError('Repeated initial identity')
    schedule={t['id']:['initial'] for t in m['tasks']} if m['phase']=='initials' else m['schedule']
    cohort={t['id']:t for t in m['tasks']};queue=deque((t,0) for t in m['tasks'] if t['id'] in schedule)
    admissions={};completions={};active={};peak=errors=0;halt=False
    for event in events:
        kind=event['type']
        if kind=='admitted':
            if halt or not queue:raise ValueError('Post-stop or unscheduled admission')
            t,index=queue.popleft();identity=t['id']+'--'+schedule[t['id']][index]
            if identity!=event['call_id'] or identity in admissions or identity in previous:raise ValueError('Duplicate or altered order')
            admissions[identity]=event;active[identity]=(t,index);peak=max(peak,len(active))
        elif kind in {'received','unknown'}:
            identity=event['call_id']
            if identity not in active or identity in completions:raise ValueError('Unmatched completion')
            t,index=active.pop(identity);completions[identity]=event
            if kind=='unknown':errors+=1;halt |= not recoverable(calls[identity]) or errors>=10
            if not halt and index+1<len(schedule[t['id']]):queue.appendleft((t,index+1))
    if active or peak>8 or len(admissions)>m['max_calls'] or set(calls)!=set(admissions) or set(calls)!=set(completions):raise ValueError('Accounting/cap mismatch')
    if events[-1]['type'] in {'completed','completed_with_gaps'} and (queue or halt):raise ValueError('Unsent work labeled complete')
    checked=0;truth={}
    if m['phase']=='repairs':
        for t in m['tasks']:
            c=previous.get(t['id']+'--initial',{})
            if c.get('grade',{}).get('status')=='incorrect':
                s=screen.inspect(t,strict_loads(c['text'])['explanation'])
                if s!=m['decisions'].get(t['id']):raise ValueError('Post hoc screen/edit changed')
                expected=[a for a in t['arm_order'] if a!='frame_fixed' or s['eligible']]
                if m['schedule'].get(t['id'])!=expected:raise ValueError('Natural failure schedule changed')
            elif t['id'] in m['schedule']:raise ValueError('Repair of non-failure')
    for identity,c in calls.items():
        t=cohort[c['task_id']];stage=c['stage']
        request=tasks.render(t,stage,previous.get(t['id']+'--initial'),m.get('decisions',{}).get(t['id']))
        if c['request']!=request or digest(request)!=admissions[identity]['request_sha256'] or c['status']!=completions[identity]['type'] or digest((folder/'calls'/(identity+'.json')).read_bytes())!=completions[identity]['receipt_sha256']:
            raise ValueError('Request/receipt changed')
        if c['status']!='received':continue
        if t['id'] not in truth:truth[t['id']]=tasks.independent(t['prompt'])[0]
        expected=truth[t['id']]
        if expected!=tasks.oracle(t)[0]:raise ValueError('Independent oracle mismatch')
        try:
            v=strict_loads(c['text']);valid=(type(v) is dict and set(v)=={'answer','explanation'} and all(type(x) is str for x in v.values()) and len(c['text'].encode('utf-8'))<=8192 and re.fullmatch(r'(?:0|[1-9][0-9]{0,29})',v['answer']) is not None)
            correct=bool(valid and v['answer']==expected)
        except (ValueError,KeyError,TypeError):valid=correct=False
        if c['grade']['expected']!=expected or c['grade']['status']!=('correct' if correct else 'incorrect' if valid else 'invalid'):raise ValueError('Independent grade mismatch')
        if m['evidence_kind']=='model':
            meta=c['metadata'];inv=meta['mcp_inventory'];items=meta.get('protocol_observation',{}).get('item_counts',{})
            if (meta.get('requested_model'),meta.get('session_model'),meta.get('effort'))!=(m['model'],m['model'],m['effort']) or not inv.get('complete_inventory') or any(inv.get(k)!=0 for k in ('tool_count','resource_count','resource_template_count')) or not items or set(items)-{'userMessage','reasoning','agentMessage'}:
                raise ValueError('Model/information channel mismatch')
        checked+=1
    return {'passed':True,'verified_utc':runner.now(),'phase':m['phase'],'admissions_reconciled':len(calls),'received_regraded':checked,
        'unknown':errors,'peak_in_flight':peak,'parent_admissions':len(previous),'new_model_calls':0}

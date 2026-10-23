"""Immutable two-phase source-context study, isolated grading, no resends."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
from pathlib import Path
import os
import time

from . import tasks,selector,analysis
from .runtime import ContextRuntime
from ..inspectable_repair import runner,client
from ..rollback_pilot.grading import InfrastructureError
from ..rollback_pilot.records import digest,wire,strict_loads
from ..natural_derivation.continuation import gap_allowed

PROTOCOL=Path(__file__).with_name('PROTOCOL.md')


def prepare(folder,checked,cohort_from=None):
    folder=Path(folder)
    if folder.exists():raise ValueError('New immutable allocation required')
    if not checked.get('audit_passed') or (checked.get('model'),checked.get('effort'),checked.get('model_listed'))!=(client.MODEL,client.EFFORT,True):
        raise ValueError('Fresh matching preflight required')
    inherited=None
    if cohort_from:
        cohort_from=Path(cohort_from).resolve();inherited=runner.check_bundle(cohort_from)
        if any((cohort_from/p).exists() for p in tasks.SEEDS):raise ValueError('Cannot supersede a started model allocation')
        cohort=inherited['tasks']
    else:cohort=tasks.generate('calibration')+tasks.generate('confirmation')
    if len({t['id'] for t in cohort})!=144 or len({selector.sha(t['source']) for t in cohort})!=144:raise ValueError('Duplicate cohort')
    sources=runner.source_bindings(PROTOCOL)
    for p in Path(__file__).parent.glob('*.py'):sources[p.relative_to(runner.ROOT).as_posix()]=digest(p.read_bytes())
    p=runner.ROOT/'scripts/source_context.py';sources[p.relative_to(runner.ROOT).as_posix()]=digest(p.read_bytes())
    m={'schema_version':1,'suite':'dependency-source-context-v1','id':folder.name,'title':'Dependency source-context development',
        'created_utc':runner.now(),'evidence_kind':'model','model':client.MODEL,'effort':client.EFFORT,
        'immutable_model_revision':None,'seeds':tasks.SEEDS,'tasks':cohort,'tasks_sha256':digest(wire(cohort)),
        'max_calls':288,'workers':8,'preflight':checked,'source_bindings':sources,'protocol':PROTOCOL.read_text(encoding='utf-8')}
    if inherited:
        m.update(supersedes_pre_live=cohort_from.relative_to(runner.ROOT).as_posix(),
            superseded_manifest_sha256=digest((cohort_from/'manifest.json').read_bytes()),
            pre_live_change='Same exact144 tasks; contiguous bounded input batches after the first pre-live execution exposed71 oversized suites. Zero model admissions in superseded bundle.')
    folder.mkdir(parents=True)
    for relative in sources:
        dst=folder/'source'/relative;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/'manifest.json',m);runner.write_new(folder/'manifest.sha256.json',{'sha256':digest((folder/'manifest.json').read_bytes())})
    return m


def validate(folder):
    folder=Path(folder);m=runner.check_bundle(folder,current=True);runtime=ContextRuntime();audit=runtime.audit()
    def one(t):
        for test in t['tests']:
            for i,c in enumerate(t['oracle_components'],1):
                key='feature_'+str(i).zfill(2)
                expected=tasks.component.ORACLES[c['family']](test['input'][key],c['policy'])
                if tasks.component.canonical(expected)!=tasks.component.canonical(test['expected'][key]):raise ValueError('Oracle mismatch')
        # Rebuild the index before choosing roots; metadata carries no source text.
        index=selector.index(t['source']);selection=selector.select(index,t['source'],t['roots'])
        for k in ('text','selected_names','fallback_reason','source_sha256','selected_bytes'):
            if selection[k]!=t['selection'][k]:raise ValueError('Nonreproducible selector')
        if bool(selection['fallback_reason'])!=t['dynamic']:raise ValueError('Unexpected fallback stratum')
        f,s=[strict_loads(tasks.render(t,a)) for a in tasks.ARMS]
        f.pop('rules.py');s.pop('rules.py')
        if f!=s:raise ValueError('Non-source actor input differs')
        correct=runtime.check(tasks.baseline(t,True),t['tests'],public=False)
        base=runtime.check(tasks.baseline(t),t['tests'],public=False)
        if correct['score']!=1 or base['score']!=0:raise ValueError('Reference/base execution gate failed: '+t['id'])
        return {'task_id':t['id'],'reference':correct,'defective_base':base,'max_request_bytes':max(len(tasks.render(t,a).encode()) for a in tasks.ARMS)}
    results=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i,row in enumerate(pool.map(one,m['tasks']),1):
            results.append(row)
            if i%16==0:print(wire({'validated':i,'total':len(m['tasks'])}),flush=True)
    out={'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'tasks':results,'runtime':audit,
        'reference_passes':len(results),'defective_base_failures':len(results)}
    runner.write_new(folder/'pre_live_validation.json',out)
    return out


def receive(transport,runtime,t,arm):
    request=tasks.render(t,arm);start=time.monotonic()
    c={'call_id':t['id']+'--'+arm,'task_id':t['id'],'arm':arm,'request':request,'started_utc':runner.now()}
    try:
        reply=transport.generate(request);c.update(reply,status='received')
    except Exception as error:
        detail={'error_type':type(error).__name__}
        if isinstance(error,client.ProtocolError):
            try:
                v=strict_loads(str(error))
                if type(v) is dict and set(v)<={'reason_code','rpc_method','rpc_numeric_code','observation'}:detail.update(v)
            except ValueError:pass
        c.update(status='unknown',error=detail)
    c['generation_seconds']=round(time.monotonic()-start,4)
    grade_start=time.monotonic()
    if c['status']=='received':
        try:
            proposed=tasks.candidate(t,c['text'])
        except (ValueError,SyntaxError,KeyError,TypeError,RecursionError):
            c['grade']={'score':0,'disposition':'invalid_patch'}
        else:
            c['candidate_sha256']=digest(wire(proposed))
            try:c['grade']=runtime.check(proposed,t['tests'],public=False)
            except InfrastructureError as error:c.update(grade=None,grading_error={'error_type':type(error).__name__})
    c['elapsed_seconds']=round(time.monotonic()-start,4)
    c['grading_seconds']=round(time.monotonic()-grade_start,4)
    return c


def run(folder,phase,transport=None,runtime=None):
    folder=Path(folder);m=runner.check_bundle(folder,current=True)
    if m['evidence_kind']!='model' and transport is None:raise ValueError('Fixtures cannot invoke the live model')
    if runner.read(folder/'pre_live_validation.json').get('passed') is not True:raise ValueError('Pre-live execution validation required')
    if phase not in tasks.SEEDS:raise ValueError('Unknown phase')
    if phase=='confirmation':
        verify(folder,'calibration')
        if runner.read(folder/'calibration/analysis.json').get('gate_passed') is not True:raise ValueError('Calibration gate closed')
    phase_dir=folder/phase
    if phase_dir.exists():raise ValueError('Started phase cannot restart')
    runtime=runtime or ContextRuntime();runtime.audit()
    phase_dir.mkdir();(phase_dir/'run.lock').write_text(str(os.getpid()),encoding='utf-8')
    cohort=[t for t in m['tasks'] if t['phase']==phase]
    runner.write_new(phase_dir/'allocation.json',{'parent_manifest_sha256':digest((folder/'manifest.json').read_bytes()),
        'phase':phase,'max_calls':2*len(cohort),'created_utc':runner.now()})
    transport=transport or client.Transport(m['preflight'],runner.ROOT/'tmp/dependency-slice-live')
    queue=deque((t,0) for t in cohort);pending={};calls={};admitted_ids=set();admitted=errors=0;halt=False;start=time.monotonic()
    events=phase_dir/'events.jsonl';runner.append(events,{'type':'started','at':runner.now()})
    history=sum(c['status']=='unknown' for c in runner.receipts(folder/'calibration').values()) if phase=='confirmation' else 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        while queue or pending:
            while queue and len(pending)<8 and not halt:
                t,index=queue.popleft();arm=t['arm_order'][index];identity=t['id']+'--'+arm
                if identity in admitted_ids or admitted>=2*len(cohort):raise ValueError('Duplicate identity or exhausted phase cap')
                admitted_ids.add(identity)
                runner.append(events,{'type':'admitted','call_id':identity,'request_sha256':digest(tasks.render(t,arm)),'at':runner.now()});admitted+=1
                pending[pool.submit(receive,transport,runtime,t,arm)]=(t,index)
            if not pending:break
            done,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in sorted(done,key=lambda f:pending[f][0]['id']):
                t,index=pending.pop(future);c=future.result();path=phase_dir/'calls'/(c['call_id']+'.json')
                runner.write_new(path,c);calls[c['call_id']]=c
                runner.append(events,{'type':c['status'],'call_id':c['call_id'],'receipt_sha256':digest(path.read_bytes()),'at':runner.now()})
                if c['status']=='unknown':errors+=1;halt |= not gap_allowed(c) or errors+history>=10
                halt |= bool(c.get('grading_error'))
                print(wire({'call':c['call_id'],'status':c['status'],'admissions':admitted,
                    'received':sum(v['status']=='received' for v in calls.values()),'unknown':errors}),flush=True)
                if not halt and index==0:queue.appendleft((t,1))
    runner.append(events,{'type':'stopped' if halt else 'completed_with_gaps' if errors else 'completed','at':runner.now()})
    result=analysis.summarize(cohort,calls,phase);result['collection_wall_seconds']=time.monotonic()-start
    result['planned_not_admitted']=2*len(cohort)-admitted
    runner.write_new(phase_dir/'analysis.json',result);runner.write_new(phase_dir/'verification.json',verify(folder,phase))
    return result


def verify(folder,phase,replay=False,runtime=None):
    folder=Path(folder);m=runner.check_bundle(folder);d=folder/phase
    a=runner.read(d/'allocation.json')
    if a['parent_manifest_sha256']!=digest((folder/'manifest.json').read_bytes()):raise ValueError('Parent changed')
    cohort=[t for t in m['tasks'] if t['phase']==phase];lookup={t['id']:t for t in cohort}
    calls=runner.receipts(d);events=runner.journal(d);queue=deque((t,0) for t in cohort)
    active={};admissions={};complete={};peak=errors=0;halt=False
    historical=sum(c['status']=='unknown' for c in runner.receipts(folder/'calibration').values()) if phase=='confirmation' else 0
    for e in events:
        if e['type']=='admitted':
            if halt or not queue:raise ValueError('Unscheduled/post-stop admission')
            t,index=queue.popleft();arm=t['arm_order'][index];identity=t['id']+'--'+arm
            if e['call_id']!=identity or identity in admissions:raise ValueError('Repeated or reordered identity')
            c=calls[identity]
            if c['call_id']!=identity or c['task_id']!=t['id'] or c['arm']!=arm or c['request']!=tasks.render(t,arm) or digest(c['request'])!=e['request_sha256']:
                raise ValueError('Altered actor input')
            active[identity]=(t,index);admissions[identity]=e;peak=max(peak,len(active))
        elif e['type'] in {'received','unknown'}:
            identity=e['call_id']
            if identity not in active or identity in complete:raise ValueError('Unmatched completion')
            t,index=active.pop(identity);c=calls[identity]
            if c['status']!=e['type'] or digest((d/'calls'/(identity+'.json')).read_bytes())!=e['receipt_sha256']:raise ValueError('Altered receipt')
            complete[identity]=e
            if c['status']=='unknown':errors+=1;halt |= not gap_allowed(c) or errors+historical>=10
            halt |= bool(c.get('grading_error'))
            if not halt and index==0:queue.appendleft((t,1))
    if active or peak>8 or set(calls)!=set(admissions) or set(calls)!=set(complete) or len(calls)>2*len(cohort):raise ValueError('Accounting/concurrency mismatch')
    if not events or events[-1]['type'] not in {'stopped','completed','completed_with_gaps'}:raise ValueError('Nonterminal phase')
    if events[-1]['type']!='stopped' and (halt or queue):raise ValueError('Unperformed work marked complete')
    checked=replayed=0
    if replay:runtime=runtime or ContextRuntime();runtime.audit()
    for c in calls.values():
        if c['status']!='received':continue
        if m['evidence_kind']=='model':
            meta=c['metadata'];inv=meta['mcp_inventory'];items=meta.get('protocol_observation',{}).get('item_counts',{})
            if (meta.get('requested_model'),meta.get('session_model'),meta.get('effort'))!=(m['model'],m['model'],m['effort']) or not inv.get('complete_inventory') or any(inv.get(k)!=0 for k in ('tool_count','resource_count','resource_template_count')) or not items or set(items)-{'userMessage','reasoning','agentMessage'}:
                raise ValueError('Model/information channel drift')
        u=c['usage']
        if any(type(u[k]) is not int or u[k]<0 for k in ('input_tokens','cached_input','output','reasoning')) or u['cached_input']>u['input_tokens'] or u['reasoning']>u['output']:raise ValueError('Usage counters invalid')
        checked+=1
        if replay and not c.get('grading_error'):
            try:proposed=tasks.candidate(lookup[c['task_id']],c['text'])
            except (ValueError,SyntaxError,KeyError,TypeError,RecursionError):grade={'score':0,'disposition':'invalid_patch'}
            else:
                if digest(wire(proposed))!=c['candidate_sha256']:raise ValueError('Reconstructed candidate changed')
                grade=runtime.check(proposed,lookup[c['task_id']]['tests'],public=False)
            if grade!=c['grade']:raise ValueError('Independent isolated replay grade differs')
            replayed+=1
    recomputed=analysis.summarize(cohort,calls,phase)
    if (d/'analysis.json').exists():
        saved=runner.read(d/'analysis.json')
        if any(saved[k]!=v for k,v in recomputed.items()):raise ValueError('Summary differs')
    return {'passed':True,'verified_utc':runner.now(),'phase':phase,'admissions':len(calls),'received_metadata_checked':checked,
        'unknown':errors,'peak_in_flight':peak,'replayed':replayed,'new_model_calls':0}

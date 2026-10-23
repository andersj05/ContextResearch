"""One-time, public-feedback-only recovery; all prefix costs remain included."""
from copy import deepcopy
from pathlib import Path
import random
import time

from ..dependency_slice import tasks as parent_tasks, study as parent_study
from ..dependency_slice.runtime import ContextRuntime
from ..inspectable_repair import runner, client
from ..natural_derivation.continuation import gap_allowed
from ..rollback_patch_v9.runtime import PatchRuntime, candidate_program, canonical
from ..rollback_pilot.grading import InfrastructureError
from ..rollback_pilot.records import digest, wire, strict_loads

PROTOCOL = Path(__file__).with_name('PROTOCOL.md')
SEED = 2026102303
MAX_NEW_CALLS = 16


def rules(artifact):
    return next(f['text'] for f in artifact['files'] if f['path'] == 'rules.py')


def feedback(public):
    """Allowlist public information; never serialize the private task object."""
    out = {k:public.get(k) for k in ('status', 'disposition', 'check_id')}
    if public.get('disposition') == 'test_failure' and isinstance(public.get('expected'), dict) and isinstance(public.get('observed'), dict):
        keys = sorted(set(public['expected']) | set(public['observed']))
        key = next(k for k in keys if canonical(public['expected'].get(k)) != canonical(public['observed'].get(k)))
        out.update(feature=key, input=public['input'].get(key), expected=public['expected'].get(key), observed=public['observed'].get(key))
    else:
        out['detail'] = str(public.get('detail', 'Public verification rejected the patch.'))[:1024]
    return out


def render(task, artifact, public):
    request = strict_loads(parent_tasks.render(task, 'full'))
    request['instruction'] = ('Repair the current Python3.11 library using the complete requirements, examples and public verification feedback. '
        'Preserve working behavior, including previous partial repairs. Return JSON with answer and explanation. '
        'In answer put only complete replacement Python def statements for one or both editable_names, with no fences or other top-level code. '
        'Keep each zero-argument _build factory signature and return a solve(data) callable. '
        'Imports and helpers can be defined inside each factory. Do not call tools. Make one final submission.')
    request['rules.py'] = rules(artifact)
    request['public_feedback'] = feedback(public)
    return wire(request)


def accepted(task, artifact, text):
    proposed = parent_tasks.candidate({**task, 'source':rules(artifact)}, text)
    candidate_program(proposed)  # data/path/size checks only; no host execution
    return proposed


def prepare(folder, parent):
    folder, parent = Path(folder), Path(parent).resolve()
    if folder.exists():
        raise ValueError('New immutable allocation required')
    old = runner.check_bundle(parent, current=True)
    parent_study.verify(parent, 'calibration')
    if runner.read(parent/'calibration/analysis.json')['gate_passed']:
        raise ValueError('This posthoc probe is only the declared failed-calibration follow-up')
    audit = runner.read(parent/'calibration/independent_audit.json')
    if not audit['passed'] or audit['replay']['replayed'] != 32:
        raise ValueError('Complete independent prefix audit required')
    trajectories = []
    for row in audit['rows']:
        for arm in ('full', 'slice'):
            identity = row['task_id']+'--'+arm
            trajectories.append({'id':identity, 'task_id':row['task_id'], 'arm':arm,
                'prefix_sha256':digest((parent/'calibration/calls'/(identity+'.json')).read_bytes()),
                'public':row['conditions'][arm]['public_receipt']})
    eligible = sorted(t['id'] for t in trajectories if t['public']['score'] == 0)
    random.Random(SEED).shuffle(eligible)
    if len(trajectories) != 32 or len(eligible) != 8:
        raise ValueError('Exact observed prefix and eight public failures required')
    sources = runner.source_bindings(PROTOCOL)
    for p in Path(__file__).parent.glob('*.py'):
        sources[p.relative_to(runner.ROOT).as_posix()] = digest(p.read_bytes())
    m = {'schema_version':1, 'suite':'verified-context-posthoc-v1', 'id':folder.name,
        'created_utc':runner.now(), 'evidence_kind':'model', 'model':client.MODEL, 'effort':client.EFFORT,
        'immutable_model_revision':None, 'seed':SEED, 'max_calls':MAX_NEW_CALLS, 'workers':1,
        'parent':parent.relative_to(runner.ROOT).as_posix(), 'parent_manifest_sha256':digest((parent/'manifest.json').read_bytes()),
        'parent_audit_sha256':digest((parent/'calibration/independent_audit.json').read_bytes()),
        'tasks':trajectories, 'tasks_sha256':digest(wire(trajectories)), 'eligible_order':eligible,
        'preflight':old['preflight'], 'source_bindings':sources, 'protocol':PROTOCOL.read_text(encoding='utf-8')}
    folder.mkdir(parents=True)
    for p in sources:
        dst=folder/'source'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((runner.ROOT/p).read_bytes())
    runner.write_new(folder/'manifest.json',m)
    runner.write_new(folder/'manifest.sha256.json',{'sha256':digest((folder/'manifest.json').read_bytes())})
    return m


def bindings(folder, current=False):
    m=runner.check_bundle(folder,current=current);parent=runner.ROOT/m['parent']
    old=runner.check_bundle(parent,current=current)
    if digest((parent/'manifest.json').read_bytes()) != m['parent_manifest_sha256'] or digest((parent/'calibration/independent_audit.json').read_bytes()) != m['parent_audit_sha256']:
        raise ValueError('Parent evidence changed')
    calls=runner.receipts(parent/'calibration')
    for t in m['tasks']:
        if digest((parent/'calibration/calls'/(t['id']+'.json')).read_bytes()) != t['prefix_sha256']:
            raise ValueError('Prefix receipt changed')
    return m,{t['id']:t for t in old['tasks'] if t['phase']=='calibration'},calls


def validate(folder):
    m,tasks,calls=bindings(folder,current=True);public_runtime=PatchRuntime();public_runtime.audit()
    rows=[]
    for t in m['tasks']:
        task=tasks[t['task_id']];artifact=parent_tasks.candidate(task,calls[t['id']]['text'])
        public=public_runtime.check(artifact,task['tests'][:6],public=True)
        if public != t['public']:
            raise ValueError('Public prefix replay differs')
        request=render(task,artifact,public) if public['score']==0 else None
        if request is not None and len(request.encode('utf-8'))>client.MAX_REQUEST_BYTES:
            raise ValueError('Initial recovery request too large')
        if request is not None:
            masked={**task,'tests':[{'expected':'PRIVATE_CANARY'}],'reference_source':'PRIVATE_CANARY','oracle_components':'PRIVATE_CANARY'}
            if render(masked,artifact,public) != request:
                raise ValueError('Private task data enters repair context')
        rows.append({'trajectory':t['id'],'public_score':public['score'],'request_bytes':len(request.encode('utf-8')) if request else 0})
    out={'passed':True,'checked_utc':runner.now(),'new_model_calls':0,'trajectories':rows,'eligible':len(m['eligible_order'])}
    runner.write_new(Path(folder)/'pre_live_validation.json',out)
    return out


def receive(transport,request,identity):
    start=time.monotonic();c={'call_id':identity,'request':request,'started_utc':runner.now()}
    try:
        c.update(transport.generate(request),status='received')
    except Exception as error:
        detail={'error_type':type(error).__name__}
        if isinstance(error,client.ProtocolError):
            try:
                value=strict_loads(str(error))
                if type(value) is dict and set(value)<={'reason_code','rpc_method','rpc_numeric_code','observation'}:detail.update(value)
            except ValueError:pass
        c.update(status='unknown',error=detail)
    c['generation_seconds']=time.monotonic()-start
    return c


def apply_reply(task,artifact,c,public_runtime,private_runtime):
    start=time.monotonic()
    try:
        proposed=accepted(task,artifact,c['text'])
    except (ValueError,SyntaxError,KeyError,TypeError,RecursionError):
        proposed=artifact;valid=False
        public={'status':'invalid_patch','score':0,'disposition':'invalid_patch','detail':'Only bounded allowed zero-argument factory replacements are accepted.'}
    else:
        valid=True;public=public_runtime.check(proposed,task['tests'][:6],public=True)
    grade=private_runtime.check(proposed,task['tests'],public=False)
    return proposed,{'artifact_accepted':valid,'candidate_sha256':digest(wire(proposed)),
        'public':public,'grade':grade,'grading_seconds':time.monotonic()-start}


def run(folder,transport=None,public_runtime=None,private_runtime=None):
    folder=Path(folder);m,tasks,prefix=bindings(folder,current=True);d=folder/'recovery'
    if d.exists():raise ValueError('Started recovery phase cannot restart')
    if not runner.read(folder/'pre_live_validation.json')['passed']:raise ValueError('Pre-live validation required')
    if m['evidence_kind']!='model' and transport is None:raise ValueError('Fixture cannot invoke live model')
    public_runtime=public_runtime or PatchRuntime();private_runtime=private_runtime or ContextRuntime()
    public_runtime.audit();private_runtime.audit()
    transport=transport or client.Transport(m['preflight'],runner.ROOT/'tmp/verified-context-live')
    d.mkdir();events=d/'events.jsonl';runner.append(events,{'type':'started','at':runner.now()})
    admitted=unknown=0;halt=False;start=time.monotonic();lookup={t['id']:t for t in m['tasks']}
    for identity in m['eligible_order']:
        if halt:break
        row=lookup[identity];task=tasks[row['task_id']]
        artifact=parent_tasks.candidate(task,prefix[identity]['text']);public=row['public']
        for step in (2,3):
            if public['score']==1:break
            request=render(task,artifact,public)
            if len(request.encode('utf-8'))>client.MAX_REQUEST_BYTES:
                runner.append(events,{'type':'request_bound_stop','trajectory':identity,'step':step,'at':runner.now()});break
            call_id=identity+'--repair'+str(step)
            if admitted>=m['max_calls']:raise ValueError('Admission cap exhausted')
            runner.append(events,{'type':'admitted','call_id':call_id,'trajectory':identity,'step':step,
                'request_sha256':digest(request),'at':runner.now()});admitted+=1
            c=receive(transport,request,call_id);c.update(trajectory=identity,task_id=row['task_id'],arm=row['arm'],step=step)
            raw=d/'replies'/(call_id+'.json');runner.write_new(raw,c)
            runner.append(events,{'type':c['status'],'call_id':call_id,'reply_sha256':digest(raw.read_bytes()),'at':runner.now()})
            if c['status']=='received':
                try:
                    artifact,details=apply_reply(task,artifact,c,public_runtime,private_runtime);c.update(details);public=c['public']
                except InfrastructureError as error:
                    c.update(grade=None,grading_error={'error_type':type(error).__name__});halt=True
            else:
                unknown+=1;halt=(not gap_allowed(c)) or unknown>=10
            path=d/'calls'/(call_id+'.json');runner.write_new(path,c)
            runner.append(events,{'type':'sealed','call_id':call_id,'receipt_sha256':digest(path.read_bytes()),'at':runner.now()})
            print(wire({'call':call_id,'status':c['status'],'public':c.get('public',{}).get('score'),
                'private':(c.get('grade') or {}).get('score'),'admissions':admitted}),flush=True)
            if halt or c['status']=='unknown':break
    runner.append(events,{'type':'stopped' if halt else 'completed_with_gaps' if unknown else 'completed','at':runner.now()})
    out=summarize(m,prefix,runner.receipts(d));out['collection_wall_seconds']=time.monotonic()-start
    runner.write_new(d/'analysis.json',out);runner.write_new(d/'verification.json',verify(folder))
    return out


def summarize(m,prefix,calls):
    from statistics import median
    rows=[];cost={a:0 for a in ('full','slice')};uncached=deepcopy(cost);usage={a:{k:0 for k in ('input_tokens','cached_input','output','reasoning')} for a in cost}
    for row in m['tasks']:
        origin=prefix[row['id']];steps=sorted((c for c in calls.values() if c['trajectory']==row['id']),key=lambda c:c['step'])
        chain=[origin]+steps;last=chain[-1]
        score=last['grade']['score'] if last.get('grade') is not None else None
        public=last.get('public',row['public']).get('score') if last['status']=='received' else None
        known=[c for c in chain if c['status']=='received'];arm=row['arm']
        for c in known:
            for k in usage[arm]:usage[arm][k]+=c['usage'][k]
        total=sum(c['usage']['input_tokens']+c['usage']['output'] for c in known)
        uc=total-sum(c['usage']['cached_input'] for c in known);cost[arm]+=total;uncached[arm]+=uc
        rows.append({'trajectory':row['id'],'task_id':row['task_id'],'arm':arm,
            'prefix_private_score':origin['grade']['score'],'terminal_private_score':score,'terminal_public_score':public,
            'new_admissions':len(steps),'terminal_step':last.get('step',1),'known_total_tokens':total,
            'all_tokens_known':all(c['status']=='received' for c in chain),
            'disposition':'unknown' if last['status']!='received' else 'grading_unresolved' if score is None else 'public_pass' if public else 'attempt_cap_or_not_admitted'})
    ratios=[];cells={k:0 for k in ('both_correct','both_wrong','full_only','slice_only','incomplete')}
    for task_id in sorted({r['task_id'] for r in rows}):
        f,s=[next(r for r in rows if r['task_id']==task_id and r['arm']==a) for a in ('full','slice')]
        fv,sv=f['terminal_private_score'],s['terminal_private_score']
        key='incomplete' if None in (fv,sv) else 'both_correct' if fv and sv else 'both_wrong' if not(fv or sv) else 'full_only' if fv else 'slice_only';cells[key]+=1
        if f['all_tokens_known'] and s['all_tokens_known'] and f['known_total_tokens']:ratios.append(s['known_total_tokens']/f['known_total_tokens'])
    complete=all(r['all_tokens_known'] for r in rows)
    return {'interpretation':'Posthoc recovery of an observed calibration prefix; no inferential gate, equivalence or practical-usefulness claim.',
        'prefix_admissions':len(prefix),'new_admissions':len(calls),'new_received':sum(c['status']=='received' for c in calls.values()),
        'new_unknown':sum(c['status']=='unknown' for c in calls.values()),'new_invalid':sum(c.get('artifact_accepted') is False for c in calls.values()),
        'prefix_plus_new_admissions':len(prefix)+len(calls),'new_cap':m['max_calls'],'unused_new_capacity':m['max_calls']-len(calls),
        'terminal_correct':{a:sum(r['terminal_private_score']==1 for r in rows if r['arm']==a) for a in cost},
        'paired_cells':cells,'usage_including_prefix':usage,'known_total_tokens_including_prefix':cost,
        'known_uncached_input_plus_output_including_prefix':uncached,'all_token_costs_known':complete,
        'aggregate_total_token_ratio':cost['slice']/cost['full'] if complete and cost['full'] else None,
        'median_paired_total_token_ratio':median(ratios) if len(ratios)==len(rows)//2 else None,
        'aggregate_uncached_input_plus_output_ratio':uncached['slice']/uncached['full'] if complete and uncached['full'] else None,
        'new_generation_seconds':sum(c['generation_seconds'] for c in calls.values()),
        'new_grading_seconds':sum(c.get('grading_seconds',0) for c in calls.values()),'trajectories':rows}


def verify(folder,replay=False):
    folder=Path(folder);m,tasks,prefix=bindings(folder);d=folder/'recovery';calls=runner.receipts(d);events=runner.journal(d)
    admitted=[e for e in events if e['type']=='admitted'];ids=[e['call_id'] for e in admitted]
    if len(ids)!=len(set(ids)) or set(ids)!=set(calls) or len(ids)>m['max_calls']:raise ValueError('Admission/receipt mismatch')
    checked=replayed=0;processed=set();lookup={t['id']:t for t in m['tasks']}
    pub=PatchRuntime() if replay else None;priv=ContextRuntime() if replay else None
    if replay:pub.audit();priv.audit()
    for identity in m['eligible_order']:
        row=lookup[identity];task=tasks[row['task_id']];artifact=parent_tasks.candidate(task,prefix[identity]['text']);public=row['public']
        for step in (2,3):
            call_id=identity+'--repair'+str(step)
            if call_id not in calls:break
            if public['score']==1:raise ValueError('Generation after public pass')
            c=calls[call_id];request=render(task,artifact,public)
            raw=d/'replies'/(call_id+'.json');final=d/'calls'/(call_id+'.json')
            admission=next(e for e in admitted if e['call_id']==call_id)
            sealed=[e for e in events if e['type']=='sealed' and e['call_id']==call_id]
            received=[e for e in events if e['type'] in ('received','unknown') and e['call_id']==call_id]
            if c['request']!=request or admission['request_sha256']!=digest(request) or len(sealed)!=1 or len(received)!=1 or sealed[0]['receipt_sha256']!=digest(final.read_bytes()) or received[0]['reply_sha256']!=digest(raw.read_bytes()):raise ValueError('Receipt/request hash mismatch')
            if c['call_id']!=call_id or c['trajectory']!=identity or c['task_id']!=row['task_id'] or c['arm']!=row['arm'] or c['step']!=step or len(request.encode('utf-8'))>client.MAX_REQUEST_BYTES:
                raise ValueError('Undeclared identity or oversized request')
            if not (events.index(admission)<events.index(received[0])<events.index(sealed[0])):
                raise ValueError('Journal order differs')
            processed.add(call_id)
            raw_value=runner.read(raw)
            if any(c[k]!=v for k,v in raw_value.items()):raise ValueError('Raw reply changed during grading')
            if c['status']=='unknown':break
            meta=c['metadata'];inv=meta['mcp_inventory'];items=meta.get('protocol_observation',{}).get('item_counts',{})
            if (meta['requested_model'],meta['session_model'],meta['effort'])!=(m['model'],m['model'],m['effort']) or not inv.get('complete_inventory') or any(inv.get(k)!=0 for k in ('tool_count','resource_count','resource_template_count')) or not items or set(items)-{'userMessage','reasoning','agentMessage'}:raise ValueError('Model/information-channel drift')
            u=c['usage']
            if any(type(u[k]) is not int or u[k]<0 for k in ('input_tokens','cached_input','output','reasoning')) or u['cached_input']>u['input_tokens'] or u['reasoning']>u['output']:raise ValueError('Invalid usage counters')
            checked+=1
            if c.get('grading_error'):break
            if replay:
                artifact,details=apply_reply(task,artifact,c,pub,priv)
                if any(details[k]!=c[k] for k in ('artifact_accepted','candidate_sha256','public','grade')):raise ValueError('Isolated replay differs')
                replayed+=1
            elif c['artifact_accepted']:
                artifact=accepted(task,artifact,c['text'])
            if digest(wire(artifact))!=c['candidate_sha256']:raise ValueError('Artifact reconstruction differs')
            public=c['public']
    if processed!=set(calls):raise ValueError('Unreachable or undeclared receipt')
    saved=runner.read(d/'analysis.json');fresh=summarize(m,prefix,calls)
    if any(saved[k]!=v for k,v in fresh.items()):raise ValueError('Summary changed')
    return {'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'admissions':len(ids),'received_metadata_checked':checked,'replayed':replayed}

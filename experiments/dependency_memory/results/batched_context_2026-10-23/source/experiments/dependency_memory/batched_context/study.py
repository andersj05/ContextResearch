"""Three frozen repair policies, durable calls, public-only controller actions."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import threading
import time
from math import ceil
from statistics import median

from . import tasks
from ..repository_context.runtime import Runtime
from ..dependency_slice.analysis import harm_upper
from ..verified_context.probe import receive
from ..inspectable_repair import runner,client
from ..natural_derivation.continuation import gap_allowed
from ..rollback_pilot.records import wire,digest

PROTOCOL=Path(__file__).with_name('PROTOCOL.md')


def prepare(folder,checked):
    folder=Path(folder)
    if folder.exists():raise ValueError('New immutable allocation required')
    if not checked.get('audit_passed') or (checked['model'],checked['effort'])!=(client.MODEL,client.EFFORT):raise ValueError('Matching preflight required')
    jobs=tasks.generate();sources=runner.source_bindings(PROTOCOL)
    for p in Path(__file__).parent.glob('*.py'):sources[p.relative_to(runner.ROOT).as_posix()]=digest(p.read_bytes())
    cli='scripts/batched_source_context.py';sources[cli]=digest((runner.ROOT/cli).read_bytes())
    origin=runner.ROOT/tasks.BENCHMARK
    m={'schema_version':1,'suite':'batched-context-v1','id':folder.name,'created_utc':runner.now(),
        'evidence_kind':'model','model':client.MODEL,'effort':client.EFFORT,'immutable_model_revision':None,
        'seed':tasks.SEED,'case_seed':2026102304,'benchmark':tasks.BENCHMARK,'benchmark_reuse':True,
        'benchmark_manifest_sha256':digest((origin/'manifest.json').read_bytes()),
        'tasks':jobs,'tasks_sha256':digest(wire(jobs)),'arms':list(tasks.ARMS),
        'max_calls':3*(32+2*len(jobs)),'absolute_cap':288,'workers':8,
        'preflight':checked,'source_bindings':sources,'protocol':PROTOCOL.read_text(encoding='utf-8')}
    if m['max_calls']>288:raise ValueError('Budget exceeds protocol')
    folder.mkdir(parents=True)
    for rel in sources:
        dst=folder/'source'/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((runner.ROOT/rel).read_bytes())
    runner.write_new(folder/'manifest.json',m);runner.write_new(folder/'manifest.sha256.json',{'sha256':digest((folder/'manifest.json').read_bytes())})
    return m


def validate(folder):
    folder=Path(folder);m=runner.check_bundle(folder,current=True);runtime=Runtime();runtime.audit()
    def one(job):
        reference=tasks.artifact(job,reference=True);bad=tasks.artifact(job);rows=[]
        for member in job['members']:
            a=runtime.check(reference,member['tests'],public=False)
            b=runtime.check(bad,member['tests'],public=False)
            if a['score']!=1 or b['score']!=0:raise ValueError('Joint reference/mutation gate: '+job['id'])
            tree=tasks.ast.parse(member['reference_source']);node=next(n for n in tree.body if isinstance(n,tasks.ast.FunctionDef) and n.name==member['root'])
            patch=wire({'answer':tasks.ast.get_source_segment(member['reference_source'],node),'explanation':'Trusted one-component reference fixture.'})
            partial=tasks.candidate(job,bad,patch,[member['root']])
            public=runtime.check(partial,tasks.public_tests(job,[member['root']]),public=True)
            if public['score']!=1:raise ValueError('Paired defects interact under public checks: '+job['id'])
            rows.append({'benchmark_task_id':member['id'],'reference':a,'joint_mutation':b,'one_component_reference_public':public['score']})
        full,sliced=[tasks.render(job,a,job['roots'],1,bad,None) for a in ('batch_full','batch_slice')]
        a,b=map(tasks.strict_loads,(full,sliced));a.pop('source.py');b.pop('source.py')
        if a!=b:raise ValueError('Batch context masks differ outside source')
        requests=[tasks.render(job,a,([r] if a=='serial_full' else job['roots']),1,bad,None) for a in tasks.ARMS for r in (job['roots'] if a=='serial_full' else job['roots'][:1])]
        if max(len(r.encode()) for r in requests)>32768:raise ValueError('Request byte cap')
        return {'job_id':job['id'],'roots':job['roots'],'checks':rows,'largest_request_bytes':max(len(r.encode()) for r in requests)}
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,m['tasks']))
    result={'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'jobs':len(rows),'members':sum(len(r['checks']) for r in rows),'groups':rows}
    runner.write_new(folder/'pre_live_validation.json',result);return result


def stages(job,arm):return [[r] for r in job['roots']] if arm=='serial_full' else [job['roots']]


def apply_reply(job,current,c,runtime):
    start=time.monotonic()
    try:proposed=tasks.candidate(job,current,c['text'],c['allowed_names'])
    except (ValueError,SyntaxError,KeyError,TypeError,RecursionError):
        proposed=current;valid=False;public={'score':0,'status':'invalid_patch','disposition':'invalid_patch','detail':'Return bounded unique allowed defs with their original argument/default signatures.'}
    else:
        valid=True;public=runtime.check(proposed,tasks.public_tests(job,c['allowed_names']),public=True)
    return proposed,{'artifact_accepted':valid,'candidate_sha256':digest(wire(proposed)),
        'public':public,'grading_seconds':time.monotonic()-start}


def run(folder,transport=None,runtime=None):
    folder=Path(folder);m=runner.check_bundle(folder,current=True);d=folder/'collection'
    if d.exists():raise ValueError('Started allocation cannot restart')
    if not runner.read(folder/'pre_live_validation.json')['passed']:raise ValueError('Pre-live validation required')
    if m['evidence_kind']!='model' and transport is None:raise ValueError('Fixture cannot invoke a provider')
    runtime=runtime or Runtime();runtime.audit();transport=transport or client.Transport(m['preflight'],runner.ROOT/'tmp/batched-context-live')
    d.mkdir();events=d/'events.jsonl';lock=threading.Lock();state={'halt':False,'unknown':0,'admitted':0};start=time.monotonic()
    runner.append(events,{'type':'started','at':runner.now()})
    def journal(event):
        with lock:runner.append(events,{**event,'at':runner.now()})
    def job_run(job):
        for arm in job['arm_order']:
            with lock:
                if state['halt']:return
            current=tasks.artifact(job);unknown=False;stopped=[];failed_grading=False
            for stage,allowed in enumerate(stages(job,arm),1):
                public=None;disposition='attempt_cap'
                for attempt in (1,2,3):
                    request=tasks.render(job,arm,allowed,attempt,current,public)
                    if len(request.encode())>32768:disposition='request_bound';break
                    identity=job['id']+'--'+arm+'--stage'+str(stage)+'--attempt'+str(attempt)
                    with lock:
                        if state['halt']:disposition='global_halt';break
                        if state['admitted']>=m['max_calls']:raise ValueError('Budget exhausted')
                        runner.append(events,{'type':'admitted','call_id':identity,'request_sha256':digest(request),'at':runner.now()});state['admitted']+=1
                    c=receive(transport,request,identity);c.update(job_id=job['id'],arm=arm,stage=stage,attempt=attempt,allowed_names=allowed)
                    raw=d/'replies'/(identity+'.json');runner.write_new(raw,c)
                    journal({'type':c['status'],'call_id':identity,'reply_sha256':digest(raw.read_bytes())})
                    if c['status']=='received':
                        try:current,extra=apply_reply(job,current,c,runtime);c.update(extra);public=c['public']
                        except Exception as error:
                            c['grading_error']={'error_type':type(error).__name__};failed_grading=True
                            with lock:state['halt']=True
                    else:
                        unknown=True;disposition='unknown'
                        with lock:
                            state['unknown']+=1;state['halt']|=not gap_allowed(c) or state['unknown']>=10
                    final=d/'calls'/(identity+'.json');runner.write_new(final,c)
                    journal({'type':'sealed','call_id':identity,'receipt_sha256':digest(final.read_bytes())})
                    print(wire({'call':identity,'status':c['status'],'public':c.get('public',{}).get('score'),'admissions':state['admitted']}),flush=True)
                    if c['status']=='unknown' or failed_grading:break
                    if public['score']==1:disposition='public_pass';break
                stopped.append({'stage':stage,'allowed_names':allowed,'disposition':disposition})
                if failed_grading or state['halt']:break
            terminal={'job_id':job['id'],'arm':arm,'artifact':current,'candidate_sha256':digest(wire(current)),
                'unknown_call':unknown,'stages':stopped,'member_grades':None}
            grade_start=time.monotonic()
            if not failed_grading:
                try:terminal['member_grades']={m['id']:runtime.check(current,m['tests'],public=False) for m in job['members']}
                except Exception as error:
                    terminal['grading_error']={'error_type':type(error).__name__}
                    with lock:state['halt']=True
            terminal['terminal_grading_seconds']=time.monotonic()-grade_start
            path=d/'terminals'/(job['id']+'--'+arm+'.json');runner.write_new(path,terminal)
            journal({'type':'terminal','job_id':job['id'],'arm':arm,'sha256':digest(path.read_bytes())})
    with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(job_run,m['tasks']))
    runner.append(events,{'type':'stopped' if state['halt'] else 'completed_with_gaps' if state['unknown'] else 'completed','at':runner.now()})
    result=summarize(m,runner.receipts(d),terminals(d));result['collection_wall_seconds']=time.monotonic()-start
    runner.write_new(d/'analysis.json',result);runner.write_new(d/'verification.json',verify(folder));return result


def terminals(folder):return {p.stem:runner.read(p) for p in sorted((Path(folder)/'terminals').glob('*.json'))}


def summarize(m,calls,ends):
    usage={a:{k:0 for k in ('input_tokens','cached_input','output','reasoning')} for a in tasks.ARMS};correct={a:0 for a in tasks.ARMS};whole={a:0 for a in tasks.ARMS};rows=[];cells={k:0 for k in ('both_correct','both_wrong','serial_only','batch_slice_only','incomplete')}
    for c in calls.values():
        if c['status']=='received':
            for k in usage[c['arm']]:usage[c['arm']][k]+=c['usage'][k]
    for job in m['tasks']:
        row={'job_id':job['id'],'file':job['file'],'roots':job['roots'],'conditions':{}}
        member_scores={a:{} for a in tasks.ARMS}
        for arm in tasks.ARMS:
            end=ends.get(job['id']+'--'+arm,{});grades=end.get('member_grades') or {};chain=[c for c in calls.values() if c['job_id']==job['id'] and c['arm']==arm]
            known=[c for c in chain if c['status']=='received'];u={k:sum(c['usage'][k] for c in known) for k in usage[arm]}
            scores={member['id']:(grades.get(member['id']) or {}).get('score') for member in job['members']}
            member_scores[arm]=scores;correct[arm]+=sum(v==1 for v in scores.values());job_score=int(all(v==1 for v in scores.values())) if all(v is not None for v in scores.values()) else None;whole[arm]+=job_score==1
            row['conditions'][arm]={'admissions':len(chain),'whole_job_score':job_score,'members':scores,
                'tokens':u['input_tokens']+u['output'],'uncached_input_plus_output':u['input_tokens']-u['cached_input']+u['output'],
                'metered_complete':bool(chain) and len(chain)==len(known) and len(grades)==len(job['members'])}
        for member in job['members']:
            f,s=[member_scores[a][member['id']] for a in ('serial_full','batch_slice')]
            key='incomplete' if None in (f,s) else 'both_correct' if f and s else 'both_wrong' if not(f or s) else 'serial_only' if f else 'batch_slice_only';cells[key]+=1
        rows.append(row)
    complete=all(c['metered_complete'] for r in rows for c in r['conditions'].values()) and not any(c['status']=='unknown' for c in calls.values())
    costs={a:u['input_tokens']+u['output'] for a,u in usage.items()};uc={a:costs[a]-u['cached_input'] for a,u in usage.items()};contrasts={}
    for name,a,b in (('combined_vs_serial','batch_slice','serial_full'),('batching_with_full_source','batch_full','serial_full'),('context_with_batching','batch_slice','batch_full')):
        pairs=[r['conditions'][a]['tokens']/r['conditions'][b]['tokens'] for r in rows if r['conditions'][a]['metered_complete'] and r['conditions'][b]['metered_complete'] and r['conditions'][b]['tokens']]
        contrasts[name]={'aggregate_total_token_ratio':costs[a]/costs[b] if complete and costs[b] else None,
            'median_job_paired_total_token_ratio':median(pairs) if complete and len(pairs)==len(rows) else None,
            'aggregate_uncached_input_plus_output_ratio':uc[a]/uc[b] if complete and uc[b] else None}
    harm=harm_upper(cells['serial_only']+cells['incomplete'],32);main=contrasts['combined_vs_serial']
    gate=bool(complete and min(correct.values())>=29 and min(whole.values())>=ceil(.9*len(rows)) and harm<=.1 and main['aggregate_total_token_ratio']<=.75 and main['median_job_paired_total_token_ratio']<=.75 and main['aggregate_uncached_input_plus_output_ratio']<=.75)
    dispositions=[]
    for job in m['tasks']:
        for arm in tasks.ARMS:
            end=ends.get(job['id']+'--'+arm,{})
            for stage,allowed in enumerate(stages(job,arm),1):
                reason=next((s['disposition'] for s in end.get('stages',[]) if s['stage']==stage),'unstarted_or_global_halt')
                for attempt in (1,2,3):
                    identity=job['id']+'--'+arm+'--stage'+str(stage)+'--attempt'+str(attempt)
                    dispositions.append({'call_id':identity,'disposition':calls[identity]['status'] if identity in calls else 'not_admitted_'+reason})
    return {'interpretation':'Fixed-benchmark development: all32 real functions reused, three repair-granularity/context policies; no new-task/native/deployed/monetary/novelty claim.',
        'jobs':len(rows),'member_units':32,'admissions':len(calls),'received':sum(c['status']=='received' for c in calls.values()),'unknown':sum(c['status']=='unknown' for c in calls.values()),
        'invalid':sum(c.get('artifact_accepted') is False for c in calls.values()),'capacity_not_admitted':m['max_calls']-len(calls),'terminal_records':len(ends),
        'correct_members':correct,'correct_whole_jobs':whole,'paired_member_cells_combined_vs_serial':cells,
        'harm_upper_one_sided95_conditional':harm,'usage':usage,'total_tokens':costs,'uncached_input_plus_output':uc,
        'contrasts':contrasts,'candidate_gate_passed':gate,'generation_seconds':sum(c['generation_seconds'] for c in calls.values()),
        'public_grading_seconds':sum(c.get('grading_seconds',0) for c in calls.values()),
        'terminal_grading_seconds':sum(e['terminal_grading_seconds'] for e in ends.values()),'planned_call_dispositions':dispositions,'rows':rows}


def verify(folder,replay=False):
    folder=Path(folder);m=runner.check_bundle(folder);d=folder/'collection';calls=runner.receipts(d);ends=terminals(d);events=runner.journal(d)
    admitted=[e for e in events if e['type']=='admitted'];ids=[e['call_id'] for e in admitted]
    if len(ids)!=len(set(ids)) or set(ids)!=set(calls) or len(ids)>m['max_calls']:raise ValueError('Admission accounting')
    runtime=Runtime() if replay else None
    if replay:runtime.audit()
    seen=set();checked=replayed=0;active={};peak=0
    for e in events:
        if e['type']=='admitted':
            c=calls[e['call_id']]
            if c['job_id'] in active:raise ValueError('Overlapping job policies')
            active[c['job_id']]=e['call_id'];peak=max(peak,len(active))
        elif e['type']=='sealed':
            c=calls[e['call_id']]
            if active.pop(c['job_id'])!=e['call_id']:raise ValueError('Seal without admission')
    if active or peak>8:raise ValueError('Concurrency accounting')
    for job in m['tasks']:
        for arm in tasks.ARMS:
            current=tasks.artifact(job)
            for stage,allowed in enumerate(stages(job,arm),1):
                public=None
                for attempt in (1,2,3):
                    identity=job['id']+'--'+arm+'--stage'+str(stage)+'--attempt'+str(attempt)
                    if identity not in calls:break
                    if public is not None and public['score']==1:raise ValueError('Repeat after public pass')
                    c=calls[identity];seen.add(identity);request=tasks.render(job,arm,allowed,attempt,current,public)
                    a=next(e for e in admitted if e['call_id']==identity);r=[e for e in events if e['type'] in ('received','unknown') and e['call_id']==identity];s=[e for e in events if e['type']=='sealed' and e['call_id']==identity]
                    raw=d/'replies'/(identity+'.json');sealed=d/'calls'/(identity+'.json')
                    if c['call_id']!=identity or c['job_id']!=job['id'] or c['arm']!=arm or c['stage']!=stage or c['attempt']!=attempt or c['allowed_names']!=allowed or c['request']!=request or a['request_sha256']!=digest(request) or len(request.encode())>32768 or len(r)!=1 or len(s)!=1 or r[0]['reply_sha256']!=digest(raw.read_bytes()) or s[0]['receipt_sha256']!=digest(sealed.read_bytes()) or not(events.index(a)<events.index(r[0])<events.index(s[0])):raise ValueError('Request/receipt/identity drift')
                    if any(c[k]!=v for k,v in runner.read(raw).items()):raise ValueError('Raw reply drift')
                    if c['status']=='unknown':break
                    meta=c['metadata'];inv=meta['mcp_inventory'];items=meta.get('protocol_observation',{}).get('item_counts',{})
                    if (meta['requested_model'],meta['session_model'],meta['effort'])!=(m['model'],m['model'],m['effort']) or not inv.get('complete_inventory') or any(inv.get(k)!=0 for k in ('tool_count','resource_count','resource_template_count')) or not items or set(items)-{'userMessage','reasoning','agentMessage'}:raise ValueError('Information-channel drift')
                    u=c['usage']
                    if any(type(u[k]) is not int or u[k]<0 for k in ('input_tokens','cached_input','output','reasoning')) or u['cached_input']>u['input_tokens'] or u['reasoning']>u['output']:raise ValueError('Usage counters')
                    checked+=1
                    if c.get('grading_error'):break
                    if replay:
                        current,extra=apply_reply(job,current,c,runtime)
                        if any(extra[k]!=c[k] for k in ('artifact_accepted','candidate_sha256','public')):raise ValueError('Public replay differs')
                        replayed+=1
                    elif c['artifact_accepted']:current=tasks.candidate(job,current,c['text'],allowed)
                    if digest(wire(current))!=c['candidate_sha256']:raise ValueError('Artifact hash')
                    public=c['public']
            key=job['id']+'--'+arm
            if key in ends:
                end=ends[key];path=d/'terminals'/(key+'.json');matched=[e for e in events if e['type']=='terminal' and e['job_id']==job['id'] and e['arm']==arm]
                if len(matched)!=1 or matched[0]['sha256']!=digest(path.read_bytes()) or end['artifact']!=current or end['candidate_sha256']!=digest(wire(current)):raise ValueError('Terminal artifact drift')
                if replay and end.get('member_grades') is not None:
                    grades={member['id']:runtime.check(current,member['tests'],public=False) for member in job['members']}
                    if grades!=end['member_grades']:raise ValueError('Terminal private replay differs')
    if seen!=set(calls):raise ValueError('Unreachable call')
    summary=summarize(m,calls,ends);saved=runner.read(d/'analysis.json')
    if any(saved[k]!=v for k,v in summary.items()):raise ValueError('Summary differs')
    return {'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'admissions':len(ids),'metadata_checked':checked,'replayed':replayed,'terminal_artifacts':len(ends),'peak_in_flight':peak}

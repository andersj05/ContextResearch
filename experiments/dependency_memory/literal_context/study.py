"""Fixed-benchmark development retest of literal context; no old-ID resends."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import threading
import time
from statistics import median

from . import tasks
from .runtime import Runtime
from ..dependency_slice.analysis import harm_upper
from ..verified_context.probe import receive
from ..inspectable_repair import runner,client
from ..natural_derivation.continuation import gap_allowed
from ..rollback_patch_v9.runtime import PatchRuntime
from ..rollback_pilot.grading import InfrastructureError
from ..rollback_pilot.records import wire,digest

PROTOCOL=Path(__file__).with_name('PROTOCOL.md')


def prepare(folder,preflight):
    folder=Path(folder)
    if folder.exists():raise ValueError('New immutable allocation required')
    if not preflight.get('audit_passed') or (preflight['model'],preflight['effort'])!=(client.MODEL,client.EFFORT):raise ValueError('Matching preflight required')
    runtime=PatchRuntime();runtime.audit();cohort=tasks.generate(runtime)
    if len(cohort)!=32 or len({t['file'] for t in cohort})!=7 or len({t['id'] for t in cohort})!=32:raise ValueError('Declared distinct cohort differs')
    sources=runner.source_bindings(PROTOCOL)
    for path in Path(__file__).parent.glob('*.py'):sources[path.relative_to(runner.ROOT).as_posix()]=digest(path.read_bytes())
    for t in cohort:sources[t['file']]=digest((runner.ROOT/t['file']).read_bytes())
    table=tasks.PREFIX+'conditional_coding/tables.json';sources[table]=digest((runner.ROOT/table).read_bytes())
    cli='scripts/literal_source_context.py';sources[cli]=digest((runner.ROOT/cli).read_bytes())
    m={'schema_version':1,'suite':'literal-context-retest-v1','id':folder.name,'created_utc':runner.now(),
        'evidence_kind':'model','model':client.MODEL,'effort':client.EFFORT,'immutable_model_revision':None,
        'seed':tasks.SEED,'max_calls':192,'workers':8,'preflight':preflight,'tasks':cohort,'tasks_sha256':digest(wire(cohort)),
        'source_bindings':sources,'repository_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=runner.ROOT,text=True).strip(),
        'protocol':PROTOCOL.read_text(encoding='utf-8'),
        'benchmark':tasks.BENCHMARK,'benchmark_manifest_sha256':digest((runner.ROOT/tasks.BENCHMARK/'manifest.json').read_bytes()),
        'benchmark_case_seed':2026102304,'benchmark_reuse':True,
        'controller_derived_from':'experiments/dependency_memory/repository_context/study.py',
        'controller_origin_sha256':digest((runner.ROOT/'experiments/dependency_memory/repository_context/study.py').read_bytes())}
    folder.mkdir(parents=True)
    for p in sources:
        out=folder/'source'/p;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes((runner.ROOT/p).read_bytes())
    runner.write_new(folder/'manifest.json',m);runner.write_new(folder/'manifest.sha256.json',{'sha256':digest((folder/'manifest.json').read_bytes())})
    return m


def validate(folder):
    folder=Path(folder);m=runner.check_bundle(folder,current=True)
    benchmark=runner.check_bundle(runner.ROOT/tasks.BENCHMARK,current=True)
    saved=runner.read(runner.ROOT/tasks.BENCHMARK/'pre_live_validation.json')
    if not saved['passed'] or digest((runner.ROOT/tasks.BENCHMARK/'manifest.json').read_bytes())!=m['benchmark_manifest_sha256']:
        raise ValueError('Unchanged validated benchmark required')
    old={t['id']:t for t in benchmark['tasks']};runtime=Runtime();runtime.audit();rows=[]
    from ..rollback_pilot.records import strict_loads
    for t in m['tasks']:
        original=old[t['benchmark_task_id']]
        for key in ('source','reference_source','engine','tests','file','root','requirements'):
            if t[key]!=original[key]:raise ValueError('Benchmark task changed')
        full,sliced=[tasks.render(t,arm) for arm in ('full','slice')]
        a,b=map(strict_loads,(full,sliced));a.pop('source.py');b.pop('source.py')
        if a!=b or max(len(full.encode()),len(sliced.encode()))>32768:raise ValueError('Information mask or byte cap')
        selected=tasks.selector.select(tasks.selector.index(t['source']),t['source'],[t['root']])
        for key in ('text','selected_names','selected_literal_bindings','omitted_literal_bindings','fallback_reason','source_sha256','selected_bytes'):
            if t['selection'][key]!=selected[key]:raise ValueError('Selector not reproducible')
        rows.append({'task_id':t['id'],'benchmark_task_id':t['benchmark_task_id'],'full_bytes':len(t['source'].encode()),
            'selected_bytes':t['selection']['selected_bytes'],'old_selected_bytes':original['selection']['selected_bytes'],
            'omitted_literal_bindings':t['selection']['omitted_literal_bindings'],'fallback':t['selection']['fallback_reason']})
    result={'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'unchanged_benchmark_tasks':len(rows),
        'inherited_reference_passes':saved['references_pass'],'inherited_mutated_base_failures':saved['mutated_bases_fail'],
        'fresh_runtime_audit':True,'scope':'Inherited exact source/engine/all30 cases from already executed benchmark; no new task-generalization evidence.','tasks':rows}
    runner.write_new(folder/'pre_live_validation.json',result);return result


def apply_reply(task,current,c,public_runtime,private_runtime):
    start=time.monotonic()
    try:proposed=tasks.candidate(task,current,c['text'])
    except (ValueError,SyntaxError,KeyError,TypeError,RecursionError):
        proposed=current;valid=False;public={'score':0,'status':'invalid_patch','disposition':'invalid_patch','detail':'Return one bounded named function with its original argument/default signature.'}
    else:valid=True;public=public_runtime.check(proposed,task['tests'][:6],public=True)
    grade=private_runtime.check(proposed,task['tests'],public=False)
    return proposed,{'artifact_accepted':valid,'candidate_sha256':digest(wire(proposed)),'public':public,'grade':grade,'grading_seconds':time.monotonic()-start}


def run(folder,transport=None,public_runtime=None,private_runtime=None):
    folder=Path(folder);m=runner.check_bundle(folder,current=True);d=folder/'collection'
    if d.exists():raise ValueError('Started allocation cannot restart')
    if not runner.read(folder/'pre_live_validation.json')['passed']:raise ValueError('Pre-live validation required')
    if m['evidence_kind']!='model' and transport is None:raise ValueError('Fixture cannot contact a provider')
    pub=public_runtime or Runtime();priv=private_runtime or Runtime();pub.audit();priv.audit()
    transport=transport or client.Transport(m['preflight'],runner.ROOT/'tmp/repository-context-live')
    d.mkdir();events=d/'events.jsonl';lock=threading.Lock();state={'admitted':0,'unknown':0,'halt':False};start=time.monotonic()
    runner.append(events,{'type':'started','at':runner.now()})
    def journal(event):
        with lock:runner.append(events,{**event,'at':runner.now()})
    def job(task):
        for arm in task['arm_order']:
            current=tasks.artifact(task);public=None
            for step in (1,2,3):
                request=tasks.render(task,arm,step,current,public);identity=task['id']+'--'+arm+'--attempt'+str(step)
                if len(request.encode())>32768:
                    journal({'type':'request_bound_stop','task_id':task['id'],'arm':arm,'step':step});break
                with lock:
                    if state['halt']:return
                    if state['admitted']>=m['max_calls']:raise ValueError('Admission cap exhausted')
                    runner.append(events,{'type':'admitted','call_id':identity,'request_sha256':digest(request),'at':runner.now()});state['admitted']+=1
                c=receive(transport,request,identity);c.update(task_id=task['id'],arm=arm,step=step)
                raw=d/'replies'/(identity+'.json');runner.write_new(raw,c)
                journal({'type':c['status'],'call_id':identity,'reply_sha256':digest(raw.read_bytes())})
                if c['status']=='received':
                    try:current,extra=apply_reply(task,current,c,pub,priv);c.update(extra);public=c['public']
                    except Exception as error:
                        c.update(grade=None,grading_error={'error_type':type(error).__name__})
                        with lock:state['halt']=True
                else:
                    with lock:
                        state['unknown']+=1;state['halt']|=not gap_allowed(c) or state['unknown']>=10
                path=d/'calls'/(identity+'.json');runner.write_new(path,c)
                journal({'type':'sealed','call_id':identity,'receipt_sha256':digest(path.read_bytes())})
                print(wire({'call':identity,'status':c['status'],'public':c.get('public',{}).get('score'),'private':(c.get('grade') or {}).get('score'),'admissions':state['admitted']}),flush=True)
                if c['status']=='unknown' or c.get('grading_error') or public['score']==1:break
    with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(job,m['tasks']))
    runner.append(events,{'type':'stopped' if state['halt'] else 'completed_with_gaps' if state['unknown'] else 'completed','at':runner.now()})
    result=summarize(m,runner.receipts(d));result['collection_wall_seconds']=time.monotonic()-start
    runner.write_new(d/'analysis.json',result);runner.write_new(d/'verification.json',verify(folder));return result


def summarize(m,calls):
    usage={a:{k:0 for k in ('input_tokens','cached_input','output','reasoning')} for a in ('full','slice')};rows=[];cells={k:0 for k in ('both_correct','both_wrong','full_only','slice_only','incomplete')};ratios=[]
    for t in m['tasks']:
        row={'task_id':t['id'],'file':t['file'],'conditions':{}}
        for arm in usage:
            chain=sorted((c for c in calls.values() if c['task_id']==t['id'] and c['arm']==arm),key=lambda c:c['step']);last=chain[-1] if chain else {}
            known=[c for c in chain if c['status']=='received']
            u={k:sum(c['usage'][k] for c in known) for k in usage[arm]}
            for k,v in u.items():usage[arm][k]+=v
            row['conditions'][arm]={'admissions':len(chain),'private_score':(last.get('grade') or {}).get('score'),
                'public_score':(last.get('public') or {}).get('score'),'all_tokens_known':bool(chain) and len(chain)==len(known),
                'tokens':u['input_tokens']+u['output'],'uncached_input_plus_output':u['input_tokens']-u['cached_input']+u['output']}
        f,s=[row['conditions'][a] for a in usage];fv,sv=f['private_score'],s['private_score']
        key='incomplete' if None in (fv,sv) else 'both_correct' if fv and sv else 'both_wrong' if not(fv or sv) else 'full_only' if fv else 'slice_only';cells[key]+=1
        if f['all_tokens_known'] and s['all_tokens_known'] and f['tokens']:ratios.append(s['tokens']/f['tokens'])
        rows.append(row)
    cost={a:u['input_tokens']+u['output'] for a,u in usage.items()};uncached={a:cost[a]-u['cached_input'] for a,u in usage.items()}
    correct={a:sum(row['conditions'][a]['private_score']==1 for row in rows) for a in usage}
    complete=cells['incomplete']==0 and len(ratios)==len(m['tasks']);harm=harm_upper(cells['full_only']+cells['incomplete'],len(rows))
    ratio=cost['slice']/cost['full'] if complete and cost['full'] else None;uc=uncached['slice']/uncached['full'] if complete and uncached['full'] else None;med=median(ratios) if complete else None
    gate=bool(complete and min(correct.values())>=29 and harm<=.10 and ratio<=.85 and med<=.85 and uc<=.85)
    return {'interpretation':'Changed context policy on the same32-function fixed development benchmark; new paired generations, no new-task/population/native/deployed/monetary claim.',
        'tasks':len(rows),'admissions':len(calls),'received':sum(c['status']=='received' for c in calls.values()),'unknown':sum(c['status']=='unknown' for c in calls.values()),
        'invalid':sum(c.get('artifact_accepted') is False for c in calls.values()),'planned_capacity_not_used':m['max_calls']-len(calls),
        'correct':correct,'paired_cells':cells,'harm_upper_one_sided_95_conditional_independent_tasks':harm,'usage':usage,
        'total_tokens':cost,'uncached_input_plus_output':uncached,'aggregate_total_token_ratio':ratio,'median_paired_total_token_ratio':med,
        'aggregate_uncached_input_plus_output_ratio':uc,'candidate_gate_passed':gate,
        'generation_seconds':sum(c['generation_seconds'] for c in calls.values()),'grading_seconds':sum(c.get('grading_seconds',0) for c in calls.values()),'rows':rows}


def verify(folder,replay=False):
    folder=Path(folder);m=runner.check_bundle(folder);d=folder/'collection';calls=runner.receipts(d);events=runner.journal(d)
    admitted=[e for e in events if e['type']=='admitted'];ids=[e['call_id'] for e in admitted]
    if len(ids)!=len(set(ids)) or set(ids)!=set(calls) or len(ids)>m['max_calls']:raise ValueError('Admission/receipt mismatch')
    pub=Runtime() if replay else None;priv=Runtime() if replay else None
    if replay:pub.audit();priv.audit()
    seen=set();checked=replayed=0;active=set();peak=0;task_active={}
    for e in events:
        if e['type']=='admitted':
            identity=e['call_id'];task_id=calls[identity]['task_id']
            if task_id in task_active:raise ValueError('Two policies/attempts of same task overlap')
            task_active[task_id]=identity;active.add(identity);peak=max(peak,len(active))
        elif e['type']=='sealed':
            identity=e['call_id'];active.remove(identity);del task_active[calls[identity]['task_id']]
    if active or peak>8:raise ValueError('Worker concurrency differs')
    for task in m['tasks']:
        for arm in ('full','slice'):
            current=tasks.artifact(task);public=None
            for step in (1,2,3):
                identity=task['id']+'--'+arm+'--attempt'+str(step)
                if identity not in calls:break
                if public is not None and public['score']==1:raise ValueError('Generation after public pass')
                c=calls[identity];seen.add(identity);request=tasks.render(task,arm,step,current,public)
                if c['call_id']!=identity or c['task_id']!=task['id'] or c['arm']!=arm or c['step']!=step:raise ValueError('Undeclared call identity')
                a=next(e for e in admitted if e['call_id']==identity);r=[e for e in events if e['type'] in ('received','unknown') and e['call_id']==identity];s=[e for e in events if e['type']=='sealed' and e['call_id']==identity]
                raw=d/'replies'/(identity+'.json');sealed=d/'calls'/(identity+'.json')
                if c['request']!=request or len(request.encode())>32768 or a['request_sha256']!=digest(request) or len(r)!=1 or len(s)!=1 or r[0]['reply_sha256']!=digest(raw.read_bytes()) or s[0]['receipt_sha256']!=digest(sealed.read_bytes()) or not(events.index(a)<events.index(r[0])<events.index(s[0])):raise ValueError('Request/receipt/journal drift')
                if any(c[k]!=v for k,v in runner.read(raw).items()):raise ValueError('Raw reply changed')
                if c['status']=='unknown':break
                meta=c['metadata'];inv=meta['mcp_inventory'];items=meta.get('protocol_observation',{}).get('item_counts',{})
                if (meta['requested_model'],meta['session_model'],meta['effort'])!=(m['model'],m['model'],m['effort']) or not inv.get('complete_inventory') or any(inv.get(k)!=0 for k in ('tool_count','resource_count','resource_template_count')) or not items or set(items)-{'userMessage','reasoning','agentMessage'}:raise ValueError('Information-channel drift')
                u=c['usage']
                if any(type(u[k]) is not int or u[k]<0 for k in ('input_tokens','cached_input','output','reasoning')) or u['cached_input']>u['input_tokens'] or u['reasoning']>u['output']:raise ValueError('Invalid token counters')
                checked+=1
                if c.get('grading_error'):break
                if replay:
                    current,extra=apply_reply(task,current,c,pub,priv)
                    if any(c[k]!=extra[k] for k in ('artifact_accepted','candidate_sha256','public','grade')):raise ValueError('Independent replay differs')
                    replayed+=1
                elif c['artifact_accepted']:current=tasks.candidate(task,current,c['text'])
                if digest(wire(current))!=c['candidate_sha256']:raise ValueError('Current artifact differs')
                public=c['public']
    if seen!=set(calls):raise ValueError('Unreachable receipt')
    summary=summarize(m,calls);saved=runner.read(d/'analysis.json')
    if any(saved[k]!=v for k,v in summary.items()):raise ValueError('Summary drift')
    return {'passed':True,'verified_utc':runner.now(),'new_model_calls':0,'admissions':len(ids),'metadata_checked':checked,'replayed':replayed,'peak_in_flight':peak}

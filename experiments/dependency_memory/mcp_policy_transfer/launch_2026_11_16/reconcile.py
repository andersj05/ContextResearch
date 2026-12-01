"""Reconcile model receipts and independently replay each saved production patch."""
import json
from pathlib import Path
import shutil
from .environment import RUN,save
from .grading import grade
from ...navigation_mcp import telemetry
from ...navigation_mcp_smoke.analysis import texts


def reconcile(spec, output, bindings_ok):
    existing=output/'reconciled.json'
    if existing.exists():return json.loads(existing.read_text())
    raw=json.loads((output/'record.json').read_text());changes=json.loads((output/'changes.json').read_text())
    trusted=[]
    for repeat in ('trusted','replay'):
        path=RUN/'grading'/spec['identity']/repeat/'grade.json'
        trusted.append(json.loads(path.read_text()) if path.exists() else grade(spec['task'],spec['identity'],changes,repeat))
    events=[json.loads(line) for line in (output/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    calls=[e['item'] for e in events if e.get('type')=='item.completed' and e.get('item',{}).get('type')=='mcp_tool_call']
    native_packets=[t for c in calls for t in texts(c.get('result'))]
    inspections=[];journal_packets=[];journal_messages=[];active=0;selected=False;details=[];requests=[]
    saved=output/'journals'
    if not saved.exists():shutil.copytree(spec['journals'],saved)
    for path in sorted(saved.glob('*.jsonl')):
        inspections.append(telemetry.inspect(path))
        rows=[json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]
        if any(r['kind']=='request' for r in rows):active+=1
        for r in rows:
            if r['kind']=='request':requests.append(r)
            if r['kind']=='response':
                journal_packets.append(r['packet'])
                journal_messages.append(r['packet'])
                receipt=r['receipt']
                details.append({'receipt':receipt,'operation_ns':r['operation_ns'],'utc_ns':r['utc_ns']})
                selected|=receipt.get('view')=='full_roots_selected_support' and receipt.get('optimizer_states',0)>0
            if r['kind']=='error':
                request=next(q for q in rows if q['kind']=='request' and q['request_id']==r['request_id'])
                journal_messages.append(f"Error executing tool {request['command']}: {r['message']}")
    # Multiple active ledgers have no assumed common order; require separate review.
    journal_ok=(active<=1 and native_packets==journal_messages and not any(c.get('error') for c in calls) and
        all(i['all_started_requests_reconciled'] for i in inspections) and
        all(c.get('server')=='source_navigation' and c.get('tool') in ('code_map','code_read') for c in calls))
    if spec['arm']=='native':journal_ok=journal_ok and not calls and not inspections
    usage=raw['native'].get('usage');usage_known=usage is not None
    result={'identity':spec['identity'],'grade_known':all(g['known'] for g in trusted),
        'passed':trusted[0]['passed'],'replay_ok':all(g['known'] for g in trusted) and trusted[0]['cases']==trusted[1]['cases'],
        'usage_known':usage_known,'tokens':usage['input_tokens']+usage['output_tokens'] if usage_known else None,
        'elapsed_ms':raw['elapsed_ms'],'source_access_ok':bindings_ok and not raw['native']['malformed'] and
            not any(t!='mcp_tool_call' for t in raw['native'].get('unsupported_items',[])),
        'journal_ok':journal_ok,'support_selected':bool(selected),'timed_out':raw['timed_out'],
        'native_completed':raw['native']['completed_turns']==1 and raw['exit_code']==0,
        'native_errors':raw['native'].get('errors',[]),'active_journals':active,
        'reported_usage':usage,'uncached_input_plus_output':usage.get('uncached_input_plus_output') if usage else None,
        'helper_calls':len(calls),'helper_response_bytes':sum(len(p.encode('utf-8')) for p in journal_packets),
        'helper_operation_ns':sum(d['operation_ns'] for d in details),
        'helper_requests':requests,'helper_receipts':details,'journal_inspections':inspections}
    save(existing,result);return result

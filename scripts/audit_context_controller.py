"""Independent accounting and trusted-test replay for the frozen controller study."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.context_controller.config import RUN
from experiments.dependency_memory.context_controller.grading import grade,production_path
from experiments.dependency_memory.code_navigation.nav import encode


def read(path): return json.loads(path.read_text(encoding='utf-8'))
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def audit(replay=False,partial=False):
    manifest=read(RUN/'manifest.json');errors=[];records=[]
    for rel,expected in manifest['bindings'].items():
        if digest(ROOT/rel)!=expected:errors.append('source binding: '+rel)
    task_map={t['id']:t for t in manifest['tasks']}
    expected_ids={r['id'] for r in manifest['schedule']}
    actual_ids={p.name for p in (RUN/'episodes').iterdir() if p.is_dir()}
    if actual_ids-expected_ids or (not partial and expected_ids!=actual_ids): errors.append('episode identity coverage')
    totals={arm:dict(total_tokens=0,input_tokens=0,cached_input_tokens=0,output_tokens=0,graded_success=0) for arm in manifest['arms']}
    for scheduled in manifest['schedule']:
        folder=RUN/'episodes'/scheduled['id']
        if not(folder/'result.json').exists():
            if not partial:errors.append('terminal record missing: '+scheduled['id'])
            continue
        result=read(folder/'result.json');admission=read(folder/'admission.json')
        # execute() sends UTF-8 LF text to stdin but Windows text-file writing
        # stores CRLF. Preserve the raw file and check the transmitted text.
        prompt_text_hash=hashlib.sha256((folder/'prompt.txt').read_text(encoding='utf-8').encode('utf-8')).hexdigest()
        if prompt_text_hash!=scheduled['prompt_sha256'] or admission['prompt_sha256']!=scheduled['prompt_sha256']:
            errors.append('prompt mismatch: '+scheduled['id'])
        events=[json.loads(line) for line in (folder/'events.jsonl').read_text(encoding='utf-8').splitlines()]
        turns=[e for e in events if e.get('type')=='turn.completed']
        expected_usage={k:sum(t.get('usage',{}).get(k,0) for t in turns) for k in ('input_tokens','cached_input_tokens','output_tokens')}
        usage=result.get('usage')
        if not turns or not usage:
            errors.append('missing known usage: '+scheduled['id'])
        else:
            if any(usage[k]!=v for k,v in expected_usage.items()): errors.append('usage mismatch: '+scheduled['id'])
            if usage['total_tokens']!=expected_usage['input_tokens']+expected_usage['output_tokens']:errors.append('double-counted usage: '+scheduled['id'])
            for k in expected_usage:totals[scheduled['arm']][k]+=expected_usage[k]
            totals[scheduled['arm']]['total_tokens']+=expected_usage['input_tokens']+expected_usage['output_tokens']
        if not result['known_completion']: errors.append('unknown completion: '+scheduled['id'])
        if result['helper_mutations']: errors.append('helper changed: '+scheduled['id'])
        receipts=[json.loads(line) for line in (folder/'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder/'calls.jsonl').exists() else []
        visible_hashes=set();packet_positions={};commands=[];file_events=[]
        for position,event in enumerate(events):
            item=event.get('item',{})
            if event.get('type')!='item.completed':continue
            if item.get('type')=='command_execution':
                commands.append((position,item))
                for line in item.get('aggregated_output','').splitlines():
                    if line.startswith('{'):
                        try:packet=json.loads(line)
                        except json.JSONDecodeError:continue
                        if 'response_bytes' in packet:
                            packet_hash=hashlib.sha256(encode(packet)).hexdigest()
                            visible_hashes.add(packet_hash)
                            packet_positions[packet_hash]=position
            elif item.get('type')=='file_change':file_events.append((position,item))
        read_count=sum(x['command']=='read' for x in receipts)
        if read_count!=result['reader_calls']:errors.append('reader count: '+scheduled['id'])
        if sum(x['response_bytes'] for x in receipts)!=result['tool_response_bytes']:errors.append('response byte count: '+scheduled['id'])
        if any(x['mode']!=scheduled['arm'] for x in receipts):errors.append('wrong reader mode: '+scheduled['id'])
        if any(x.get('overhead_byte_equivalent',1000)!=1000 for x in receipts):errors.append('controller overhead changed: '+scheduled['id'])
        probe=read(RUN/'sandbox_probes'/(scheduled['id']+'.json'))
        if probe['exit_code'] or '"all_denied": true' not in probe['stdout']:errors.append('failed boundary: '+scheduled['id'])
        trusted=read(folder/'grade.json')
        statuses={x['name']:x['status'] for x in trusted.get('cases',[])}
        case_rows=sorted((x['name'],x['status']) for x in trusted.get('cases',[]))
        case_counts={status:sum(s==status for _,s in case_rows) for status in ('passed','failure','error','skipped')}
        if case_counts!=result['grade_counts']:errors.append('grade case counts: '+scheduled['id'])
        independently_passed=bool(statuses) and trusted['exit_code']==0 and all(v not in ('failure','error') for v in statuses.values())
        if independently_passed!=result['success']:errors.append('grade mismatch: '+scheduled['id'])
        totals[scheduled['arm']]['graded_success']+=independently_passed
        workspace=re.sub(r'/+', '/', scheduled['workspace'].replace('\\','/')).rstrip('/')+'/'
        production_events=[]
        for position,item in file_events:
            for change in item.get('changes',[]):
                path=re.sub(r'/+', '/', change.get('path','').replace('\\','/'))
                relative=path[len(workspace):] if path.lower().startswith(workspace.lower()) else path
                if production_path(task_map[scheduled['task_id']],relative):
                    production_events.append(position)
        initial_read_receipt=next((x for x in receipts if x['command']=='read'),None)
        initial_read_position=(packet_positions.get(initial_read_receipt['response_sha256'])
                               if initial_read_receipt else None)
        first_production_edit=min(production_events) if production_events else None
        ordinary_reads=[(p,x) for p,x in commands if 'reader.py' not in x.get('command','') and
                        re.search(r'\b(?:rg|Get-Content|Select-String)\b',x.get('command',''),re.I)]
        possible_shell_writes=[dict(event_index=p,command=x['command'],exit_code=x.get('exit_code'))
                               for p,x in commands if re.search(r'write_text|write_bytes|Set-Content|Add-Content|Out-File|open\(.+[\"\x27][wa][b+]*[\"\x27]',x.get('command',''),re.I)]
        entry=dict(id=scheduled['id'],usage_matches=bool(usage and turns),success=independently_passed,
          prompt_file_sha256=digest(folder/'prompt.txt'),prompt_stdin_text_sha256=prompt_text_hash,
          trusted_case_count=len(case_rows),
          read_calls=read_count,receipt_count=len(receipts),visible_full_packet_matches=sum(x['response_sha256'] in visible_hashes for x in receipts),
          shell_reader_commands=[dict(event_index=p,command=x['command'],exit_code=x.get('exit_code')) for p,x in commands if 'reader.py' in x.get('command','')],
          file_change_events=[dict(event_index=p,changes=x.get('changes',[])) for p,x in file_events],
          production_paths=[x['path'] for x in read(folder/'changes.json') if production_path(task_map[scheduled['task_id']],x['path'])],
          initial_visible_read_event=initial_read_position,first_production_file_change_event=first_production_edit,
          read_before_production_file_change=(initial_read_position<first_production_edit) if initial_read_position is not None and first_production_edit is not None else None,
          possible_shell_write_commands_for_review=possible_shell_writes,
          command_count=len(commands),nonzero_command_count=sum(x.get('exit_code') not in (None,0) for _,x in commands),
          unsuccessful_reader_command_count=sum('reader.py' in x.get('command','') and x.get('exit_code') not in (None,0) for _,x in commands),
          saved_command_output_bytes=sum(len(x.get('aggregated_output','').encode('utf-8')) for _,x in commands),
          ordinary_search_read_command_heuristic=dict(total=len(ordinary_reads),
            before_initial_read=sum(p<initial_read_position for p,_ in ordinary_reads) if initial_read_position is not None else None,
            after_initial_read=sum(p>initial_read_position for p,_ in ordinary_reads) if initial_read_position is not None else None,
            scope='Commands containing rg/Get-Content/Select-String excluding reader.py; mixed commands possible; not exhaustive.'))
        if replay:
            target=RUN/'replay'/(scheduled['id']+'.json')
            if target.exists():
                repeated=read(target)
            else:
                repeated=grade(task_map[scheduled['task_id']],changes=read(folder/'changes.json'),destination=target)
            replay_cases=sorted((x['name'],x['status']) for x in repeated.get('cases',[]))
            entry['replay_identical_cases']=replay_cases==case_rows
            entry['replay_case_count']=len(replay_cases)
            entry['replay_success']=repeated['success']
            if replay_cases!=case_rows:errors.append('replay outcome differs: '+scheduled['id'])
            print(json.dumps({k:entry[k] for k in ('id','success','read_calls','replay_identical_cases')}),flush=True)
        records.append(entry)
    report_path=RUN/'report.json'
    if report_path.exists() and not partial:
        report=read(report_path)
        for arm,row in totals.items():
            for field in ('total_tokens','graded_success'):
                if row[field]!=report['arms'][arm][field]:errors.append('report total: '+arm+'/'+field)
    out=dict(checked_utc=datetime.now(timezone.utc).isoformat(),passed=not errors,replayed=replay,
      partial=partial,allocation_closed=len(records)==len(expected_ids),
      episode_count=len(records),source_bindings=len(manifest['bindings']),independent_totals=totals,records=records,errors=errors)
    save(RUN/('accounting_progress.json' if partial else 'replay_audit.json' if replay else 'accounting_audit.json'),out)
    print(json.dumps({'passed':out['passed'],'episodes':len(records),'errors':errors,'totals':totals},indent=2))
    return not errors


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--replay',action='store_true');p.add_argument('--partial',action='store_true');a=p.parse_args()
    if a.replay and a.partial:p.error('Partial checks do not run replay grading')
    raise SystemExit(0 if audit(a.replay,a.partial) else 1)

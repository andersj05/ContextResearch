"""Independent accounting, range-state checks and trusted-test replay for v2."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.context_controller_v2.config import RUN
from experiments.dependency_memory.context_controller_v2.grading import grade,production_path
from experiments.dependency_memory.code_navigation.nav import encode


def read(path): return json.loads(path.read_text(encoding='utf-8'))
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def audit(replay=False,partial=False):
    manifest=read(RUN/'manifest.json');errors=[];records=[]
    correction_path=RUN/'runtime_correction/amendment.json'
    correction=read(correction_path) if correction_path.exists() else None
    disclosed_gaps=set(correction['permanent_accounting_gaps']) if correction else set()
    if correction:
        if digest(RUN/'manifest.json')!=correction['original_manifest_sha256']:errors.append('correction original manifest binding')
        if digest(ROOT/'scripts/resume_context_controller_v2.py')!=correction['script_sha256']:errors.append('correction resume script binding')
        verification_path=RUN/'runtime_correction/verification.json'
        if digest(verification_path)!=correction['verification_sha256']:errors.append('correction verification binding')
        verification=read(verification_path)
        for name,expected in verification['checks'].items():
            if digest(RUN/'runtime_correction'/(name+'.json'))!=expected:errors.append('correction diagnostic binding: '+name)
    for rel,expected in manifest['bindings'].items():
        if digest(ROOT/rel)!=expected:errors.append('source binding: '+rel)
    task_map={t['id']:t for t in manifest['tasks']}
    expected_ids={r['id'] for r in manifest['schedule']}
    if len(manifest['schedule'])!=32 or len(expected_ids)!=32:errors.append('allocation size or duplicate IDs')
    if len(list((RUN/'smokes').glob('*/admission.json')))>2:errors.append('smoke allocation exceeded')
    actual_ids={p.name for p in (RUN/'episodes').iterdir() if p.is_dir()}
    if actual_ids-expected_ids or (not partial and expected_ids!=actual_ids): errors.append('episode identity coverage')
    totals={arm:dict(total_tokens=0,input_tokens=0,cached_input_tokens=0,output_tokens=0,graded_success=0) for arm in manifest['arms']}
    for scheduled in manifest['schedule']:
        folder=RUN/'episodes'/scheduled['id']
        if not(folder/'result.json').exists():
            if not partial:errors.append('terminal record missing: '+scheduled['id'])
            continue
        result=read(folder/'result.json');admission=read(folder/'admission.json')
        if admission['id']!=scheduled['id'] or any(result.get(k)!=scheduled[k] for k in ('id','task_id','arm','repeat')):
            errors.append('schedule/result identity mismatch: '+scheduled['id'])
        helper_bindings=read(folder/'helper_bindings.json')
        wrapper_phase='original'
        if correction:
            if scheduled['id'] in correction['corrected_episode_ids']:wrapper_phase='guarded'
            elif scheduled['id'] not in correction['original_episode_ids']:errors.append('unclassified wrapper phase: '+scheduled['id'])
            expected_wrapper=correction['guarded_wrapper_sha256' if wrapper_phase=='guarded' else 'original_wrapper_sha256']
            if helper_bindings['test.py']!=expected_wrapper:errors.append('test-wrapper phase mismatch: '+scheduled['id'])
        for name,relative in (('reader.py','experiments/dependency_memory/context_controller_v2/controller.py'),
                              ('nav.py','experiments/dependency_memory/code_navigation/nav.py')):
            if helper_bindings.get(name)!=manifest['bindings'][relative]:errors.append('installed helper source mismatch: '+scheduled['id']+'/'+name)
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
        if result.get('unsupported_items'):errors.append('unsupported event items: '+scheduled['id'])
        receipts=[json.loads(line) for line in (folder/'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder/'calls.jsonl').exists() else []
        visible_hashes=set();packet_positions={};packets={};commands=[];file_events=[]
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
                            packet_positions.setdefault(packet_hash,position)
                            packets[packet_hash]=packet
            elif item.get('type')=='file_change':file_events.append((position,item))
        read_count=sum(x['command']=='read' for x in receipts)
        if read_count!=result['reader_calls']:errors.append('reader count: '+scheduled['id'])
        if sum(x['response_bytes'] for x in receipts)!=result['tool_response_bytes']:errors.append('response byte count: '+scheduled['id'])
        if any(x['mode']!=scheduled['arm'] for x in receipts):errors.append('wrong reader mode: '+scheduled['id'])
        if any(x.get('quality_weight',1800)!=1800 for x in receipts):errors.append('quality weight changed: '+scheduled['id'])
        state_issues=[];previous={}
        for number,receipt in enumerate(receipts):
            if receipt.get('state_parse_error') or receipt['state_before']!=previous:
                state_issues.append('state chain at '+str(number))
            packet=packets.get(receipt['response_sha256'])
            after=receipt['state_after'].get('files',{})
            before=receipt['state_before'].get('files',{})
            if packet is not None:
                if len(encode(packet))!=receipt['response_bytes']:
                    state_issues.append('packet byte count at '+str(number))
                if sum(len(x.get('text','').encode('utf-8')) for x in packet.get('items',[]))!=receipt['source_bytes']:
                    state_issues.append('source byte count at '+str(number))
                expected={}
                for path,item in after.items():
                    prior=before.get(path,{})
                    lines=set()
                    if prior.get('sha256')==item['sha256']:
                        for start,end in prior.get('ranges',[]):lines.update(range(start,end+1))
                    expected[path]=lines
                for item in packet.get('items',[]):
                    if item.get('text') and 'start_line' in item and item['end_line']>=item['start_line']:
                        expected.setdefault(item['path'],set()).update(range(item['start_line'],item['end_line']+1))
                actual={path:{n for start,end in item['ranges'] for n in range(start,end+1)} for path,item in after.items()}
                if expected!=actual:state_issues.append('unobserved source ranges at '+str(number))
                if receipt['response_bytes']>packet.get('budget_bytes',packet.get('max_bytes',2_000_000)):
                    state_issues.append('response over budget at '+str(number))
            previous=receipt['state_after']
        if state_issues:errors.append('state/packet audit '+scheduled['id']+': '+', '.join(state_issues))
        probe=read(RUN/'sandbox_probes'/(scheduled['id']+'.json'))
        if probe['exit_code'] or '"all_denied": true' not in probe['stdout'] or '"origins_ok": true' not in probe['stdout'] or '"test_wrapper_ok": true' not in probe['stdout']:errors.append('failed boundary: '+scheduled['id'])
        trusted=read(folder/'grade.json')
        statuses={x['name']:x['status'] for x in trusted.get('cases',[])}
        case_rows=sorted((x['name'],x['status']) for x in trusted.get('cases',[]))
        case_counts={status:sum(s==status for _,s in case_rows) for status in ('passed','failure','error','skipped')}
        expected_counts=case_counts if 'cases' in trusted else None
        if expected_counts!=result['grade_counts']:errors.append('grade case counts: '+scheduled['id'])
        independently_passed=bool(case_rows) and trusted['exit_code']==0 and all(v not in ('failure','error') for _,v in case_rows)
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
        if read_count==0:errors.append('required initial read absent: '+scheduled['id'])
        if initial_read_position is not None and first_production_edit is not None and initial_read_position>=first_production_edit:
            errors.append('production edit before required read: '+scheduled['id'])
        ordinary_reads=[(p,x) for p,x in commands if 'reader.py' not in x.get('command','') and
                        re.search(r'\b(?:rg|Get-Content|Select-String)\b',x.get('command',''),re.I)]
        ordinary_file_reads=[(p,x) for p,x in commands if 'reader.py' not in x.get('command','') and
                             re.search(r'\b(?:Get-Content|Select-String)\b',x.get('command',''),re.I)]
        possible_shell_writes=[dict(event_index=p,command=x['command'],exit_code=x.get('exit_code'))
                               for p,x in commands if re.search(r'write_text|write_bytes|Set-Content|Add-Content|Out-File|open\(.+[\"\x27][wa][b+]*[\"\x27]',x.get('command',''),re.I)]
        entry=dict(id=scheduled['id'],usage_matches=bool(usage and turns),success=independently_passed,
          wrapper_phase=wrapper_phase,disclosed_accounting_gap=scheduled['id'] in disclosed_gaps,
          native_known_completion=result['known_completion'],native_timed_out=result['timed_out'],
          prompt_file_sha256=digest(folder/'prompt.txt'),prompt_stdin_text_sha256=prompt_text_hash,
          trusted_case_count=len(case_rows),
          trusted_grade_exit_code=trusted['exit_code'],trusted_grade_timed_out=trusted['exit_code'] is None,
          read_calls=read_count,receipt_count=len(receipts),state_audit_issues=state_issues,visible_full_packet_matches=sum(x['response_sha256'] in visible_hashes for x in receipts),
          shell_reader_commands=[dict(event_index=p,command=x['command'],exit_code=x.get('exit_code')) for p,x in commands if 'reader.py' in x.get('command','')],
          file_change_events=[dict(event_index=p,changes=x.get('changes',[])) for p,x in file_events],
          production_paths=[x['path'] for x in read(folder/'changes.json') if production_path(task_map[scheduled['task_id']],x['path'])],
          initial_visible_read_event=initial_read_position,first_production_file_change_event=first_production_edit,
          read_before_production_file_change=(initial_read_position<first_production_edit) if initial_read_position is not None and first_production_edit is not None else None,
          possible_shell_write_commands_for_review=possible_shell_writes,
          command_count=len(commands),nonzero_command_count=sum(x.get('exit_code') not in (None,0) for _,x in commands),
          unsuccessful_reader_command_count=sum('reader.py' in x.get('command','') and x.get('exit_code') not in (None,0) for _,x in commands),
          saved_command_output_bytes=sum(len(x.get('aggregated_output','').encode('utf-8')) for _,x in commands),
          ordinary_file_read_command_heuristic=dict(total=len(ordinary_file_reads),
            before_initial_read=sum(p<initial_read_position for p,_ in ordinary_file_reads) if initial_read_position is not None else None,
            after_initial_read=sum(p>initial_read_position for p,_ in ordinary_file_reads) if initial_read_position is not None else None,
            scope='Commands containing Get-Content/Select-String excluding reader.py; may read tests, metadata or mixed content; not proof of overlapping source.'),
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
            entry['replay_same_completion_kind']=(repeated['exit_code'] is None)==(trusted['exit_code'] is None)
            if replay_cases!=case_rows or repeated['success']!=independently_passed or not entry['replay_same_completion_kind']:errors.append('replay outcome differs: '+scheduled['id'])
            print(json.dumps({k:entry[k] for k in ('id','success','read_calls','replay_identical_cases')}),flush=True)
        records.append(entry)
    report_path=RUN/'report.json'
    if report_path.exists() and not partial:
        report=read(report_path)
        for arm,row in totals.items():
            for field in ('total_tokens','graded_success'):
                if row[field]!=report['arms'][arm][field]:errors.append('report total: '+arm+'/'+field)
    disclosed_errors={prefix+identity for identity in disclosed_gaps
                      for prefix in ('missing known usage: ','unknown completion: ')}
    integrity_errors=[error for error in errors if error not in disclosed_errors]
    replay_passed=(replay and len(records)==len(expected_ids) and all(
        r.get('replay_identical_cases') and r.get('replay_same_completion_kind') and r.get('replay_success')==r['success'] for r in records))
    out=dict(checked_utc=datetime.now(timezone.utc).isoformat(),passed=not errors,replayed=replay,
      complete_accounting=not any(not r['usage_matches'] or not r['native_known_completion'] for r in records) and len(records)==len(expected_ids),
      data_integrity_passed=not integrity_errors,integrity_errors=integrity_errors,
      patch_replay_passed=bool(replay_passed),disclosed_accounting_gaps=sorted(disclosed_gaps),
      partial=partial,allocation_closed=len(records)==len(expected_ids),
      episode_count=len(records),source_bindings=len(manifest['bindings']),independent_totals=totals,records=records,errors=errors)
    save(RUN/('accounting_progress.json' if partial else 'replay_audit.json' if replay else 'accounting_audit.json'),out)
    print(json.dumps({'passed':out['passed'],'data_integrity_passed':out['data_integrity_passed'],
      'patch_replay_passed':out['patch_replay_passed'],'episodes':len(records),'errors':errors,'totals':totals},indent=2))
    return not errors


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--replay',action='store_true');p.add_argument('--partial',action='store_true');a=p.parse_args()
    if a.replay and a.partial:p.error('Partial checks do not run replay grading')
    raise SystemExit(0 if audit(a.replay,a.partial) else 1)

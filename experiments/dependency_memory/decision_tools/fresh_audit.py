"""Independent artifact checks and pristine-source replay of every saved patch."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import tarfile
from .fresh_common import ROOT, RUN, read, write, digest, now
from .fresh_grade import grade, stable_case_name, verify_clock_parameters
from . import exposure
from .fresh_analysis import summarize


def files_from_archive(path):
    result={}
    with tarfile.open(path) as stream:
        for member in stream.getmembers():
            if member.isfile():
                relative='/'.join(Path(member.name).parts[1:])
                result[relative]=stream.extractfile(member).read()
    return result


def independent_usage(events):
    completions=[e.get('usage') for e in events if e.get('type')=='turn.completed']
    required=('input_tokens','cached_input_tokens','output_tokens')
    if not completions or any(not isinstance(row,dict) or any(key not in row for key in required) for row in completions):
        return None
    keys=required+('reasoning_output_tokens','cache_write_input_tokens')
    for row in completions:
        if any(type(row.get(key,0)) is not int or row.get(key,0)<0 for key in keys) or row['cached_input_tokens']>row['input_tokens']:
            raise ValueError('Invalid terminal counters')
    counts={key:sum(row.get(key,0) for row in completions) for key in keys}
    counts['total_tokens']=counts['input_tokens']+counts['output_tokens']
    counts['uncached_input_plus_output']=counts['input_tokens']-counts['cached_input_tokens']+counts['output_tokens']
    return counts


def verify_packet(packet, call, sources=None):
    raw=exposure.bundle.nav.encode(packet)
    if hashlib.sha256(raw).hexdigest()!=call['response_sha256']:
        raise ValueError('Captured packet differs from receipt')
    if len(raw)>packet['budget_bytes'] or len(raw)!=call['response_bytes']:
        raise ValueError('Captured packet violates byte accounting')
    if packet.get('snapshot_sha256')!=call.get('snapshot_sha256'):
        raise ValueError('Captured packet snapshot differs from receipt')
    if sources is None:
        return
    for item in packet.get('items',[]):
        original=sources[item['path']]
        if item['source_sha256']!=hashlib.sha256(original).hexdigest():
            raise ValueError('Captured source hash differs from pristine input')
        lines=original.decode('utf-8').splitlines(keepends=True)
        start,end=item['start_line'],item['end_line']
        if type(start) is not int or type(end) is not int or not 1<=start<=end<=len(lines):
            raise ValueError('Captured source range is invalid')
        if item['text']!=''.join(lines[start-1:end]):
            raise ValueError('Captured source is not literal pristine input')


def retain_replay_receipt(path, entry):
    if path.exists():
        if read(path)!=entry:
            raise ValueError('Existing replay receipt differs from retained grades: '+entry['id'])
    else:
        write(path,entry)


def audit():
    manifest=read(RUN/'manifest.json')
    for frozen in (manifest,read(RUN/'analysis_freeze.json')):
        for relative,expected in frozen['bindings'].items():
            if digest(ROOT/relative)!=expected:
                raise ValueError('Frozen input changed: '+relative)
    tasks={task['id']:task for task in manifest['tasks']}
    sources={identity:files_from_archive(RUN/'source_archives'/task.get('archive_name',identity+'.tar.gz')) for identity,task in tasks.items()}
    public_fixture=files_from_archive(RUN/'runtime_assets/toml-test.tar.gz')
    for identity,task in tasks.items():
        if task['repo']=='python-poetry/tomlkit':
            sources[identity].update({'tests/toml-test/'+path:raw for path,raw in public_fixture.items()})
    rows=[];threads=[]
    for row in manifest['schedule']:
        folder=RUN/'episodes'/row['id']
        if not (folder/'result.json').exists():
            raise ValueError('Every scheduled identity must have a terminal disposition before final audit: '+row['id'])
        result=read(folder/'result.json');admission=read(folder/'admission.json')
        if admission['id']!=row['id'] or digest(folder/'prompt.txt')!=row['prompt_sha256'] or admission['prompt_sha256']!=row['prompt_sha256']:
            raise ValueError('Admission/prompt binding mismatch')
        events=[json.loads(line) for line in (folder/'events.jsonl').read_text(encoding='utf-8').splitlines()]
        if independent_usage(events)!=result['usage']:
            raise ValueError('Saved usage differs from independently totaled terminal counters')
        threads.extend(e['thread_id'] for e in events if e.get('type')=='thread.started')
        helpers=read(folder/'helper_bindings.json')
        for name,path in [('reader.py','experiments/dependency_memory/decision_tools/bundle.py'),
                          ('source_views.py','experiments/dependency_memory/context_controller_v2/controller.py'),
                          ('nav.py','experiments/dependency_memory/code_navigation/nav.py')]:
            if helpers[name]!=manifest['bindings'][path]:
                raise ValueError('Installed source helper differs from frozen implementation')
        config=(json.dumps({'mode':row['arm'],'telemetry':True},indent=2)+'\n').encode()
        if helpers['config.json']!=hashlib.sha256(config).hexdigest():
            raise ValueError('Installed arm differs from allocation')
        probe=read(RUN/'sandbox'/(row['id']+'.json'))
        observed=next(obj for obj in exposure.json_objects(probe['stdout']) if 'source_snapshot_sha256' in obj)
        calls=[json.loads(line) for line in (folder/'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder/'calls.jsonl').exists() else []
        packets=[]
        for event in events:
            if event.get('type')=='item.completed' and event.get('item',{}).get('type')=='command_execution':
                packets.extend(exposure.json_objects(event['item'].get('aggregated_output','')))
        audited,exact,capture_gaps,later_reads=0,0,[],0
        for call in calls:
            if call.get('command')!='read' or not call.get('response_sha256'):
                continue
            packet=next((p for p in packets if hashlib.sha256(exposure.bundle.nav.encode(p)).hexdigest()==call['response_sha256']),None)
            if packet is None:
                capture_gaps.append(call['response_sha256']);continue
            verify_packet(packet,call)
            audited+=1
            if call.get('snapshot_sha256')!=observed['source_snapshot_sha256']:
                later_reads+=1;continue
            verify_packet(packet,call,sources[row['task_id']])
            exact+=1
        trusted=read(RUN/result['grade_path'])
        if result['success']!=trusted['success'] or result['grade_counts']!=trusted['counts']:
            raise ValueError('Saved grade summary differs from trusted execution')
        rows.append({'id':row['id'],'known_completion':result['known_completion'],
            'helper_unchanged':result['helper_unchanged'],'probe_passed':observed['passed'],
            'usage_observed':result['usage'] is not None,
            'captured_budget_audited_reads':audited,'pristine_exact_reads':exact,
            'later_reads_without_source_reconstruction':later_reads,'capture_gaps':capture_gaps,
            'reported_tokens':result['usage']['total_tokens'] if result['usage'] else None})
    if len(threads)!=len(set(threads)) or len(threads)!=32:
        raise ValueError('Native sessions are not 32 distinct recorded threads')
    report={'completed_utc':now(),'data_integrity_passed':all(r['helper_unchanged'] and r['probe_passed'] for r in rows),
            'complete_accounting':all(r['known_completion'] and r['usage_observed'] for r in rows),'episodes':rows,
            'source_scope':'Literal source audit covers completely captured pristine reads; later changed-source reads and capture gaps are reported, not silently accepted as verified.',
            'audit_source_sha256':digest(__file__),'analysis':summarize()}
    write(RUN/'artifact_audit.json',report)
    print(json.dumps({k:report[k] for k in ('data_integrity_passed','complete_accounting')}))


def replay():
    manifest=read(RUN/'manifest.json');tasks={task['id']:task for task in manifest['tasks']}
    rows=[]
    for row in manifest['schedule']:
        task=tasks[row['task_id']]
        if task['repo']=='marshmallow-code/marshmallow':verify_clock_parameters(task)
        folder=RUN/'episodes'/row['id'];result=read(folder/'result.json')
        original=read(RUN/result['grade_path'])
        replay_path=RUN/'grading'/('replay-'+row['id']+'.json')
        repeated=read(replay_path) if replay_path.exists() else grade(task,'replay-'+row['id'],changes=read(folder/'changes.json'))
        cases=lambda record:Counter((stable_case_name(task,c['name']),c['status']) for c in record['cases'])
        equal=original['success']==repeated['success'] and original['counts']==repeated['counts'] and cases(original)==cases(repeated)
        entry={'id':row['id'],'matched':equal,'success':repeated['success'],'case_outcomes':len(repeated['cases']),
               'original_grade_sha256':digest(RUN/result['grade_path']),'replay_grade_sha256':digest(replay_path)}
        retain_replay_receipt(RUN/'replay'/(row['id']+'.json'),entry)
        rows.append(entry);print(json.dumps(entry),flush=True)
    write(RUN/'replay_summary.json',{'completed_utc':now(),'passed':len(rows)==32 and all(r['matched'] for r in rows),
        'episodes':rows,'case_outcomes':sum(r['case_outcomes'] for r in rows),'audit_source_sha256':digest(__file__)})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('audit','replay'))
    globals()[parser.parse_args().action]()

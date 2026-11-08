"""Reconcile diagnostic partitions and inspect source directly from frozen archives."""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tokenize

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT/'experiments/dependency_memory/results/decision_tools_fresh_2026-11-06'
RUN = ROOT/'experiments/dependency_memory/results/quality_objective_diagnostic_2026-11-08'
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def archive(path):
    with tarfile.open(path) as stream:
        return {m.name.split('/',1)[1]:stream.extractfile(m).read() for m in stream.getmembers()
                if m.isfile() and '/' in m.name}


def main():
    reports = [read(RUN/name/'summary.json') for name in ('attempt-01','attempt-02')]
    assert reports[0]['paired']==16 and len(reports[0]['unreconstructed'])==16
    assert reports[1]['paired']==16 and not reports[1]['unreconstructed']
    assert all(not r['changed_inputs'] and r['model_calls']==0 for r in reports)
    assert {r['id'] for r in reports[1]['rows']} == set(reports[0]['unreconstructed'])
    assert all(r['original_arm']=='reader' for r in reports[1]['rows'])
    bindings = {}
    for name in ('attempt-01','attempt-02'):
        folder=RUN/name
        for p,digest in read(folder/'manifest.json')['bindings_sha256'].items():
            path=ROOT/p
            if name=='attempt-01' and path.name=='quality_ablation.py':
                path=folder/'generator.py.txt'
            assert sha(path)==digest, p
        for path in (folder/'summary.json',folder/'manifest.json',folder/'generator.py.txt'):
            bindings[path.relative_to(ROOT).as_posix()]=sha(path)
    tasks=read(OLD/'tasks.json')
    fixtures=archive(OLD/'runtime_assets/toml-test.tar.gz')
    sources={}
    for task in tasks:
        path=OLD/'source_archives'/task.get('archive_name',task['id']+'.tar.gz')
        sources[task['id']]=archive(path)
        if task['repo']=='python-poetry/tomlkit':
            sources[task['id']].update({'tests/toml-test/'+p:v for p,v in fixtures.items()})
        bindings[path.relative_to(ROOT).as_posix()]=sha(path)
    schedule=read(OLD/'manifest.json')['schedule']
    expected={}
    for e in schedule:
        calls=[json.loads(line) for line in (OLD/'episodes'/e['id']/'calls.jsonl').read_text(encoding='utf-8').splitlines()]
        for n,c in enumerate(calls):
            if c['command']=='read': expected[e['id']+'--read'+str(n)]=c
    records=[]
    totals={mode:Counter() for mode in ('cost','bundle')}
    per_task={t['id']:{'requests':0,'source_differences':0,'cost_bytes':0,'bundle_bytes':0} for t in tasks}
    for name in ('attempt-01','attempt-02'):
        for path in sorted((RUN/name/'requests').glob('*.json')):
            row=read(path)
            bindings[path.relative_to(ROOT).as_posix()]=sha(path)
            if row['disposition']!='paired':continue
            original=expected[row['id']]
            assert row['state_before']==original['state_before'] and row['roots']==original['roots']
            assert row['original_packet_sha256']==original['response_sha256'] and row['original_replay_identical']
            packet_ranges={}
            for mode in ('cost','bundle'):
                value=row['pair'][mode]; packet=value['packet']; receipt=value['audit']
                encoded=(json.dumps(packet,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
                assert len(encoded)==packet['response_bytes']<=row['arguments']['max_bytes']
                assert packet['snapshot_sha256']==original['snapshot_sha256']
                ranges=set(); lines_checked=0
                for item in packet.get('items',[]):
                    if not item.get('text'):continue
                    raw=sources[row['task_id']][item['path']]
                    assert hashlib.sha256(raw).hexdigest()==item['source_sha256']
                    encoding,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
                    lines=raw.decode(encoding).splitlines(keepends=True)
                    start,end=item['start_line'],item['end_line']
                    assert 1<=start<=end<=len(lines) and ''.join(lines[start-1:end])==item['text']
                    ranges.update((item['path'],n) for n in range(start,end+1))
                    lines_checked+=end-start+1
                assert lines_checked==value['verified_archive_lines']
                packet_ranges[mode]=ranges
                totals[mode].update(packet_bytes=len(encoded), verified_source_lines=lines_checked,
                    support_definitions=receipt.get('support_selected',0), public_test_views=receipt.get('selected_public_tests',0),
                    optimizer_states=receipt.get('optimizer_states',0), selection_seconds=value['seconds'],
                    uncovered_evidence_score=receipt.get('uncovered_evidence_score',0),
                    predicted_future_bytes=receipt.get('predicted_future_bytes',0))
                per_task[row['task_id']][mode+'_bytes']+=len(encoded)
                if receipt.get('view')=='full_roots_selected_support':
                    assert receipt['root_complete'] and receipt['quality_weight']==(0 if mode=='cost' else 1800)
                else:
                    totals[mode]['nonoptimized_reads']+=1
            assert row['source_ranges_identical']==(packet_ranges['cost']==packet_ranges['bundle'])
            assert row['quality_only_source_lines']==len(packet_ranges['bundle']-packet_ranges['cost'])
            assert row['cost_only_source_lines']==len(packet_ranges['cost']-packet_ranges['bundle'])
            per_task[row['task_id']]['requests']+=1
            per_task[row['task_id']]['source_differences']+=not row['source_ranges_identical']
            records.append({'id':row['id'],'attempt':name,'source_different':not row['source_ranges_identical'],
                            'packet_identical':row['packets_identical'],'views_different':not row['selected_views_identical']})
    assert len(records)==len({r['id'] for r in records})==len(expected)==32
    assert {r['id'] for r in records}==set(expected)
    bindings[Path(__file__).relative_to(ROOT).as_posix()]=sha(Path(__file__))
    result={'passed':True,'model_calls':0,'requests':len(records),'tasks':len(per_task),
        'source_differences':sum(r['source_different'] for r in records),
        'identical_packets':sum(r['packet_identical'] for r in records),
        'view_differences':sum(r['views_different'] for r in records),
        'initial_unreconstructed_retained':reports[0]['unreconstructed'],
        'historical_display_time_reused_for_reader_replays':16,
        'totals':{k:dict(v) for k,v in totals.items()},'per_task':per_task,'records':records,'bindings_sha256':bindings,
        'scope':'Independent partition/bytes/archive audit; not an independent implementation of the selector or an agent-performance estimate.'}
    with (RUN/'audit.json').open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('records','bindings_sha256','initial_unreconstructed_retained')}))


if __name__=='__main__':main()

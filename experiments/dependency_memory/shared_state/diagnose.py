"""Apply state views to every old C79 requested root, without new model calls."""
import json
from pathlib import Path
import time
from . import inspect as state
from ..decision_tools import fresh_grade
from ..decision_tools.exposure import ROOT, read, write, digest, now

RUN = ROOT / 'experiments/dependency_memory/results/shared_state_development_2026-11-08'
OLD = ROOT / 'experiments/dependency_memory/results/decision_tools_fresh_2026-11-06'
WORK = ROOT / 'build/shared-state/development-20261108'


def main():
    if (RUN / 'summary.json').exists():
        raise FileExistsError('Never overwrite the development diagnostic')
    tasks = read(OLD / 'tasks.json')
    indexes = {}
    for task in tasks:
        folder = WORK / task['id']
        if not folder.exists():
            fresh_grade.materialize(task, folder)
        indexes[task['id']] = state.nav.Index(folder)
    rows, bindings = [], {}
    for episode in read(OLD / 'manifest.json')['schedule']:
        input_path = OLD / 'episodes' / episode['id'] / 'calls.jsonl'
        bindings[input_path.relative_to(ROOT).as_posix()] = digest(input_path)
        index = indexes[episode['task_id']]
        calls = [json.loads(line) for line in input_path.read_text(encoding='utf-8').splitlines()]
        for call_index, call in enumerate(calls):
            if call['command'] != 'read':
                continue
            if index.snapshot != call['snapshot_sha256']:
                raise ValueError('Original source snapshot differs: ' + episode['id'])
            for root_index, root in enumerate(call['roots']):
                started = time.perf_counter()
                identity = episode['id'] + '--read' + str(call_index) + '--root' + str(root_index)
                record = {'id': identity, 'task_id': episode['task_id'], 'root': root}
                try:
                    packet = state.inspect(index, root, max_bytes=12000)
                except ValueError as error:
                    record.update(disposition='unsupported_scope', reason=str(error))
                else:
                    raw = state.nav.encode(packet)
                    if len(raw) != packet['response_bytes'] or len(raw) > 12000:
                        raise AssertionError('Byte-accounting mismatch')
                    source_lines = 0
                    def verify(path, sha, event):
                        if index.files[path]['sha256'] != sha or event['text'] != index.files[path]['lines'][event['line'] - 1]:
                            raise AssertionError('Source evidence differs')
                    if 'error' not in packet:
                        target = packet['target']
                        for event in packet['target_accesses'] + packet['inherited_operations']:
                            verify(target['path'], target['source_sha256'], event)
                            source_lines += 1
                        for item in packet['items']:
                            for event in item['accesses']:
                                verify(item['symbol']['path'], item['symbol']['source_sha256'], event)
                                source_lines += 1
                    calls_to = {edge['to'] for edge in index.outgoing[root]}
                    related = {item['symbol']['id'] for item in packet['items']}
                    record.update(disposition='metadata_refusal' if 'error' in packet else 'view',
                        response_bytes=len(raw), related_methods=len(related),
                        methods_without_direct_call=len(related-calls_to), verified_source_lines=source_lines,
                        truncated=packet['truncated'], packet=packet)
                record['seconds'] = time.perf_counter() - started
                write(RUN / 'views' / (identity + '.json'), record)
                rows.append({k:v for k,v in record.items() if k != 'packet'})
    for path in list(Path(__file__).parent.glob('*.py')) + [Path(__file__).parent / 'DIAGNOSTIC.md']:
        bindings[path.relative_to(ROOT).as_posix()] = digest(path)
    result = {'recorded_utc': now(), 'kind': 'Old-request syntactic state-view diagnostic', 'model_calls': 0,
        'source_bindings': bindings, 'requests': len(rows),
        'dispositions': {name: sum(r['disposition'] == name for r in rows)
                         for name in ('view','metadata_refusal','unsupported_scope')},
        'views_with_extra_candidate_methods': sum(r.get('methods_without_direct_call',0)>0 for r in rows),
        'verified_source_lines': sum(r.get('verified_source_lines',0) for r in rows),
        'total_response_bytes': sum(r.get('response_bytes',0) for r in rows),
        'index_seconds': sum(i.index_seconds for i in indexes.values()),
        'view_seconds': sum(r['seconds'] for r in rows), 'rows': rows,
        'limits': ['Old repeated requests, not independent tasks or native outcomes.',
                   'Extra candidate relationships do not establish relevance, dataflow completeness or repair benefit.',
                   'Per-root byte allowance differs from a combined multi-root packet.']}
    write(RUN / 'summary.json', result)
    print(json.dumps({k:v for k,v in result.items() if k not in {'source_bindings','rows'}}, indent=2))


if __name__ == '__main__':
    main()

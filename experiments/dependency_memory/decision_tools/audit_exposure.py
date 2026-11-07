"""Replay both authored patches and audit captured native exposure evidence."""
import hashlib
import json
from pathlib import Path
from . import exposure as e


def main():
    manifest = e.read(e.RUN / 'manifest.json')
    corrections = e.read(e.RUN / 'git_path_correction.json')
    for rel, expected in {**manifest['bindings'], **corrections['bindings']}.items():
        if e.digest(e.ROOT / rel) != expected:
            raise ValueError('Bound input changed: ' + rel)
    rows = []
    for allocation in manifest['schedule']:
        identity = allocation['id']
        folder = e.RUN / 'episodes' / identity
        result = e.read(folder / 'result.json')
        events = [json.loads(line) for line in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
        calls = [json.loads(line) for line in (folder / 'helper_calls.jsonl').read_text(encoding='utf-8').splitlines()]
        captured = []
        for index, event in enumerate(events):
            if event.get('type') != 'item.completed':
                continue
            item = event.get('item', {})
            if item.get('type') == 'command_execution':
                for packet in e.json_objects(item.get('aggregated_output', '')):
                    if packet.get('version') == e.bundle.VERSION:
                        captured.append((index, packet))
        exact = []
        for index, packet in captured:
            raw = e.bundle.nav.encode(packet)
            receipt = next((c for c in calls if c.get('response_sha256') == hashlib.sha256(raw).hexdigest()), None)
            if receipt is None:
                raise ValueError('Captured packet has no matching receipt')
            for item in packet['items']:
                source = allocation['files'][item['path']]
                lines = source.splitlines(keepends=True)
                if item['text'] != ''.join(lines[item['start_line']-1:item['end_line']]):
                    raise ValueError('Literal source differs from frozen fixture')
                if item['source_sha256'] != hashlib.sha256(source.encode()).hexdigest():
                    raise ValueError('Source hash differs')
            if len(raw) > packet['budget_bytes']:
                raise ValueError('Response exceeds its declared byte budget')
            exact.append(index)
        edits = [i for i,event in enumerate(events) if event.get('type')=='item.completed'
                 and event.get('item',{}).get('type')=='file_change']
        planners = [i for i,event in enumerate(events) if event.get('type')=='item.completed'
                    and event.get('item',{}).get('type')=='command_execution'
                    and 'planner.py' in event['item'].get('command','') and event['item'].get('exit_code')==0]
        before_edit = bool(exact and edits and min(exact) < min(edits))
        planner_before_reads = identity != 'planner' or bool(planners and exact and min(planners) < min(exact))
        replay_folder = e.install_fixture(e.WORK / 'independent_replay' / identity, identity)
        if e.snapshot(replay_folder) != allocation['files']:
            raise ValueError('Replay source differs from frozen fixture')
        e.apply_production_changes(replay_folder, e.read(folder / 'changes.json'))
        grade = e.run_local_tests(replay_folder)
        e.write(e.RUN / 'replay' / (identity + '.json'), grade)
        original_grade = e.read(folder / 'grade.json')
        stable_cases = lambda text: [line for line in text.splitlines() if line.startswith('test_')]
        replay_equal = (grade['exit_code'] == original_grade['exit_code'] == 0 and not grade['timed_out']
                        and stable_cases(grade['stderr']) == stable_cases(original_grade['stderr']))
        rows.append({'id':identity,'exact_captured_packets':len(exact),
                     'captured_read_before_first_recorded_edit':before_edit,
                     'planner_before_helper_source_read':planner_before_reads,
                     'independent_replay_passed':replay_equal,'native_exposure_passed':result['exposure_passed'],
                     'wall_seconds':result['wall_seconds'],'usage':result['usage'],
                     'tool_errors':[c for c in calls if c.get('error')]})
    passed = all(row['exact_captured_packets'] and row['captured_read_before_first_recorded_edit']
                 and row['planner_before_helper_source_read'] and row['independent_replay_passed']
                 and row['native_exposure_passed'] for row in rows)
    evidence = [p for parent in ('episodes','replay','sandbox') for p in (e.RUN / parent).rglob('*') if p.is_file()]
    report = {'completed_utc':e.now(),'passed':passed,'rows':rows,
              'audit_source_sha256':e.digest(__file__),
              'bindings':{p.relative_to(e.RUN).as_posix():e.digest(p) for p in evidence},
              'limits':['Two authored prescribed-use episodes, not a reader comparison or practical-gain result.',
                        'The planner receives a supplied model; its output is exposed but policy-following or calibrated beliefs are not established.',
                        'Event ordering covers recorded helper commands and file-change events, not inaccessible server internals.']}
    e.write(e.RUN / 'audit.json',report)
    print(json.dumps({'passed':passed,'identities':len(rows),'total_tokens':sum(r['usage']['total_tokens'] for r in rows)}))
    return passed


if __name__ == '__main__':
    raise SystemExit(0 if main() else 1)

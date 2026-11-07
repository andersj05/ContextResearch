"""Read-only verification of the completed native source-bundle evidence."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def verify():
    from experiments.dependency_memory.decision_tools.fresh_common import RUN, read, digest
    from experiments.dependency_memory.decision_tools.fresh_analysis import summarize
    from experiments.dependency_memory.decision_tools import fresh_audit as audit, exposure
    from experiments.dependency_memory.decision_tools.fresh_grade import stable_case_name, verify_clock_parameters

    manifest = read(RUN / 'manifest.json')
    gate = read(RUN / 'final_gate.json')
    bound = {}
    for path in ('manifest.json', 'analysis_freeze.json', 'replay_unconfined/manifest.json', 'final_gate.json'):
        for relative, expected in read(RUN / path)['bindings'].items():
            if digest(ROOT / relative) != expected:
                raise ValueError('Frozen evidence changed: ' + relative)
            if relative in bound and bound[relative] != expected:
                raise ValueError('Conflicting frozen evidence bindings: ' + relative)
            bound[relative] = expected
    summary = summarize()
    saved = read(RUN / 'final_summary.json')
    artifact = read(RUN / 'artifact_audit.json')
    if summary != saved or artifact['analysis'] != saved:
        raise ValueError('Saved analysis does not reproduce from terminal records')
    if not (summary['complete_accounting'] and summary['integrity_precheck'] and
            artifact['data_integrity_passed'] and artifact['complete_accounting']):
        raise ValueError('Incomplete native accounting or integrity')

    mechanism = read(RUN / 'mechanism/final.json')
    if not mechanism['complete'] or digest(RUN / mechanism['generator_source_path']) != mechanism['generator_sha256']:
        raise ValueError('Mechanism record or exact generator is incomplete')
    for row in mechanism['episodes']:
        for name, expected in row['bindings'].items():
            if digest(RUN / 'episodes' / row['id'] / name) != expected:
                raise ValueError('Mechanism input changed: ' + row['id'] + '/' + name)
    tasks = {task['id']: task for task in manifest['tasks']}
    sources = {key: audit.files_from_archive(RUN / 'source_archives' / task.get('archive_name', key + '.tar.gz'))
               for key, task in tasks.items()}
    fixtures = audit.files_from_archive(RUN / 'runtime_assets/toml-test.tar.gz')
    for key, task in tasks.items():
        if task['repo'] == 'python-poetry/tomlkit':
            sources[key].update({'tests/toml-test/' + name: raw for name, raw in fixtures.items()})
        if task['repo'] == 'marshmallow-code/marshmallow':
            verify_clock_parameters(task)
    replay = read(RUN / 'replay_unconfined/summary.json')
    if not replay['passed'] or {row['id'] for row in replay['episodes']} != {row['id'] for row in manifest['schedule']}:
        raise ValueError('Replay does not cover the exact allocation')
    replay_rows = {row['id']: row for row in replay['episodes']}
    threads, exact_reads, outcomes = [], 0, 0
    for row in manifest['schedule']:
        folder = RUN / 'episodes' / row['id']
        native = read(folder / 'result.json')
        if digest(folder / 'prompt.txt') != row['prompt_sha256']:
            raise ValueError('Native prompt changed')
        events = [json.loads(line) for line in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
        if audit.independent_usage(events) != native['usage']:
            raise ValueError('Native terminal usage does not reproduce')
        threads.extend(event['thread_id'] for event in events if event.get('type') == 'thread.started')
        packets = {}
        for event in events:
            if event.get('type') == 'item.completed' and event.get('item', {}).get('type') == 'command_execution':
                for packet in exposure.json_objects(event['item'].get('aggregated_output', '')):
                    packets[hashlib.sha256(exposure.bundle.nav.encode(packet)).hexdigest()] = packet
        calls = [json.loads(line) for line in (folder / 'calls.jsonl').read_text(encoding='utf-8').splitlines()]
        for call in calls:
            if call.get('command') == 'read' and call.get('response_sha256'):
                packet = packets[call['response_sha256']]
                audit.verify_packet(packet, call, sources[row['task_id']])
                exact_reads += 1
        receipt = replay_rows[row['id']]
        original_path, repeated_path = RUN / native['grade_path'], RUN / receipt['replay_grade_path']
        if digest(original_path) != receipt['original_grade_sha256'] or digest(repeated_path) != receipt['replay_grade_sha256']:
            raise ValueError('Replay grade binding changed')
        original, repeated = read(original_path), read(repeated_path)
        cases = lambda record: Counter((stable_case_name(tasks[row['task_id']], case['name']), case['status'])
                                        for case in record['cases'])
        if (not receipt['matched'] or repeated['timed_out'] or original['success'] != repeated['success']
                or original['counts'] != repeated['counts'] or cases(original) != cases(repeated)
                or len(repeated['cases']) != receipt['case_outcomes']):
            raise ValueError('Individual replay outcomes differ')
        outcomes += len(repeated['cases'])
    expected = summary['practical_gate_before_independent_audit']
    if len(threads) != 32 or len(set(threads)) != 32 or exact_reads != 32 or outcomes != replay['case_outcomes']:
        raise ValueError('Session, source or replay coverage differs')
    if (gate['selected_development_gate_met'] != expected['met'] or not expected['met']
            or gate['quality_path'] != expected['quality_path'] or gate['efficiency_path'] != expected['efficiency_path']
            or gate['reader_passes'] != summary['arms']['reader']['saved_patch_passes']
            or gate['bundle_passes'] != summary['arms']['bundle']['saved_patch_passes']
            or gate['reported_token_ratio'] != summary['pooled_token_ratio']
            or gate['wall_time_ratio'] != summary['pooled_time_ratio']):
        raise ValueError('Final gate does not reproduce')
    return {'bindings': len(bound), 'native_identities': 32, 'exact_source_reads': exact_reads,
            'patch_replays': len(replay_rows), 'case_outcomes': outcomes,
            'quality_gate_met': True, 'efficiency_gate_met': False}


if __name__ == '__main__':
    print(json.dumps(verify(), indent=2))

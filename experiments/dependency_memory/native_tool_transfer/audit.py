"""Read-only receipt checks and independent pristine-source patch execution."""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tokenize
from .common import ROOT, RUN, read, write, digest, now
from .grade import grade, production_path
from .analysis import summarize
from ..decision_tools import exposure


def files_from_archive(path):
    with tarfile.open(path) as stream:
        return {'/'.join(Path(member.name).parts[1:]): stream.extractfile(member).read()
                for member in stream.getmembers() if member.isfile()}


def independent_usage(events):
    completions = [e.get('usage') for e in events if e.get('type') == 'turn.completed']
    required = ('input_tokens', 'cached_input_tokens', 'output_tokens')
    if not completions or any(not isinstance(row, dict) or any(k not in row for k in required) for row in completions):
        return None
    keys = required + ('reasoning_output_tokens', 'cache_write_input_tokens')
    for row in completions:
        if any(type(row.get(k, 0)) is not int or row.get(k, 0) < 0 for k in keys) or row['cached_input_tokens'] > row['input_tokens'] or row.get('reasoning_output_tokens', 0) > row['output_tokens']:
            raise ValueError('Invalid terminal usage counters')
    counts = {key: sum(row.get(key, 0) for row in completions) for key in keys}
    counts['total_tokens'] = counts['input_tokens'] + counts['output_tokens']
    counts['uncached_input_plus_output'] = counts['total_tokens'] - counts['cached_input_tokens']
    return counts


def retain_replay_receipt(path, entry):
    if path.exists():
        if read(path) != entry:
            raise ValueError('Existing replay receipt differs from retained grade')
    else:
        write(path, entry)


def source_versions(task, changes):
    """Bind exact raw archive and final patch bytes, without importing source."""
    original = files_from_archive(RUN / 'source_archives' / (task['id'] + '.tar.gz'))
    for fixture in task.get('public_fixtures', []):
        original.update({fixture['path'] + '/' + path: raw for path, raw in
                         files_from_archive(RUN / 'runtime_assets/toml-test.tar.gz').items()})
    versions = {(path, hashlib.sha256(raw).hexdigest()): raw for path, raw in original.items()}
    for change in changes:
        before = original.get(change['path'])
        if (before.decode('utf-8') if before is not None else None) != change['before']:
            raise ValueError('Saved before-image differs from source archive: ' + change['path'])
        if change['after'] is not None:
            raw = change['after'].encode('utf-8')
            versions[change['path'], hashlib.sha256(raw).hexdigest()] = raw
    return versions


def verify_packet(packet, call, versions):
    raw = exposure.bundle.nav.encode(packet)
    if hashlib.sha256(raw).hexdigest() != call['response_sha256']:
        raise ValueError('Packet does not match its receipt')
    if len(raw) != call['response_bytes'] or len(raw) > packet['budget_bytes']:
        raise ValueError('Serialized response byte accounting failed')
    if packet.get('snapshot_sha256') != call.get('snapshot_sha256'):
        raise ValueError('Packet/receipt snapshot mismatch')
    checked, unknown = 0, []
    for item in packet.get('items', []):
        original = versions.get((item['path'], item['source_sha256']))
        if original is None:
            unknown.append({'path': item['path'], 'sha256': item['source_sha256']})
            continue
        encoding, _ = tokenize.detect_encoding(io.BytesIO(original).readline)
        lines = original.decode(encoding).splitlines(keepends=True)
        start, end = item['start_line'], item['end_line']
        if type(start) is not int or type(end) is not int or not 1 <= start <= end <= len(lines):
            raise ValueError('Invalid literal source range')
        if item['text'] != ''.join(lines[start - 1:end]):
            raise ValueError('Returned source differs from bound original/final bytes')
        checked += end - start + 1
    return {'verified_source_lines': checked, 'intermediate_versions_not_reconstructed': unknown}


def audit():
    manifest = read(RUN / 'manifest.json')
    for relative, expected in manifest['bindings'].items():
        if digest(ROOT / relative) != expected:
            raise ValueError('Frozen input changed: ' + relative)
    tasks = {t['id']: t for t in manifest['tasks']}
    rows, threads = [], []
    for row in manifest['schedule']:
        folder = RUN / 'episodes' / row['id']
        result, admission = read(folder / 'result.json'), read(folder / 'admission.json')
        if admission['id'] != row['id'] or digest(folder / 'prompt.txt') != row['prompt_sha256'] or admission['prompt_sha256'] != row['prompt_sha256']:
            raise ValueError('Admission/prompt binding mismatch')
        events = [json.loads(line) for line in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
        if independent_usage(events) != result['usage']:
            raise ValueError('Saved usage differs from terminal counters')
        threads.extend(e['thread_id'] for e in events if e.get('type') == 'thread.started')
        helpers = read(folder / 'helper_bindings.json')
        names = {'reader.py': 'native_tool_transfer/entry.py', 'engine.py': 'decision_tools/bundle.py',
                 'source_views.py': 'context_controller_v2/controller.py', 'nav.py': 'code_navigation/nav.py'}
        for name, path in names.items():
            if row['arm'] == 'native':
                if name in helpers:
                    raise ValueError('Native control contains a navigation implementation')
            elif helpers[name] != manifest['bindings']['experiments/dependency_memory/' + path]:
                raise ValueError('Installed helper differs from frozen implementation')
        config = (json.dumps({'mode': row['arm'], 'telemetry': True}, indent=2) + '\n').encode()
        if helpers['config.json'] != hashlib.sha256(config).hexdigest():
            raise ValueError('Installed arm differs from allocation')
        probe = read(RUN / 'sandbox' / (row['id'] + '.json'))
        observed = next(obj for obj in exposure.json_objects(probe['stdout']) if obj.get('native_access_probe'))
        calls = [json.loads(line) for line in (folder / 'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder / 'calls.jsonl').exists() else []
        if (row['arm'] == 'native' and calls) or any(call['mode'] != row['arm'] for call in calls):
            raise ValueError('Navigation telemetry violates assigned policy')
        packets = []
        for event in events:
            if event.get('type') == 'item.completed' and event.get('item', {}).get('type') == 'command_execution':
                packets.extend(exposure.json_objects(event['item'].get('aggregated_output', '')))
        versions = source_versions(tasks[row['task_id']], read(folder / 'changes.json'))
        audited, exact_lines, gaps, unknown = 0, 0, [], []
        for call in calls:
            if call.get('command') != 'read' or not call.get('response_sha256'):
                continue
            packet = next((p for p in packets if hashlib.sha256(exposure.bundle.nav.encode(p)).hexdigest() == call['response_sha256']), None)
            if packet is None:
                gaps.append(call['response_sha256'])
                continue
            checked = verify_packet(packet, call, versions)
            audited += 1
            exact_lines += checked['verified_source_lines']
            unknown.extend(checked['intermediate_versions_not_reconstructed'])
        trusted = read(RUN / result['grade_path'])
        if result['success'] != trusted['success'] or result['grade_counts'] != trusted['counts']:
            raise ValueError('Saved quality summary differs from trusted grade')
        if any(not production_path(tasks[row['task_id']], path) for path in trusted['accepted_production_paths']):
            raise ValueError('Trusted replay accepted a nonproduction change')
        rows.append({'id': row['id'], 'known_completion': result['known_completion'],
            'helper_unchanged': result['helper_unchanged'], 'policy_consistent': result['policy_consistent'],
            'probe_passed': observed['passed'] and probe['exit_code'] == 0 and not probe['timed_out'],
            'usage_observed': result['usage'] is not None, 'captured_budget_audited_reads': audited,
            'verified_source_lines': exact_lines, 'capture_gaps': gaps,
            'intermediate_versions_not_reconstructed': unknown})
    if len(threads) != 64 or len(set(threads)) != 64:
        raise ValueError('Allocation does not contain 64 distinct recorded native threads')
    report = {'completed_utc': now(), 'episodes': rows,
        'data_integrity_passed': all(r['helper_unchanged'] and r['policy_consistent'] and r['probe_passed'] for r in rows),
        'complete_accounting': all(r['known_completion'] and r['usage_observed'] for r in rows),
        'all_captured_source_verified': all(not r['capture_gaps'] and not r['intermediate_versions_not_reconstructed'] for r in rows),
        'source_scope': 'Exact original/final source bytes are checked by independent range/hash inspection. Uncaptured packets and intermediate versions remain explicitly unverified.',
        'audit_source_sha256': digest(__file__), 'analysis': summarize()}
    write(RUN / 'artifact_audit.json', report)
    print(json.dumps({k: report[k] for k in ('data_integrity_passed', 'complete_accounting', 'all_captured_source_verified')}))


def replay():
    manifest = read(RUN / 'manifest.json')
    tasks = {t['id']: t for t in manifest['tasks']}
    rows = []
    for row in manifest['schedule']:
        folder = RUN / 'episodes' / row['id']
        result = read(folder / 'result.json')
        original = read(RUN / result['grade_path'])
        replay_path = RUN / 'grading' / ('replay-' + row['id'] + '.json')
        repeated = read(replay_path) if replay_path.exists() else grade(tasks[row['task_id']], 'replay-' + row['id'], changes=read(folder / 'changes.json'))
        cases = lambda record: Counter((c['name'], c['status']) for c in record['cases'])
        equal = original['success'] == repeated['success'] and original['counts'] == repeated['counts'] and cases(original) == cases(repeated)
        entry = {'id': row['id'], 'matched': equal, 'success': repeated['success'], 'case_outcomes': len(repeated['cases']),
                 'original_grade_sha256': digest(RUN / result['grade_path']), 'replay_grade_sha256': digest(replay_path)}
        retain_replay_receipt(RUN / 'replay' / (row['id'] + '.json'), entry)
        rows.append(entry)
        print(json.dumps(entry), flush=True)
    write(RUN / 'replay_summary.json', {'completed_utc': now(), 'passed': len(rows) == 64 and all(r['matched'] for r in rows),
        'episodes': rows, 'case_outcomes': sum(r['case_outcomes'] for r in rows), 'audit_source_sha256': digest(__file__)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('audit', 'replay'))
    globals()[parser.parse_args().action]()

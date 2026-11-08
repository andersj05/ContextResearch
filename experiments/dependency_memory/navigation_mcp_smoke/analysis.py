"""Fixed observational criteria for the one authored MCP repair identity."""
import hashlib
import json
from pathlib import Path

from .workflow import RUN, read, save, unchanged
from ..navigation_mcp import telemetry


def texts(value):
    if isinstance(value, dict):
        if value.get('type') == 'text' and isinstance(value.get('text'), str):
            yield value['text']
        for child in value.values():
            yield from texts(child)
    elif isinstance(value, list):
        for child in value:
            yield from texts(child)


def packet_literal(packet, source):
    errors = []
    for item in packet.get('items', []):
        if not item.get('text'):
            continue
        content = source.get(item['path'])
        if content is None:
            errors.append('Unknown pristine source: ' + item['path'])
            continue
        raw = content.encode('utf-8')
        lines = content.splitlines(keepends=True)
        if (item['source_sha256'] != hashlib.sha256(raw).hexdigest()
                or item['text'] != ''.join(lines[item['start_line']-1:item['end_line']])):
            errors.append('Source/hash differs: ' + item['path'])
    return errors


def analyze():
    episode, before = read(RUN / 'episode/record.json'), read(RUN / 'before.json')
    events = [json.loads(line) for line in (RUN / 'episode/events.jsonl').read_text(encoding='utf-8').splitlines()]
    calls = [(i, event['item']) for i, event in enumerate(events) if event.get('type') == 'item.completed'
             and event.get('item', {}).get('type') == 'mcp_tool_call']
    intended = [(i, c) for i, c in calls if c.get('server') == 'source_navigation'
                and c.get('tool') in ('code_map', 'code_read')]
    native_packets = [text for _, c in intended for text in texts(c.get('result'))]
    inspections, instances = {}, []
    for path in sorted((RUN / 'episode/journals').glob('*.jsonl')):
        inspections[path.name] = telemetry.inspect(path)
        instances.append((path.name, [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]))
    responses = [(name, row) for name, rows in instances for row in rows if row['kind'] == 'response']
    journal_packets = [row['packet'] for _, row in responses]
    # A single active ledger avoids inventing cross-instance temporal ordering.
    active = [name for name, rows in instances if any(r['kind'] == 'request' for r in rows)]
    matched = len(active) == 1 and native_packets == journal_packets and bool(native_packets)
    commands = [row['command'] for _, rows in instances for row in rows if row['kind'] == 'request']
    reads = [row for _, row in responses if row['receipt'].get('command') == 'read']
    first_read = reads[0] if reads else None
    literal_errors = [] if first_read is None else packet_literal(json.loads(first_read['packet']), before)
    bounded = all(len(row['packet'].encode('utf-8')) <= json.loads(row['packet'])['budget_bytes'] for _, row in responses)
    ledger_ok = bool(inspections) and all(r['all_started_requests_reconciled'] for r in inspections.values())
    current_changed = unchanged(read(RUN / 'manifest.json')['bindings_sha256'])
    native = episode['native']
    complete = (episode['exit_code'] == 0 and not episode['timed_out'] and episode['failure'] is None
        and native['completed_turns'] == 1 and native['usage'] is not None
        and not native['malformed'] and not native['errors'])
    source_quality = bool(first_read) and not literal_errors and first_read['receipt'].get('root_complete') is True
    observed = (complete and not episode['changed_bindings'] and not current_changed and ledger_ok and matched
        and bounded and source_quality and 'code_map' in commands and 'code_read' in commands
        and len(intended) == len(calls))
    grading = read(RUN / 'grade-reconciliation.json')
    result = {'identity': episode['identity'], 'authored_required_use_only': True,
        'complete_native_accounting': complete, 'reported_usage': native['usage'], 'native_seconds': episode['seconds'],
        'native_mcp_calls': [c for _, c in calls], 'active_journal_instances': active,
        'journal_inspections': inspections, 'journal_commands': commands,
        'native_packets_exactly_match_journal': matched, 'all_source_packets_within_bytes': bounded,
        'first_read_pristine_source_errors': literal_errors, 'first_read_complete': source_quality,
        'first_read_optimizer_states': None if first_read is None else first_read['receipt'].get('optimizer_states'),
        'changed_bindings_at_analysis': current_changed,
        'connection_observed': observed, 'grade': grading,
        'scope': 'One authored prescribed-use fixture; no comparison or practical-gain estimate.'}
    save(RUN / 'analysis.json', result)
    print(json.dumps({k: result[k] for k in ('connection_observed', 'complete_native_accounting',
        'native_packets_exactly_match_journal', 'grade', 'reported_usage', 'native_seconds')}))
    return result


if __name__ == '__main__':
    analyze()

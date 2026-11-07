"""Descriptive tool exposure and captured-output accounting, not causal attribution."""
from collections import Counter
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re

from .fresh_common import RUN, read, write, digest, now
from . import exposure
from .fresh_audit import files_from_archive


def root_coverage(packet, sources):
    """Compare captured ranges with independently parsed original definitions."""
    rows = []
    for identity in packet.get('roots', []):
        try:
            path, symbol = identity.rsplit(':', 1)
            _, start = symbol.rsplit('@', 1)
            start = int(start)
            tree = ast.parse(sources[path].decode('utf-8'))
            definitions = [node for node in ast.walk(tree)
                           if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                           and min([node.lineno] + [d.lineno for d in node.decorator_list]) == start]
            if len(definitions) != 1:
                raise ValueError('Definition start is ambiguous or absent')
            end = definitions[0].end_lineno
            covered = set()
            for item in packet.get('items', []):
                if item.get('path') == path:
                    covered.update(range(item['start_line'], item['end_line'] + 1))
            missing = sorted(set(range(start, end + 1)) - covered)
            rows.append({'symbol': identity, 'start_line': start, 'end_line': end,
                         'complete': not missing, 'missing_lines': missing})
        except (KeyError, ValueError, SyntaxError, UnicodeError) as error:
            rows.append({'symbol': identity, 'complete': None, 'error': str(error)})
    complete = bool(rows) and all(row['complete'] is True for row in rows)
    known = bool(rows) and all(row['complete'] is not None for row in rows)
    return {'all_roots_complete': complete if known else None, 'roots': rows}


def source_observations(events, receipts, sources, pristine_snapshot, test_root):
    packets = {}
    for event in events:
        item = event.get('item', {})
        if event.get('type') == 'item.completed' and item.get('type') == 'command_execution':
            for packet in exposure.json_objects(item.get('aggregated_output', '')):
                packets[hashlib.sha256(exposure.bundle.nav.encode(packet)).hexdigest()] = packet
    rows = []
    for receipt in receipts:
        packet = packets.get(receipt.get('response_sha256'))
        row = {'response_sha256': receipt.get('response_sha256'), 'captured': packet is not None}
        if packet is not None:
            pristine = receipt.get('snapshot_sha256') == pristine_snapshot
            items = packet.get('items', [])
            row.update(pristine_snapshot=pristine,
                       test_tree_source_present=any(item['path'] == test_root or item['path'].startswith(test_root + '/') for item in items),
                       source_range_bytes=sum(len(item.get('text', '').encode('utf-8')) for item in items),
                       root_coverage=root_coverage(packet, sources) if pristine else None)
        rows.append(row)
    return rows


def command_observations(events, read_receipts):
    first_hash = next((call.get('response_sha256') for call in read_receipts), None)
    commands = []
    for event_position, event in enumerate(events):
        item = event.get('item', {})
        if event.get('type') != 'item.completed' or item.get('type') != 'command_execution':
            continue
        command = item.get('command', '')
        raw = item.get('aggregated_output', '').encode('utf-8')
        objects = exposure.json_objects(item.get('aggregated_output', ''))
        hashes = {hashlib.sha256(exposure.bundle.nav.encode(obj)).hexdigest() for obj in objects}
        commands.append({'event_position': event_position, 'native_item_id': item.get('id'),
                         'command': command, 'exit_code': item.get('exit_code'),
                         'captured_output_bytes': len(raw), 'captured_output_sha256': hashlib.sha256(raw).hexdigest(),
                         'first_read_packet_captured': bool(first_hash and first_hash in hashes),
                         'helper_command_candidate': bool(re.search(r'\.context-tool[\\/]+reader\.py', command)),
                         'search_or_read_command_candidate': bool(re.search(
                             r'Get-Content|\brg\b|read_text\(|read_bytes\(|\bfindstr\b|\bcat\b', command, re.I))})
    positions = [row['event_position'] for row in commands if row['first_read_packet_captured']]
    first = min(positions) if positions else None
    for row in commands:
        row['phase'] = ('unknown' if first is None else 'before_first_captured_read'
                        if row['event_position'] < first else 'first_captured_read_command'
                        if row['event_position'] == first else 'after_first_captured_read')
    return {'commands': commands, 'first_read_event_position': first,
            'phase_output_bytes': dict(Counter({phase: sum(row['captured_output_bytes'] for row in commands if row['phase'] == phase)
                                                for phase in sorted({row['phase'] for row in commands})})),
            'captured_output_bytes': sum(row['captured_output_bytes'] for row in commands)}


def summarize():
    manifest = read(RUN / 'manifest.json')
    tasks = {task['id']: task for task in manifest['tasks']}
    archives = {}
    rows, pending = [], []
    for scheduled in manifest['schedule']:
        folder = RUN / 'episodes' / scheduled['id']
        if not (folder / 'result.json').exists():
            pending.append(scheduled['id'])
            continue
        result = read(folder / 'result.json')
        calls = [json.loads(line) for line in (folder / 'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder / 'calls.jsonl').exists() else []
        reads = [call for call in calls if call.get('command') == 'read']
        events = [json.loads(line) for line in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
        commands = command_observations(events, reads)
        task = tasks[scheduled['task_id']]
        if task['id'] not in archives:
            archives[task['id']] = files_from_archive(RUN / 'source_archives' / task.get('archive_name', task['id'] + '.tar.gz'))
        sandbox = read(RUN / 'sandbox' / (scheduled['id'] + '.json'))
        pristine = next(obj['source_snapshot_sha256'] for obj in exposure.json_objects(sandbox['stdout']) if 'source_snapshot_sha256' in obj)
        source = source_observations(events, reads, archives[task['id']], pristine, task['test_root'])
        row = {'id': scheduled['id'], 'task_id': scheduled['task_id'], 'arm': scheduled['arm'],
               'repeat': scheduled['repeat'], 'saved_patch_success': result['success'],
               'read_count': len(reads), 'map_count': sum(call.get('command') == 'map' for call in calls),
               'optimizer_reads': sum(call.get('optimizer_states', 0) > 0 for call in reads),
               'full_roots_reported': sum(call.get('root_complete') is True for call in reads),
               'oversized_root_fallbacks': sum(call.get('view') == 'root_budget_fallback' for call in reads),
               'support_explicitly_disabled': sum(bool(call.get('explicit_support_disabled')) or
                                                  call.get('view') == 'explicit_support_disabled' for call in reads),
               'public_test_reads': sum(call.get('selected_public_tests', 0) > 0 for call in reads),
               'support_symbols_selected': sum(call.get('support_selected', 0) for call in reads),
               'selected_view_types': dict(Counter(view['view'] for call in reads for view in call.get('selected_views', []))),
               'calls_using_recorded_source': sum(call.get('known_source_lines', 0) > 0 for call in reads),
               'source_invalidations': sum(len(call.get('state_invalidated_files', [])) for call in calls),
               'helper_response_bytes': sum(call.get('response_bytes', 0) for call in calls),
               'helper_source_bytes': sum(call.get('source_bytes', 0) for call in calls),
               'helper_seconds': sum(call.get('total_seconds', 0) for call in calls),
               'search_or_read_command_candidates': sum(c['search_or_read_command_candidate'] for c in commands['commands']),
               'captured_command_output_bytes': commands['captured_output_bytes'],
               'captured_reads': sum(row['captured'] for row in source),
               'captured_pristine_complete_root_reads': sum((row.get('root_coverage') or {}).get('all_roots_complete') is True for row in source),
               'captured_pristine_incomplete_root_reads': sum((row.get('root_coverage') or {}).get('all_roots_complete') is False for row in source),
               'captured_test_tree_reads': sum(row.get('test_tree_source_present', False) for row in source),
               'source_observations': source,
               'phase_output_bytes': commands['phase_output_bytes'],
               'first_read_event_position': commands['first_read_event_position'],
               'commands': commands['commands'],
               'bindings': {name: digest(folder / name) for name in ('result.json', 'events.jsonl')
                            if (folder / name).exists()}}
        if (folder / 'calls.jsonl').exists():
            row['bindings']['calls.jsonl'] = digest(folder / 'calls.jsonl')
        rows.append(row)
    totals = {}
    fields = ('read_count', 'map_count', 'optimizer_reads', 'full_roots_reported',
              'oversized_root_fallbacks', 'support_explicitly_disabled', 'public_test_reads',
              'support_symbols_selected', 'calls_using_recorded_source', 'source_invalidations',
              'helper_response_bytes', 'helper_source_bytes', 'helper_seconds',
              'search_or_read_command_candidates', 'captured_command_output_bytes', 'captured_reads',
              'captured_pristine_complete_root_reads', 'captured_pristine_incomplete_root_reads', 'captured_test_tree_reads')
    for arm in ('reader', 'bundle'):
        group = [row for row in rows if row['arm'] == arm]
        totals[arm] = {'episodes': len(group), **{key: sum(row[key] for row in group) for key in fields},
                       'selected_view_types': dict(sum((Counter(row['selected_view_types']) for row in group), Counter())),
                       'phase_output_bytes': dict(sum((Counter(row['phase_output_bytes']) for row in group), Counter()))}
    return {'generated_utc': now(), 'complete': not pending, 'pending': pending, 'arms': totals, 'episodes': rows,
            'generator_sha256': digest(__file__),
            'scope': ['Post-admission descriptive mechanism accounting; not a changed primary analysis or gain gate.',
                      'Captured command-output bytes are not provider input tokens, retained context, or billed dollars.',
                      'Before/after marks command events around the first completely captured source-read packet; a command may contain several operations.',
                      'Search/read command labels are textual candidates with full commands retained for inspection, not an exact inventory of all source access.',
                      'Missing first-packet capture leaves phase unknown. Tool-reported complete roots and selected views are telemetry, with source fidelity audited separately.',
                      'Independent definition coverage uses original-file AST spans only for captured pristine reads; it does not measure comprehension or test relevance.',
                      'Prior-to-read variation cannot be attributed to the later source packet. None of these descriptives identifies causal mediation.']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, help='New report path beneath the frozen result root')
    args = parser.parse_args()
    if not (RUN / args.output).resolve().is_relative_to(RUN.resolve()):
        raise ValueError('Report output must remain inside the study result root')
    report = summarize()
    companion = RUN / (args.output + '.generator.py.txt')
    companion.parent.mkdir(parents=True, exist_ok=True)
    with companion.open('xb') as stream:
        stream.write(Path(__file__).read_bytes())
    report['generator_source_path'] = companion.relative_to(RUN).as_posix()
    write(RUN / args.output, report)
    print(json.dumps({'complete': report['complete'], 'arms': report['arms']}, indent=2))

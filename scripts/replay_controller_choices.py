"""Post hoc, offline comparison of menus on the actual initial read requests.

This is a mechanism diagnostic, not another agent experiment. Only requests
whose logged source snapshot matches the pinned base are eligible. No future
agent trajectory, correctness or token use is inferred from these replays.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.context_controller.config import RUN, WORK
from experiments.dependency_memory.context_controller.controller import select
from experiments.dependency_memory.code_navigation.nav import Index, encode
from experiments.dependency_memory.codex_workflow.acquire import extract


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def source_ranges(packet):
    return [dict(id=x.get('id'), start=x.get('start_line'), end=x.get('end_line'),
                 text_sha256=hashlib.sha256(x.get('text', '').encode('utf-8')).hexdigest())
            for x in packet['items']]


def initial_request(folder):
    receipts = [json.loads(s) for s in (folder / 'calls.jsonl').read_text(encoding='utf-8').splitlines()]
    first = next((r for r in receipts if r['command'] == 'read'), None)
    if first is None:
        return None, 'no read receipt'
    events = [json.loads(s) for s in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
    for position, event in enumerate(events):
        item = event.get('item', {})
        if event.get('type') != 'item.completed' or item.get('type') != 'command_execution':
            continue
        for line in item.get('aggregated_output', '').splitlines():
            try:
                packet = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(packet, dict):
                continue
            if hashlib.sha256(encode(packet)).hexdigest() != first['response_sha256']:
                continue
            command = item['command']
            question = ''
            if '--question' in command:
                match = re.search(r"--question\s+(?:'([^']*)'|\\?\"(.*?)\\?\")", command)
                if not match:
                    return None, 'question could not be parsed without guessing'
                question = next(x for x in match.groups() if x is not None)
            numeric_command = re.sub(r"--question\s+(?:'[^']*'|\\?\".*?\\?\")", '', command)
            values = {}
            for flag, default in (('--max-bytes', 12000), ('--overhead', 1000), ('--start-line', None)):
                matches = re.findall(re.escape(flag) + r'(?:\s+|=)(\d+)(?![\w.])', numeric_command)
                if flag in numeric_command and not matches:
                    return None, 'nonliteral numeric option could not be reconstructed: ' + flag
                values[flag] = int(matches[-1]) if matches else default
            return dict(receipt=first, command=command, event_index=position,
                        snapshot_sha256=packet['snapshot_sha256'], question=question,
                        index_metadata=packet['index'],
                        source_ranges=source_ranges(packet),
                        max_bytes=values['--max-bytes'], overhead=values['--overhead'],
                        start_line=values['--start-line']), None
    return None, 'full initial packet not visible in saved command output'


def replay():
    manifest = read(RUN / 'manifest.json')
    indices = {}
    rows = []
    for scheduled in manifest['schedule']:
        folder = RUN / 'episodes' / scheduled['id']
        if not (folder / 'result.json').exists():
            rows.append(dict(id=scheduled['id'], eligible=False, reason='no terminal record'))
            continue
        if not (folder / 'calls.jsonl').exists():
            rows.append(dict(id=scheduled['id'], eligible=False, reason='no tool receipts'))
            continue
        request, reason = initial_request(folder)
        if reason:
            rows.append(dict(id=scheduled['id'], eligible=False, reason=reason))
            continue
        task = scheduled['task_id']
        if task not in indices:
            destination = WORK / 'choice-replay' / 'source-only' / task
            if not destination.exists():
                extract(RUN / 'source_archives' / (task + '.tar.gz'), destination)
            indices[task] = Index(destination)
        index = indices[task]
        if index.snapshot != request['snapshot_sha256']:
            rows.append(dict(id=scheduled['id'], eligible=False, reason='initial read did not match pinned base snapshot'))
            continue
        # Actor Git enumeration may be unavailable. Inventory equality is
        # checked by the source hash; reproduce the recorded envelope too,
        # since metadata length affects the frozen byte-based objective.
        index.enumeration = request['index_metadata']['enumeration']
        index.index_seconds = request['index_metadata']['seconds']
        if index.envelope('context')['index'] != request['index_metadata']:
            rows.append(dict(id=scheduled['id'], eligible=False, reason='index metadata differs from recorded actor snapshot'))
            continue
        views = {}
        for mode in ('reader', 'batch', 'adaptive'):
            packet, receipt = select(index, request['receipt']['roots'],
                                     request['question'], mode, request['max_bytes'],
                                     request['overhead'], request['start_line'])
            views[mode] = dict(view=receipt['view'],
                               packet_sha256=hashlib.sha256(encode(packet)).hexdigest(),
                               included_support=receipt.get('included_support', []),
                               source_bytes=sum(len(x.get('text', '').encode('utf-8')) for x in packet['items']),
                               source_ranges=source_ranges(packet),
                               candidates=receipt.get('candidates', []),
                               truncated=packet.get('truncated', False))
        actual = views[scheduled['arm']]
        saved = request['receipt']
        matches = (actual['source_bytes'] == saved['source_bytes'] and actual['view'] == saved['view']
                   and actual['source_ranges'] == request['source_ranges']
                   and actual['packet_sha256'] == saved['response_sha256'])
        if scheduled['arm'] != 'reader':
            matches = (matches and actual['included_support'] == saved.get('included_support', [])
                       and actual['candidates'] == saved.get('candidates', []))
        rows.append(dict(id=scheduled['id'], eligible=True, actual_reproduced=matches,
                         same_batch_and_adaptive=views['batch']['source_ranges'] == views['adaptive']['source_ranges'],
                         request=request, views=views))
    out = dict(kind='post hoc deterministic menu replay; no model calls or downstream outcome claims',
               records=rows, eligible=sum(r['eligible'] for r in rows),
               same_batch_and_adaptive=sum(r.get('same_batch_and_adaptive', False) for r in rows),
               all_eligible_actual_choices_reproduced=all(r['actual_reproduced'] for r in rows if r['eligible']))
    (RUN / 'choice_replay.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k != 'records'}, indent=2))
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    result = replay()
    raise SystemExit(0 if result['all_eligible_actual_choices_reproduced'] else 1)

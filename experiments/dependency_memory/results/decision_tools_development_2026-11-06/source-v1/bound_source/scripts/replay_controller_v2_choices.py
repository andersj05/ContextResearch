"""Replay initial, base-snapshot requests with reader, quality and cost-only views.

This is an offline mechanism diagnostic, never a counterfactual repair result.
Run with the recorded actor Python version to preserve AST parsing behavior.
"""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tokenize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.context_controller_v2.config import RUN, WORK
from experiments.dependency_memory.context_controller_v2.controller import select
from experiments.dependency_memory.context_controller_v2.grading import runtime_metadata
from experiments.dependency_memory.code_navigation.nav import Index, encode
from experiments.dependency_memory.codex_workflow.acquire import extract


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def ranges(packet):
    return [dict(path=x['path'], start=x['start_line'], end=x['end_line'],
                 text_sha256=hashlib.sha256(x['text'].encode()).hexdigest())
            for x in packet.get('items', []) if 'text' in x]


def source_is_exact(folder,item):
    """Check literal file bytes and line slices without the index's file cache."""
    folder=Path(folder).resolve();path=(folder/item['path']).resolve()
    if not path.is_relative_to(folder):return False
    raw=path.read_bytes()
    encoding,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
    lines=raw.decode(encoding).splitlines(keepends=True)
    start,end=item['start_line'],item['end_line']
    if not (type(start) is int and type(end) is int and 1<=start<=len(lines)+1 and start-1<=end<=len(lines)):
        return False
    return (hashlib.sha256(raw).hexdigest()==item['source_sha256'] and
            item['text']==''.join(lines[start-1:end]))


def initial_request(folder):
    calls = folder / 'calls.jsonl'
    if not calls.exists():
        return None, 'No receipts'
    receipts = [json.loads(s) for s in calls.read_text(encoding='utf-8').splitlines()]
    first = next((r for r in receipts if r['command'] == 'read'), None)
    if first is None:
        return None, 'No read receipt'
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
            if not isinstance(packet, dict) or hashlib.sha256(encode(packet)).hexdigest() != first['response_sha256']:
                continue
            command = item['command']
            question = ''
            pattern = r"--question\s+(?:'([^']*)'|\\?\"(.*?)\\?\")"
            if '--question' in command:
                match = re.search(pattern, command)
                if not match:
                    return None, 'Question is not a reconstructible literal'
                question = next(v for v in match.groups() if v is not None)
            remaining = re.sub(pattern, '', command)
            options = {}
            for flag, default in (('--max-bytes', 12000), ('--start-line', None)):
                values = re.findall(re.escape(flag) + r'(?:\s+|=)(\d+)(?![\w.])', remaining)
                if flag in remaining and not values:
                    return None, 'Nonliteral numeric option: ' + flag
                options[flag] = int(values[-1]) if values else default
            detail = 'auto'
            if '--detail' in remaining:
                match = re.search(r'--detail(?:\s+|=)[\x27\"]?(auto|full)', remaining)
                if not match:
                    return None, 'Nonliteral detail option'
                detail = match.group(1)
            return dict(receipt=first, packet=packet, index=packet.get('index'), command=command, event_index=position,
                        question=question, max_bytes=options['--max-bytes'],
                        start_line=options['--start-line'], detail=detail), None
    return None, 'Full initial packet absent from captured output'


def replay():
    manifest = read(RUN / 'manifest.json')
    tasks={t['id']:t for t in manifest['tasks']}
    indices, rows = {}, []
    for scheduled in manifest['schedule']:
        folder = RUN / 'episodes' / scheduled['id']
        if not (folder / 'result.json').exists():
            rows.append(dict(id=scheduled['id'], eligible=False, reason='No terminal record'))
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
                runtime_metadata(tasks[task],destination)
            indices[task] = Index(destination)
        index = indices[task]
        packet, saved = request['packet'], request['receipt']
        if index.snapshot != packet['snapshot_sha256']:
            rows.append(dict(id=scheduled['id'], eligible=False, reason='Initial source snapshot differs from pristine base'))
            continue
        if 'index' in packet:
            index.enumeration = packet['index']['enumeration']
            index.index_seconds = packet['index']['seconds']
            if index.envelope('context')['index'] != packet['index']:
                rows.append(dict(id=scheduled['id'], eligible=False, reason='Index envelope differs'))
                continue
        faithful = all(source_is_exact(index.root,item)
                       for item in packet['items'] if 'text' in item)
        views = {}
        for mode in ('reader', 'quality', 'cost'):
            value, receipt = select(index, saved['roots'], request['question'], mode,
                                    request['max_bytes'], saved['state_before'],
                                    request['start_line'], request['detail'])
            views[mode] = dict(view=receipt['view'], packet_sha256=hashlib.sha256(encode(value)).hexdigest(),
                               source_bytes=sum(len(x.get('text', '').encode()) for x in value['items']),
                               response_bytes=len(encode(value)), source_ranges=ranges(value),
                               selected_views=receipt.get('selected_views', []),
                               evidence_loss=receipt.get('uncovered_evidence_score'),
                               optimizer_states=receipt['optimizer_states'],
                               candidates=receipt['candidates'])
        actual = views[scheduled['arm']]
        reproduced = (actual['source_bytes'] == saved['source_bytes'] and actual['view'] == saved['view']
                      and actual['source_ranges'] == ranges(packet)
                      and actual['packet_sha256'] == saved['response_sha256'])
        rows.append(dict(id=scheduled['id'], eligible=True, exact_source_fidelity=faithful,
                         actual_reproduced=reproduced,
                         quality_changes_source_vs_cost=views['quality']['source_ranges'] != views['cost']['source_ranges'],
                         quality_changes_source_vs_reader=views['quality']['source_ranges'] != views['reader']['source_ranges'],
                         request={k:v for k,v in request.items() if k != 'packet'}, views=views))
    eligible = [r for r in rows if r['eligible']]
    out = dict(kind='Offline fixed-initial-request replay, no model calls or inferred repair outcomes',
               python=sys.version, records=rows, eligible=len(eligible),
               initial_requests_with_nonempty_question=sum(bool(r['request']['question'].strip()) for r in eligible),
               ineligible_reasons=dict(Counter(r['reason'] for r in rows if not r['eligible'])),
               all_eligible_actual_choices_reproduced=all(r['actual_reproduced'] for r in eligible),
               all_eligible_source_exact=all(r['exact_source_fidelity'] for r in eligible),
               quality_changes_source_vs_cost=sum(r['quality_changes_source_vs_cost'] for r in eligible),
               quality_changes_source_vs_reader=sum(r['quality_changes_source_vs_reader'] for r in eligible))
    (RUN / 'choice_replay.json').write_text(json.dumps(out, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k != 'records'}, indent=2))
    return out


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    result = replay()
    raise SystemExit(0 if result['all_eligible_actual_choices_reproduced'] and result['all_eligible_source_exact'] else 1)

"""Offline paired source choices; never execute saved shell commands or models."""
import argparse
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tarfile
import time
import tokenize

from . import bundle, exposure, fresh_audit, fresh_grade

ROOT = exposure.ROOT
PACKAGE = Path(__file__).resolve().parent
OLD = ROOT / 'experiments/dependency_memory/results/decision_tools_fresh_2026-11-06'
RUN = ROOT / 'experiments/dependency_memory/results/quality_objective_diagnostic_2026-11-08'
WORK = ROOT / 'build/quality-objective-diagnostic-20261108'
read, write, sha = exposure.read, exposure.write, exposure.digest


def literal_read_arguments(command):
    """Decode only the observed literal PowerShell subset, without shell evaluation."""
    match = re.search(r'\s-Command\s+([\'\"])(.*)\1$', command, re.S)
    if not match:
        raise ValueError('Unsupported command wrapper')
    body = match.group(2)
    marker = '.context-tool/reader.py read '
    if body.count(marker) != 1:
        raise ValueError('Require exactly one source read in a command')
    tail = body.split(marker, 1)[1]
    # Stop at the first unquoted command separator. All accepted argument
    # strings are literal: interpolation, escaping and expression syntax fail.
    quote, end = None, len(tail)
    for i, char in enumerate(tail):
        if char in '$`\r\n':
            raise ValueError('Dynamic shell syntax is unsupported')
        if quote:
            if char == quote:
                quote = None
        elif char in "'\"":
            quote = char
        elif char == ';':
            end = i
            break
        elif char in '|&()<>':
            raise ValueError('Nonliteral source-read syntax')
    if quote:
        raise ValueError('Unclosed literal')
    words = shlex.split(tail[:end], posix=True)
    result = {'targets': [], 'question': '', 'detail': 'auto', 'support': 'auto',
              'max_bytes': 12000, 'start_line': None}
    mapping = {'--question':'question', '--detail':'detail', '--support':'support',
               '--max-bytes':'max_bytes', '--start-line':'start_line'}
    seen, cursor = set(), 0
    while cursor < len(words):
        word = words[cursor]
        if word.startswith('--'):
            if word not in mapping or word in seen or cursor + 1 >= len(words):
                raise ValueError('Unknown, repeated or incomplete source-read flag')
            seen.add(word)
            value = words[cursor + 1]
            result[mapping[word]] = int(value) if word in ('--max-bytes','--start-line') else value
            cursor += 2
        else:
            result['targets'].append(word)
            cursor += 1
    if not result['targets'] or result['detail'] not in ('auto','full') or result['support'] not in ('auto','none'):
        raise ValueError('Invalid literal source-read arguments')
    return result


def source_ranges(packet):
    return {(item['path'], line) for item in packet.get('items', []) if item.get('text')
            for line in range(item['start_line'], item['end_line'] + 1)}


def archive_check(packet, files):
    """Independent archive decoding; no use of index source helpers."""
    count = 0
    for item in packet.get('items', []):
        if not item.get('text'):
            continue
        raw = files[item['path']]
        if hashlib.sha256(raw).hexdigest() != item['source_sha256']:
            raise ValueError('Archive source hash differs')
        encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
        lines = raw.decode(encoding).splitlines(keepends=True)
        start, end = item['start_line'], item['end_line']
        if not 1 <= start <= end <= len(lines) or item['text'] != ''.join(lines[start-1:end]):
            raise ValueError('Archive source text/range differs')
        count += end - start + 1
    return count


def load_archives(tasks):
    fixtures = fresh_audit.files_from_archive(OLD/'runtime_assets/toml-test.tar.gz')
    result = {}
    for task in tasks:
        files = fresh_audit.files_from_archive(OLD/'source_archives'/task.get('archive_name', task['id']+'.tar.gz'))
        if task['repo'] == 'python-poetry/tomlkit':
            files.update({'tests/toml-test/'+p:v for p,v in fixtures.items()})
        result[task['id']] = files
    return result


def main(attempt, continue_from=None):
    if not re.fullmatch(r'attempt-[0-9]{2}', attempt):
        raise ValueError('Use a distinct attempt-NN identifier')
    out = RUN / attempt
    out.mkdir(parents=True, exist_ok=False)
    original = read(OLD/'manifest.json')
    paths = [Path(__file__), PACKAGE/'QUALITY_ABLATION.md', PACKAGE/'bundle.py',
             ROOT/'experiments/dependency_memory/context_controller_v2/controller.py',
             ROOT/'experiments/dependency_memory/code_navigation/nav.py', PACKAGE/'fresh_grade.py',
             PACKAGE/'fresh_audit.py', PACKAGE/'exposure.py', OLD/'manifest.json', OLD/'tasks.json',
             OLD/'runtime_assets/toml-test.tar.gz']
    paths += [OLD/'source_archives'/t.get('archive_name', t['id']+'.tar.gz') for t in original['tasks']]
    paths += [OLD/'episodes'/e['id']/name for e in original['schedule'] for name in ('calls.jsonl','events.jsonl')]
    pending = None
    if continue_from:
        prior_path = Path(continue_from).resolve()
        if prior_path != RUN/'attempt-01/summary.json' or attempt != 'attempt-02':
            raise ValueError('Only the declared first-pass continuation is available')
        prior = read(prior_path)
        pending = set(prior['unreconstructed'])
        if len(pending) != 16 or prior['paired'] != 16 or prior['changed_inputs']:
            raise ValueError('Continuation partition differs')
        paths += [prior_path, RUN/'attempt-01/manifest.json', RUN/'attempt-01/generator.py.txt',
                  PACKAGE/'QUALITY_ABLATION_CONTINUATION.md']
    bindings = {p.relative_to(ROOT).as_posix():sha(p) for p in paths}
    for path, expected in original['bindings'].items():
        if sha(ROOT/path) != expected:
            raise ValueError('Original C79 binding changed: '+path)
    write(out/'manifest.json', {'created_utc':exposure.now(), 'model_calls':0, 'bindings_sha256':bindings,
                               'continuation_identities':None if pending is None else sorted(pending)})
    (out/'generator.py.txt').write_bytes(Path(__file__).read_bytes())
    rows, failures, indexes, measured_index_seconds = [], [], {}, {}
    started = time.perf_counter()
    try:
        archives = load_archives(original['tasks'])
        for task in original['tasks']:
            folder = WORK/attempt/task['id']
            fresh_grade.materialize(task, folder)
            if pending is not None:
                for command in (['git','init','-q'], ['git','-c','core.autocrlf=false','add','.']):
                    subprocess.run(command,cwd=folder,stdin=subprocess.DEVNULL,capture_output=True,check=True,timeout=30,
                        env=dict(os.environ,GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM='1'),
                        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            indexes[task['id']] = bundle.nav.Index(folder)
            measured_index_seconds[task['id']] = indexes[task['id']].index_seconds
        for episode in original['schedule']:
            folder = OLD/'episodes'/episode['id']
            events = [json.loads(line) for line in (folder/'events.jsonl').read_text(encoding='utf-8').splitlines()]
            calls = [json.loads(line) for line in (folder/'calls.jsonl').read_text(encoding='utf-8').splitlines()]
            captured = []
            for i,event in enumerate(events):
                if event.get('type') == 'item.completed' and event.get('item',{}).get('type') == 'command_execution':
                    item = event['item']
                    for packet in exposure.json_objects(item.get('aggregated_output','')):
                        captured.append((i, item['command'], packet, bundle.nav.digest(bundle.nav.encode(packet))))
            for call_index, call in enumerate(calls):
                if call.get('command') != 'read':
                    continue
                identity = episode['id']+'--read'+str(call_index)
                if pending is not None and identity not in pending:
                    continue
                row = {'id':identity, 'task_id':episode['task_id'], 'original_arm':episode['arm']}
                try:
                    index = indexes[episode['task_id']]
                    if index.snapshot != call['snapshot_sha256']:
                        raise ValueError('Original source snapshot differs')
                    matches = [v for v in captured if v[3] == call['response_sha256']]
                    if len(matches) != 1:
                        raise ValueError('Captured response is missing or ambiguous')
                    event_index, command, original_packet, _ = matches[0]
                    if pending is not None:
                        recorded_seconds = original_packet['index']['seconds']
                        if type(recorded_seconds) not in (int,float) or not 0 <= recorded_seconds < 3600:
                            raise ValueError('Historical display time is invalid')
                        index.index_seconds = recorded_seconds
                        row.update(historical_index_display_seconds=recorded_seconds,
                                   measured_index_seconds=measured_index_seconds[episode['task_id']])
                    arguments = literal_read_arguments(command)
                    resolved = list(dict.fromkeys(index.select(t) for t in arguments['targets']))
                    if resolved != call['roots'] or arguments['max_bytes'] != original_packet['budget_bytes']:
                        raise ValueError('Recovered roots/budget differ')
                    kwargs = dict(question=arguments['question'], max_bytes=arguments['max_bytes'],
                        state=call['state_before'], start_line=arguments['start_line'], detail=arguments['detail'],
                        support=arguments['support']=='auto')
                    baseline, _ = bundle.select(index, call['roots'], mode=episode['arm'], **kwargs)
                    if bundle.nav.digest(bundle.nav.encode(baseline)) != call['response_sha256']:
                        raise ValueError('Original policy replay differs byte-for-byte')
                    pair = {}
                    order = ('cost','bundle') if len(rows)%2 == 0 else ('bundle','cost')
                    for mode in order:
                        began = time.perf_counter()
                        packet, audit = bundle.select(index, call['roots'], mode=mode, **kwargs)
                        elapsed = time.perf_counter() - began
                        raw = bundle.nav.encode(packet)
                        if len(raw) != packet['response_bytes'] or len(raw) > arguments['max_bytes']:
                            raise ValueError('Paired packet violates byte accounting')
                        lines = archive_check(packet, archives[episode['task_id']])
                        pair[mode] = {'packet':packet, 'audit':audit, 'seconds':elapsed, 'verified_archive_lines':lines}
                    cost, quality = pair['cost']['packet'], pair['bundle']['packet']
                    cost_ranges, quality_ranges = source_ranges(cost), source_ranges(quality)
                    row.update(disposition='paired', arguments=arguments, roots=call['roots'], event_index=event_index,
                        original_packet_sha256=call['response_sha256'], original_replay_identical=True,
                        literal_command=command, state_before=call['state_before'], evaluation_order=list(order),
                        packets_identical=bundle.nav.encode(cost)==bundle.nav.encode(quality),
                        source_ranges_identical=cost_ranges==quality_ranges,
                        quality_only_source_lines=len(quality_ranges-cost_ranges), cost_only_source_lines=len(cost_ranges-quality_ranges),
                        selected_views_identical=cost.get('views')==quality.get('views'),
                        pair=pair)
                except (ValueError, KeyError, TypeError) as exc:
                    row.update(disposition='unreconstructed', failure={'type':type(exc).__name__,'message':str(exc)})
                    failures.append(identity)
                write(out/'requests'/(identity+'.json'), row)
                rows.append({k:v for k,v in row.items() if k not in ('pair','literal_command','state_before')})
        changed = [p for p,digest in bindings.items() if sha(ROOT/p) != digest]
        result = {'recorded_utc':exposure.now(), 'model_calls':0, 'requests':len(rows),
            'continuation_only':pending is not None,
            'task_count':len({r['task_id'] for r in rows}), 'paired':sum(r['disposition']=='paired' for r in rows),
            'unreconstructed':failures, 'changed_inputs':changed,
            'packets_identical':sum(r.get('packets_identical',False) for r in rows),
            'source_ranges_differ':sum(r.get('source_ranges_identical') is False for r in rows),
            'selected_views_differ':sum(r.get('selected_views_identical') is False for r in rows),
            'seconds':time.perf_counter()-started, 'rows':rows,
            'scope':'Old requests with fixed question/state; source-policy sensitivity, not counterfactual repair outcomes.'}
        write(out/'summary.json', result)
        print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
        return 0 if not failures and not changed else 1
    except Exception as exc:
        write(out/'failure.json', {'type':type(exc).__name__, 'message':str(exc), 'seconds':time.perf_counter()-started,
                                  'completed_requests':len(rows), 'model_calls':0})
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('attempt')
    parser.add_argument('--continue-from')
    args = parser.parse_args()
    raise SystemExit(main(args.attempt, args.continue_from))

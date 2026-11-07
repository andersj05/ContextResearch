"""Measure new-tool exposure on all old v2 initial requests; no model calls."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.decision_tools import bundle
from experiments.dependency_memory.context_controller_v2.config import RUN as OLD_RUN
from experiments.dependency_memory.context_controller_v2.grading import runtime_metadata
from experiments.dependency_memory.codex_workflow.acquire import extract
from replay_controller_v2_choices import ranges, source_is_exact

RESULTS = ROOT / 'experiments/dependency_memory/results/decision_tools_development_2026-11-06'
WORK = ROOT / 'build/decision-tools'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def run(revision):
    if not revision or not revision.replace('-', '').replace('_', '').isalnum():
        raise ValueError('Use an alphanumeric revision name')
    destination = RESULTS / revision
    destination.mkdir(exist_ok=False)
    manifest = read(OLD_RUN / 'manifest.json')
    replay = read(OLD_RUN / 'choice_replay.json')
    if not replay['all_eligible_actual_choices_reproduced'] or not replay['all_eligible_source_exact']:
        raise ValueError('Require successful reconstruction of all original source requests')
    paths = [ROOT / 'experiments/dependency_memory/decision_tools/bundle.py',
             ROOT / 'experiments/dependency_memory/decision_tools/PROTOCOL.md',
             ROOT / 'experiments/dependency_memory/context_controller_v2/controller.py',
             ROOT / 'experiments/dependency_memory/code_navigation/nav.py',
             OLD_RUN / 'manifest.json', OLD_RUN / 'choice_replay.json', Path(__file__),
             ROOT / 'scripts/replay_controller_v2_choices.py']
    paths += [OLD_RUN / 'source_archives' / (t['id'] + '.tar.gz') for t in manifest['tasks']]
    bindings = {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}
    plan = {'created_utc': datetime.now(timezone.utc).isoformat(),
            'kind': 'Old-task source-output development diagnostic, not counterfactual coding outcomes',
            'python': sys.version, 'bindings': bindings,
            'request_ids': [r['id'] for r in replay['records']],
            'intervention': 'Replace the reader implementation; retain original explicit full detail, roots, questions, budgets, source and helper-range state',
            'modes': ['reader', 'bundle', 'cost'], 'model_calls': 0}
    write(destination / 'plan.json', plan)
    copies = []
    for source in paths:
        relative = source.relative_to(ROOT).as_posix()
        if source.suffix == '.gz' or relative.startswith('experiments/dependency_memory/results/context_controller_v2_2026-11-06/'):
            continue
        target = destination / 'bound_source' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(source.read_bytes())
        if digest(target) != bindings[relative]:
            raise ValueError('Source changed during snapshot')
        copies.append({'original_path': relative, 'snapshot': target.relative_to(destination).as_posix(),
                       'sha256': digest(target)})
    write(destination / 'bound_source.json', {'kind': 'Exact pre-run implementation copies; old immutable result inputs remain at original paths', 'files': copies})
    tasks = {t['id']: t for t in manifest['tasks']}
    schedule = {r['id']: r for r in manifest['schedule']}
    indices, records = {}, []
    for original in replay['records']:
        if not original['eligible']:
            raise ValueError('Unexpected ineligible original request: ' + original['id'])
        request = original['request']
        if request['detail'] != 'full' or request['start_line'] is not None:
            raise ValueError('Unexpected original detail or continuation')
        task_id = schedule[original['id']]['task_id']
        if task_id not in indices:
            folder = WORK / 'source-only' / task_id
            if not folder.exists():
                extract(OLD_RUN / 'source_archives' / (task_id + '.tar.gz'), folder)
                runtime_metadata(tasks[task_id], folder)
            indices[task_id] = bundle.nav.Index(folder)
        index = indices[task_id]
        saved = request['receipt']
        if index.snapshot != saved['snapshot_sha256']:
            raise ValueError('Source snapshot differs: ' + original['id'])
        if request.get('index') is not None:
            index.enumeration = request['index']['enumeration']
            index.index_seconds = request['index']['seconds']
            if index.envelope('context')['index'] != request['index']:
                raise ValueError('Index envelope differs: ' + original['id'])
        outputs = {}
        for mode in plan['modes']:
            packet, audit = bundle.select(index, saved['roots'], request['question'], mode,
                request['max_bytes'], saved['state_before'], request['start_line'], request['detail'])
            data = bundle.nav.encode(packet)
            source = [item for item in packet['items'] if 'text' in item]
            seen = {(item['path'], n) for item in source
                    for n in range(item['start_line'], item['end_line'] + 1)}
            complete = all(all((index.symbols[r].path, n) in seen
                              for n in range(index.symbols[r].start, index.symbols[r].end + 1))
                           for r in saved['roots'])
            if packet.get('root_complete') and not complete:
                raise ValueError('False complete-root claim: ' + original['id'])
            outputs[mode] = {'response_sha256': hashlib.sha256(data).hexdigest(),
                'response_bytes': len(data), 'source_bytes': sum(len(i['text'].encode('utf-8')) for i in source),
                'source_ranges': ranges(packet), 'source_exact': all(source_is_exact(index.root, i) for i in source),
                'within_budget': len(data) <= request['max_bytes'], 'complete_requested_source': complete,
                'audit': audit}
        baseline_match = outputs['reader']['response_sha256'] == saved['response_sha256']
        records.append({'id': original['id'], 'task_id': task_id, 'request': request,
                        'outputs': outputs, 'baseline_packet_reproduced': baseline_match,
                        'bundle_source_differs_from_reader': outputs['bundle']['source_ranges'] != outputs['reader']['source_ranges'],
                        'quality_source_differs_from_cost': outputs['bundle']['source_ranges'] != outputs['cost']['source_ranges']})
    summary = {'records': len(records),
               'all_baseline_packets_reproduced': all(r['baseline_packet_reproduced'] for r in records),
               'all_sources_exact': all(v['source_exact'] for r in records for v in r['outputs'].values()),
               'all_outputs_within_budget': all(v['within_budget'] for r in records for v in r['outputs'].values()),
               'bundle_modes': dict(Counter(r['outputs']['bundle']['audit']['view'] for r in records)),
               'optimizer_exercised': sum(r['outputs']['bundle']['audit']['optimizer_states'] > 0 for r in records),
               'requests_with_selected_support': sum(r['outputs']['bundle']['audit'].get('support_selected', 0) > 0 for r in records),
               'requests_with_selected_public_tests': sum(r['outputs']['bundle']['audit'].get('selected_public_tests', 0) > 0 for r in records),
               'bundle_complete_requested_source': sum(r['outputs']['bundle']['complete_requested_source'] for r in records),
               'bundle_source_changes_vs_reader': sum(r['bundle_source_differs_from_reader'] for r in records),
               'quality_source_changes_vs_cost': sum(r['quality_source_differs_from_cost'] for r in records),
               'packet_bytes_by_mode': {m: sum(r['outputs'][m]['response_bytes'] for r in records) for m in plan['modes']}}
    unchanged = bindings == {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}
    report = {'completed_utc': datetime.now(timezone.utc).isoformat(), 'summary': summary,
              'input_bindings_unchanged': unchanged, 'plan_sha256': digest(destination / 'plan.json'),
              'records': records, 'model_calls': 0,
              'limits': ['Inspected old development requests; no new coding trajectory or fresh-task claim.',
                         'Source/byte differences do not establish model-token, latency, money or repair gains.',
                         'Repeated task requests are not independent task observations.']}
    write(destination / 'report.json', report)
    print(json.dumps(summary, indent=2))
    if not unchanged or not all(summary[k] for k in ('all_baseline_packets_reproduced', 'all_sources_exact', 'all_outputs_within_budget')):
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', required=True)
    run(parser.parse_args().revision)

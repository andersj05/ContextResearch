"""Close and verify the stopped allocation without starting another model.

Added after the observed 25th identity timed out. The original frozen analysis,
grade functions and source checks remain unchanged. Unadmitted identities are
never reclassified as failures, successful runs or zero-cost observations.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil

from . import audit as original
from .common import ROOT, RUN, read, write, digest, now
from .analysis import summarize
from .grade import grade, production_path


def partition(schedule, admissions, results):
    """Require one explicit disposition for every frozen identity."""
    identities = [row['id'] for row in schedule]
    if len(identities) != len(set(identities)):
        raise ValueError('Duplicate frozen identity')
    if not set(results) <= set(admissions) <= set(identities):
        raise ValueError('Unscheduled admission or result without admission')
    if set(admissions) != set(results):
        raise ValueError('An admitted identity has no retained terminal disposition')
    rows = []
    for row in schedule:
        result = results.get(row['id'])
        if result is None:
            disposition = 'not_admitted_after_stop'
        elif result['known_completion'] and result['usage'] is not None:
            disposition = 'known_completion'
        elif result.get('timed_out') and not result['known_completion'] and result['usage'] is None:
            disposition = 'timeout_without_terminal_usage'
        else:
            raise ValueError('Unclassified admitted result')
        rows.append({'id': row['id'], 'task_id': row['task_id'], 'arm': row['arm'],
                     'repeat': row['repeat'], 'disposition': disposition})
    return rows


def frozen():
    manifest = read(RUN / 'manifest.json')
    continuation = read(RUN / 'artifact_recovery/continuation.json')
    if digest(RUN / 'manifest.json') != continuation['original_manifest_sha256']:
        raise ValueError('Original manifest differs from the retained continuation')
    for group in (manifest['bindings'], continuation['bindings']):
        for relative, expected in group.items():
            if digest(ROOT / relative) != expected:
                raise ValueError('Frozen source differs: ' + relative)
    if digest(shutil.which('codex')) != manifest['client']['executable_sha256']:
        raise ValueError('Native executable changed')
    return manifest


def close():
    manifest = frozen()
    checks = read(RUN / 'stopped-classification-checks.json')
    if not checks['successful'] or checks['failures'] or checks['errors'] or checks['skips']:
        raise ValueError('Closure classification checks are not reconciled')
    admissions, results = {}, {}
    bindings = {}
    for row in manifest['schedule']:
        folder = RUN / 'episodes' / row['id']
        if (folder / 'admission.json').exists():
            admissions[row['id']] = read(folder / 'admission.json')
        if (folder / 'result.json').exists():
            result = results[row['id']] = read(folder / 'result.json')
            for file in sorted(folder.iterdir()):
                if file.is_file():
                    bindings[file.relative_to(ROOT).as_posix()] = digest(file)
            for file in (RUN / result['grade_path'], RUN / 'sandbox' / (row['id'] + '.json'),
                         RUN / 'artifact_recovery/exports' / (row['id'] + '.json')):
                if file.exists():
                    bindings[file.relative_to(ROOT).as_posix()] = digest(file)
    dispositions = partition(manifest['schedule'], admissions, results)
    counts = Counter(row['disposition'] for row in dispositions)
    if counts != {'known_completion': 24, 'timeout_without_terminal_usage': 1, 'not_admitted_after_stop': 39}:
        raise ValueError('The observed stop population changed')
    if results['c3--r1--cost']['known_completion'] or not results['c3--r1--cost']['timed_out']:
        raise ValueError('The frozen stop identity changed')
    closure = {'closed_utc': now(), 'kind': 'Stopped allocation; no further model admissions',
        'original_manifest_sha256': digest(RUN / 'manifest.json'),
        'continuation_sha256': digest(RUN / 'artifact_recovery/continuation.json'),
        'reason': 'c3--r1--cost reached the frozen 600-second limit without terminal usage',
        'dispositions': dispositions, 'counts': dict(counts),
        'admitted': len(admissions), 'graded': len(results),
        'passing_patches': sum(row['success'] for row in results.values()),
        'helper_enabled_admissions': sum(row['arm'] != 'native' for row in results.values()),
        'recorded_helper_calls': sum(row['helper_calls'] for row in results.values()),
        'model_retries': 0, 'additional_model_allocation': 0,
        'observed_bindings': bindings,
        'verification_source_sha256': digest(__file__),
        'verification_test_sha256': digest(Path(__file__).with_name('test_stopped.py')),
        'verification_checks_sha256': digest(RUN / 'stopped-classification-checks.json'),
        'verification_plan_sha256': digest(RUN / 'STOP_AND_VERIFICATION.md'),
        'limits': ['No complete-cost or frozen practical-gain claim is available.',
                   'The 39 unadmitted identities have no quality or cost observations.',
                   'Partial source/patch verification is added after the stop and cannot fill missing model usage.']}
    write(RUN / 'closure.json', closure)
    write(RUN / 'stopped-analysis.json', summarize())
    print(json.dumps({k: closure[k] for k in ('counts', 'admitted', 'graded', 'passing_patches', 'recorded_helper_calls')}))


def bound_records():
    manifest = frozen()
    closure = read(RUN / 'closure.json')
    if digest(__file__) != closure['verification_source_sha256']:
        raise ValueError('Stopped-allocation verification source changed')
    for path, key in ((Path(__file__).with_name('test_stopped.py'), 'verification_test_sha256'),
                      (RUN / 'stopped-classification-checks.json', 'verification_checks_sha256'),
                      (RUN / 'STOP_AND_VERIFICATION.md', 'verification_plan_sha256')):
        if digest(path) != closure[key]:
            raise ValueError('Stopped-allocation verification contract changed')
    for relative, expected in closure['observed_bindings'].items():
        if digest(ROOT / relative) != expected:
            raise ValueError('Closed evidence changed: ' + relative)
    admitted = {r['id'] for r in closure['dispositions'] if r['disposition'] != 'not_admitted_after_stop'}
    for row in manifest['schedule']:
        if row['id'] not in admitted and (RUN / 'episodes' / row['id'] / 'admission.json').exists():
            raise ValueError('New admission appeared after closure')
    return manifest, closure, [row for row in manifest['schedule'] if row['id'] in admitted]


def audit():
    manifest, closure, schedule = bound_records()
    tasks = {task['id']: task for task in manifest['tasks']}
    rows, threads = [], []
    for row in schedule:
        folder = RUN / 'episodes' / row['id']
        result, admission = read(folder / 'result.json'), read(folder / 'admission.json')
        if (admission['id'] != row['id'] or digest(folder / 'prompt.txt') != row['prompt_sha256']
                or admission['prompt_sha256'] != row['prompt_sha256']):
            raise ValueError('Admission/prompt binding mismatch')
        events = [json.loads(line) for line in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
        usage = original.independent_usage(events)
        if usage != result['usage'] or usage != read(folder / 'execution.json')['usage']:
            raise ValueError('Saved usage differs from independently parsed terminal events')
        completed_turns = sum(e.get('type') == 'turn.completed' for e in events)
        if bool(completed_turns) != result['known_completion']:
            raise ValueError('Completion classification differs from terminal events')
        threads.extend(e['thread_id'] for e in events if e.get('type') == 'thread.started')
        helpers = read(folder / 'helper_bindings.json')
        names = {'reader.py': 'native_tool_transfer/entry.py', 'engine.py': 'decision_tools/bundle.py',
                 'source_views.py': 'context_controller_v2/controller.py', 'nav.py': 'code_navigation/nav.py'}
        for name, path in names.items():
            if row['arm'] == 'native':
                if name in helpers:
                    raise ValueError('Ordinary-tool control contains a source helper')
            elif helpers[name] != manifest['bindings']['experiments/dependency_memory/' + path]:
                raise ValueError('Installed source helper differs from the freeze')
        config = (json.dumps({'mode': row['arm'], 'telemetry': True}, indent=2) + '\n').encode()
        if helpers['config.json'] != hashlib.sha256(config).hexdigest():
            raise ValueError('Installed source policy differs from assignment')
        probe = read(RUN / 'sandbox' / (row['id'] + '.json'))
        observed = next(obj for obj in original.exposure.json_objects(probe['stdout']) if obj.get('native_access_probe'))
        calls = [json.loads(line) for line in (folder / 'calls.jsonl').read_text(encoding='utf-8').splitlines()] if (folder / 'calls.jsonl').exists() else []
        if calls or result['helper_calls'] or result['read_calls'] or result['optimizer_reads']:
            raise ValueError('The scoped zero-receipt stop audit requires packet verification if any call appears')
        commands = [e['item'].get('command', '') for e in events if e.get('type') == 'item.completed'
                    and e.get('item', {}).get('type') == 'command_execution']
        markers = ('reader.py', 'engine.py', 'source_views.py', '.context-tool/config.json', '.context-tool\\config.json')
        mentions = [command for command in commands if any(marker in command for marker in markers)]
        # The frozen function checks saved before-images against exact archives
        # and declared public fixtures without importing repository source.
        original.source_versions(tasks[row['task_id']], read(folder / 'changes.json'))
        trusted = read(RUN / result['grade_path'])
        if result['success'] != trusted['success'] or result['grade_counts'] != trusted['counts']:
            raise ValueError('Saved patch outcome differs from the trusted grade')
        if any(not production_path(tasks[row['task_id']], p) for p in trusted['accepted_production_paths']):
            raise ValueError('Trusted grade accepts a nonproduction edit')
        rows.append({'id': row['id'], 'known_completion': result['known_completion'],
            'usage_observed': usage is not None, 'usage_matches_events': True,
            'before_images_match_archive': True, 'helper_calls': len(calls),
            'literal_helper_command_mentions': mentions,
            'helper_unchanged': result['helper_unchanged'], 'policy_consistent': result['policy_consistent'],
            'probe_passed': observed['passed'] and probe['exit_code'] == 0 and not probe['timed_out'],
            'primary_success': trusted['success'], 'grade_counts': trusted['counts']})
    if len(threads) != 25 or len(set(threads)) != 25:
        raise ValueError('Expected 25 distinct admitted native thread identities')
    report = {'completed_utc': now(), 'scope': 'All 25 admitted identities; 39 unadmitted, no added models',
        'closure_sha256': digest(RUN / 'closure.json'), 'rows': rows,
        'data_integrity_passed': all(r['helper_unchanged'] and r['policy_consistent'] and r['probe_passed'] for r in rows),
        'complete_cost_accounting': False, 'missing_usage_ids': [r['id'] for r in rows if not r['usage_observed']],
        'source_exposure': 'Zero saved helper receipts; no claim of captured optimizer-generated source.',
        'command_diagnostic': 'Case-sensitive literal command markers are supplemental, not proof against every indirect invocation.',
        'verification_source_sha256': digest(__file__)}
    write(RUN / 'stopped-artifact-audit.json', report)
    print(json.dumps({k: report[k] for k in ('data_integrity_passed', 'complete_cost_accounting', 'missing_usage_ids')}))


def replay():
    manifest, closure, schedule = bound_records()
    tasks = {task['id']: task for task in manifest['tasks']}
    rows = []
    for row in schedule:
        folder = RUN / 'episodes' / row['id']
        result = read(folder / 'result.json')
        first = read(RUN / result['grade_path'])
        replay_path = RUN / 'grading' / ('replay-' + row['id'] + '.json')
        repeated = read(replay_path) if replay_path.exists() else grade(tasks[row['task_id']],
            'replay-' + row['id'], changes=read(folder / 'changes.json'))
        cases = lambda record: Counter((case['name'], case['status']) for case in record['cases'])
        entry = {'id': row['id'], 'matched': first['success'] == repeated['success']
            and first['counts'] == repeated['counts'] and cases(first) == cases(repeated),
            'success': repeated['success'], 'case_outcomes': len(repeated['cases']),
            'original_grade_sha256': digest(RUN / result['grade_path']), 'replay_grade_sha256': digest(replay_path)}
        original.retain_replay_receipt(RUN / 'replay' / (row['id'] + '.json'), entry)
        rows.append(entry)
        print(json.dumps(entry), flush=True)
        if not entry['matched']:
            raise ValueError('Independent patch replay differs; preserve both outcomes and inspect')
    write(RUN / 'stopped-replay-summary.json', {'completed_utc': now(),
        'scope': 'All admitted patches only; not a completed 64-identity experiment',
        'passed': len(rows) == closure['admitted'] and all(row['matched'] for row in rows),
        'episodes': rows, 'unadmitted': 39, 'case_outcomes': sum(row['case_outcomes'] for row in rows),
        'verification_source_sha256': digest(__file__)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('close', 'audit', 'replay'))
    globals()[parser.parse_args().action]()

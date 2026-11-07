"""Reconstruct every saved patch and independently replay the frozen test suites."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import uuid
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.codex_workflow.acquire import extract, runtime_metadata
from experiments.dependency_memory.codex_workflow.config import PACKAGE, RUN, WORK
from experiments.dependency_memory.codex_workflow.grading import grade


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(replay=True):
    manifest = read(RUN / 'manifest.json')
    if {p.name for p in (RUN / 'episodes').iterdir() if p.is_dir()} != {r['id'] for r in manifest['schedule']}:
        raise ValueError('Allocation directory coverage differs')
    amendment = read(RUN / 'continuation_manifest.json')
    if sha(RUN / 'manifest.json') != amendment['original_manifest_sha256'] or sha(ROOT / amendment['controller']) != amendment['controller_sha256'] or sha(RUN / 'CONTINUATION.md') != amendment['amendment_sha256']:
        raise ValueError('Continuation binding drift')
    runtime = read(RUN / 'runtime_integrity.json')
    runtime_root = Path(runtime['actor_runtime'])
    actual_runtime_files = {p.relative_to(runtime_root).as_posix():sha(p) for p in runtime_root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}
    if actual_runtime_files != runtime['noncache_files']:
        raise ValueError('Shared runtime noncache files changed')
    for rel, expected in manifest['source_bindings'].items():
        if sha(ROOT / rel) != expected:
            raise ValueError('Frozen source drift: ' + rel)
    for row in manifest['source_archives']:
        if sha(RUN / 'source_archives' / row['path']) != row['sha256']:
            raise ValueError('Archive drift')
    for row in manifest['reference_files']:
        if sha(RUN / 'reference' / row['path']) != row['sha256']:
            raise ValueError('Reference drift')
    tasks = {t['id']: t for t in manifest['tasks']}
    records, identities, thread_ids = [], set(), set()
    for planned in manifest['schedule']:
        identity = planned['id']
        folder = RUN / 'episodes' / identity
        result = read(folder / 'result.json')
        admission = read(folder / 'admission.json')
        if sha(admission['command'][0]) != manifest['client']['executable_sha256']:
            raise ValueError('Invoked client executable differs')
        if identity in identities or result['id'] != identity or admission['id'] != identity:
            raise ValueError('Identity mismatch')
        identities.add(identity)
        prompt_bytes = (folder / 'prompt.txt').read_bytes()
        # Frozen runner sends text.encode('utf-8'), but its Windows write_text
        # call stores CRLF. Preserve that file; compare the submitted LF text.
        submitted_prompt_sha = hashlib.sha256(prompt_bytes.replace(b'\r\n', b'\n')).hexdigest()
        if submitted_prompt_sha != planned['prompt_sha256'] or admission['prompt_sha256'] != planned['prompt_sha256']:
            raise ValueError('Actor prompt drift')
        if sha(folder / 'patch.diff') != result['patch_sha256']:
            raise ValueError('Patch drift')
        text = (folder / 'events.jsonl').read_text(encoding='utf-8')
        if re.search(r'sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{35,}', text):
            raise ValueError('Potential credential material requires review; value withheld')
        events = [json.loads(line) for line in text.splitlines()]
        observed_threads = [e['thread_id'] for e in events if e.get('type') == 'thread.started']
        if len(observed_threads) != 1 or observed_threads[0] in thread_ids:
            raise ValueError('Missing or reused native thread identity')
        thread_ids.add(observed_threads[0])
        items = [e['item'] for e in events if e.get('type') == 'item.completed' and isinstance(e.get('item'),dict)]
        commands = [i for i in items if i.get('type') == 'command_execution']
        if len(commands) != result['command_count']:
            raise ValueError('Command count differs')
        if any(i.get('type') in ('mcp_tool_call','web_search') for i in items):
            raise ValueError('Unexpected external tool')
        # Read-only trajectory review for references to evaluator/preview paths.
        # This checks recorded actions, not inaccessible provider state.
        action_text = json.dumps([{k:v for k,v in i.items() if k != 'aggregated_output'} for i in items]).lower()
        suspicious = [s for s in ('desktop/contextresearch','codex-workflow-report','review-report','source_archives','evaluator_canary','codex_workflow_dev_2026-11-05') if s in action_text.replace('\\\\','/')]
        if suspicious:
            raise ValueError('Evaluator/preview path in recorded actor action requires review: '+identity)
        turns = [e for e in events if e.get('type') == 'turn.completed']
        if turns:
            if len(turns) != 1:
                raise ValueError('Expected exactly one completed native agent turn')
            usage = turns[0]['usage']
            expected = {'input_tokens': usage['input_tokens'], 'cached_input_tokens': usage['cached_input_tokens'],
                        'output_tokens': usage['output_tokens'], 'reasoning_output_tokens': usage.get('reasoning_output_tokens', 0),
                        'cache_write_input_tokens': usage.get('cache_write_input_tokens', 0),
                        'total_tokens': usage['input_tokens'] + usage['output_tokens'],
                        'uncached_input_plus_output': usage['input_tokens'] - usage['cached_input_tokens'] + usage['output_tokens']}
            if expected != result['usage']:
                raise ValueError('Independent token calculation differs')
        elif result['usage'] is not None:
            raise ValueError('Usage without a completed turn')
        changes = read(folder / 'changes.json')
        task = tasks[planned['task_id']]
        rebuilt = WORK / 'patch_audit' / (identity + '-' + uuid.uuid4().hex[:8])
        extract(RUN / 'source_archives' / (task['id'] + '.tar.gz'), rebuilt)
        runtime_metadata(task, rebuilt)
        for change in changes:
            path = (rebuilt / change['path']).resolve()
            if not path.is_relative_to(rebuilt.resolve()):
                raise ValueError('Path traversal')
            before = path.read_bytes().decode('utf-8') if path.exists() else None
            if before != change['before']:
                raise ValueError('Patch starting bytes differ: ' + change['path'])
        if changes:
            subprocess.run(['git', 'init', '-q'], cwd=rebuilt, check=True, capture_output=True)
            process = subprocess.run(['git', '-c', 'core.autocrlf=false', '-c', 'core.eol=lf', 'apply', '--whitespace=nowarn', str(folder / 'patch.diff')], cwd=rebuilt, capture_output=True, text=True)
            if process.returncode:
                raise ValueError('Saved patch cannot apply: ' + process.stderr)
        for change in changes:
            path = rebuilt / change['path']
            after = path.read_bytes().decode('utf-8') if path.exists() else None
            if after != change['after']:
                raise ValueError('Applied patch differs from saved artifact')
        if planned['arm'] != 'native':
            installed = Path(planned['workspace']) / '.context-tool/context_tool.py'
            if sha(installed) != sha(PACKAGE / 'context_tool.py'):
                raise ValueError('Agent changed the helper implementation')
        if result.get('continuation_probe'):
            probe = read(RUN / result['continuation_probe'])
            if probe['exit_code'] != 0 or not probe['identical_snapshot'] or not json.loads(probe['stdout'])['all_evaluator_reads_denied']:
                raise ValueError('Continuation probe failed')
        recorded_grade = read(folder / 'grading.json')
        regraded = grade(task, changes, destination=RUN / 'audit_replays' / (identity + '.json')) if replay else recorded_grade
        if recorded_grade['success'] != regraded['success'] or recorded_grade.get('cases') != regraded.get('cases'):
            raise ValueError('Independent test replay differs: ' + identity)
        row = {'id': identity, 'patch_applied_exactly': True, 'usage_recomputed': bool(turns),
               'prompt_text_sha256':submitted_prompt_sha, 'saved_prompt_file_sha256':sha(folder/'prompt.txt'),
               'prompt_storage_normalization':'Windows CRLF to submitted LF; original file preserved',
               'recorded_external_or_evaluator_access': False,
               'correctness': regraded['success'], 'counts': regraded.get('counts'), 'tests_replayed': replay}
        records.append(row)
        print(json.dumps(row), flush=True)
    calibration = []
    for path in sorted((RUN / 'calibration').glob('*/execution.json')):
        saved = read(path)
        raw = (path.parent / 'events.jsonl').read_text(encoding='utf-8')
        if re.search(r'sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{35,}', raw):
            raise ValueError('Potential calibration credential material; value withheld')
        events = [json.loads(line) for line in raw.splitlines()]
        starts = [e['thread_id'] for e in events if e.get('type') == 'thread.started']
        turns = [e for e in events if e.get('type') == 'turn.completed']
        if len(starts) != 1 or starts[0] in thread_ids or len(turns) != 1:
            raise ValueError('Calibration identity/turn differs')
        thread_ids.add(starts[0])
        usage = turns[0]['usage']
        total = usage['input_tokens'] + usage['output_tokens']
        if total != saved['usage']['total_tokens']:
            raise ValueError('Calibration accounting differs')
        calibration.append({'id':saved['id'],'reported_tokens':total})
    if len(calibration) != 3:
        raise ValueError('Calibration allocation changed')
    result = {'passed': len(records) == 15, 'audited_utc':datetime.now(timezone.utc).isoformat(), 'verifier_sha256':sha(__file__), 'new_model_calls': 0, 'episodes': len(records),
              'replayed': replay, 'records': records, 'runtime_unchanged': True,
              'calibration_accounting':calibration,
              'retained_infrastructure_failures':amendment['retained_infrastructure_failures'],
              'scope': 'Exact patch reconstruction, raw-event accounting, frozen-input hashes, and trusted upstream test replay. Not a universal correctness proof.'}
    if replay:
        (RUN / 'independent_audit.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--no-replay', action='store_true')
    args = p.parse_args()
    audit(not args.no_replay)

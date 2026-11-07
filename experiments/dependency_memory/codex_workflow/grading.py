"""Grade production changes in fresh snapshots with trusted upstream tests."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import uuid
import xml.etree.ElementTree as ET

from .acquire import extract, runtime_metadata
from .config import PACKAGE, PYTHON, RUN, WORK


def tasks():
    return json.loads((PACKAGE / 'tasks.json').read_text(encoding='utf-8'))


def library(task):
    return {'more-itertools/more-itertools': 'more_itertools', 'pytoolz/toolz': 'toolz', 'mahmoud/boltons': 'boltons'}[task['repo']]


def production_path(task, relative):
    parts = Path(relative).parts
    return bool(parts and parts[0] == library(task) and 'tests' not in parts and '__pycache__' not in parts)


def grade(task, changes=None, reference=False, public=False, destination=None):
    folder = WORK / 'grading' / (task['id'] + '-' + uuid.uuid4().hex[:12])
    extract(RUN / 'source_archives' / (task['id'] + '.tar.gz'), folder)
    runtime_metadata(task, folder)
    if reference:
        for path in (RUN / 'reference' / task['id']).rglob('*'):
            if path.is_file():
                relative = path.relative_to(RUN / 'reference' / task['id'])
                if production_path(task, relative):
                    (folder / relative).write_bytes(path.read_bytes())
    for change in changes or []:
        relative = change['path']
        if not production_path(task, relative):
            continue
        target = (folder / relative).resolve()
        if not target.is_relative_to(folder.resolve()):
            raise ValueError('Candidate traversal')
        if change['after'] is None:
            target.unlink(missing_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(change['after'], encoding='utf-8', newline='')
    if not public:
        for relative in task['test_files']:
            (folder / relative).write_bytes((RUN / 'reference' / task['id'] / relative).read_bytes())
    junit = folder / '_evaluation.xml'
    config = folder / '_evaluation.ini'
    config.write_text('[pytest]\n', encoding='utf-8')
    cmd = [str(PYTHON), '-m', 'pytest', '-q', '-c', str(config), '--disable-warnings', '--tb=short',
           '--basetemp', str(folder / '_test_temp'), '--junitxml', str(junit), task['test_root']]
    env = os.environ.copy()
    env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
    env.pop('PYTHONPATH', None)
    started = time.perf_counter()
    try:
        process = subprocess.run(cmd, cwd=folder, env=env, text=True, encoding='utf-8', errors='replace', capture_output=True, timeout=180)
        result = {'exit_code': process.returncode, 'stdout': process.stdout, 'stderr': process.stderr}
    except subprocess.TimeoutExpired as error:
        result = {'exit_code': None, 'stdout': str(error.stdout or ''), 'stderr': 'Grading timed out after 180 seconds'}
    result.update(task_id=task['id'], reference=reference, public=public, seconds=time.perf_counter()-started,
                  command=cmd, workspace=str(folder), success=False)
    if junit.exists():
        root = ET.parse(junit).getroot()
        cases = []
        for case in root.iter('testcase'):
            disposition = 'passed'
            for name in ('failure', 'error', 'skipped'):
                if case.find(name) is not None:
                    disposition = name
            cases.append({'name': case.attrib.get('classname', '') + '::' + case.attrib['name'], 'status': disposition})
        result['cases'] = cases
        result['counts'] = {name: sum(c['status'] == name for c in cases) for name in ('passed', 'failure', 'error', 'skipped')}
        result['success'] = result['exit_code'] == 0 and bool(cases) and result['counts']['failure'] == result['counts']['error'] == 0
    if destination:
        Path(destination).parent.mkdir(parents=True, exist_ok=True)
        Path(destination).write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


def validate(only=None):
    records = []
    previous_path = RUN / 'task_validation.json'
    previous = {r['task_id']: r for r in json.loads(previous_path.read_text())['tasks']} if previous_path.exists() else {}
    for task in tasks():
        if only and task['id'] not in only:
            records.append(previous[task['id']])
            continue
        row = {'task_id': task['id']}
        for name, kwargs in [('public_base', {'public': True}), ('heldout_base', {}), ('heldout_reference', {'reference': True})]:
            result = grade(task, destination=RUN / 'task_validation' / (task['id'] + '-' + name + '.json'), **kwargs)
            row[name] = {k: result.get(k) for k in ('success', 'counts', 'exit_code', 'seconds')}
            print(json.dumps({'task_id': task['id'], 'check': name, **row[name]}), flush=True)
        row['valid'] = row['public_base']['success'] and not row['heldout_base']['success'] and row['heldout_reference']['success']
        records.append(row)
    result = {'passed': all(r['valid'] for r in records), 'tasks': records}
    (RUN / 'task_validation.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--only', nargs='+')
    args = parser.parse_args()
    raise SystemExit(0 if validate(args.only)['passed'] else 1)

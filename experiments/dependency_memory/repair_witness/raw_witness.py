"""Run identical regression checks against declared original and current source."""
from collections import Counter
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import signal
import subprocess
import sys
import tarfile
import time
import uuid
import xml.etree.ElementTree as ET

from .raw_git import read_commit

VERSION = 'repair-witness-v2-raw-git'
MAX_BYTES = 64 * 1024 * 1024
MAX_FILES = 25000
SKIP_DIRS = {'.git', '__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache'}
BOOTSTRAP = '''import importlib,json,runpy,sys
from pathlib import Path
root=Path.cwd().resolve()
configuration=json.loads((root/'.witness-output/run.json').read_text(encoding='utf-8'))
sys.path[:0]=[str(root),str(root/'src')]
def observed():
    paths={}
    for name,module in list(sys.modules.items()):
        if any(name==prefix or name.startswith(prefix+'.') for prefix in configuration['modules']):
            value=getattr(module,'__file__',None)
            if value is not None:paths[name]=str(Path(value).resolve())
    roots=[(root/name).resolve() for name in configuration['source_roots']]
    valid=all(name in paths for name in configuration['modules']) and all(
        any(Path(value)==source or Path(value).is_relative_to(source) for source in roots) for value in paths.values())
    return {'paths':paths,'verified':valid}
record={}
try:
    for name in configuration['modules']:importlib.import_module(name)
    record['before']=observed()
    if not record['before']['verified']:raise RuntimeError('Declared imports escape the copied production source')
    if configuration['runner']:
        sys.argv=[configuration['runner']]+configuration['arguments']
        runpy.run_path(configuration['runner'],run_name='__main__')
    else:
        import pytest
        raise SystemExit(pytest.main(configuration['arguments']))
finally:
    record['after']=observed()
    (root/'.witness-output/imports.json').write_text(json.dumps(record,sort_keys=True),encoding='utf-8')
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n')


def relative_name(value):
    value = str(value).replace('\\', '/')
    path = PurePosixPath(value)
    if not value or path.is_absolute() or '..' in path.parts or ':' in value or path.as_posix() in ('', '.'):
        raise ValueError('Expected a nonempty workspace-relative path: ' + value)
    if '.git' in path.parts:
        raise ValueError('Git metadata is not source input')
    return path.as_posix()


def in_sources(name, roots):
    return any(name == root or name.startswith(root + '/') for root in roots)


def git(root, *arguments):
    command = ['git', '-c', 'safe.directory=' + root.as_posix(), '-C', str(root), *arguments]
    result = subprocess.run(command, capture_output=True, timeout=30)
    if result.returncode:
        raise ValueError('Local Git inspection failed: ' + result.stderr.decode('utf-8', errors='replace')[:2000])
    if len(result.stdout) > MAX_BYTES:
        raise ValueError('Git output exceeds the declared snapshot byte limit')
    return result.stdout


def archive_files(raw):
    files, total = {}, 0
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        for member in archive:
            name = relative_name(member.name)
            if member.isdir():
                continue
            if not member.isfile():
                raise ValueError('Only regular files are supported in a baseline archive: ' + name)
            if name in files or member.size > MAX_BYTES:
                raise ValueError('Duplicate or oversized baseline archive entry: ' + name)
            files[name] = archive.extractfile(member).read()
            total += len(files[name])
            if len(files) > MAX_FILES or total > MAX_BYTES:
                raise ValueError('Baseline exceeds snapshot limits')
    return files


def check_size(files):
    if len(files) > MAX_FILES or sum(map(len, files.values())) > MAX_BYTES:
        raise ValueError('Snapshot exceeds the declared file/byte limit')


def inventory(files):
    return {name: sha(raw) for name, raw in sorted(files.items())}


def local_files(root, names, excluded):
    files, total = {}, 0
    for name in sorted(set(names)):
        name = relative_name(name)
        if name == excluded or name.startswith(excluded + '/'):
            continue
        if any(part in SKIP_DIRS for part in PurePosixPath(name).parts):
            continue
        path = root / name
        if path.is_symlink():
            raise ValueError('Symbolic links are not supported: ' + name)
        resolved = path.resolve()
        if not resolved.is_relative_to(root) or resolved != path.absolute():
            raise ValueError('Input escapes workspace or traverses a link: ' + name)
        # Git's listing can contain deleted files or an unpopulated submodule.
        if path.is_file():
            files[name] = path.read_bytes()
            total += len(files[name])
            if len(files) > MAX_FILES or total > MAX_BYTES:
                raise ValueError('Current snapshot exceeds limits')
    return files


def support_names(root, paths, excluded):
    names = []
    for value in paths:
        name = relative_name(value)
        path = root / name
        if not path.resolve().is_relative_to(root) or path.is_symlink():
            raise ValueError('Support path escapes workspace or is a symlink: ' + name)
        if path.is_file():
            names.append(name)
        elif path.is_dir():
            for directory, children, filenames in os.walk(path, followlinks=False):
                directory = Path(directory)
                kept = []
                for child in children:
                    target = directory / child
                    rel = target.relative_to(root).as_posix()
                    if child in SKIP_DIRS or rel == excluded or rel.startswith(excluded + '/'):
                        continue
                    if target.is_symlink() or not target.resolve().is_relative_to(root):
                        raise ValueError('Support directory contains an escaping link: ' + rel)
                    kept.append(child)
                children[:] = kept
                names.extend((directory / child).relative_to(root).as_posix() for child in filenames)
        else:
            raise ValueError('Support input is absent: ' + name)
    return names


def paired_snapshots(root, base, source_roots, support=(), output_root='.repair-witness'):
    root = Path(root).resolve()
    top = Path(git(root, 'rev-parse', '--show-toplevel').decode().strip()).resolve()
    if top != root:
        raise ValueError('The workspace must be the Git repository root')
    roots = [relative_name(value) for value in source_roots]
    if not roots or len(set(roots)) != len(roots):
        raise ValueError('Declare distinct production source roots')
    excluded = relative_name(output_root)
    if in_sources(excluded, roots) or any(in_sources(root_name, [excluded]) for root_name in roots):
        raise ValueError('Output directory must not overlap production source')
    commit = git(root, 'rev-parse', '--verify', '--end-of-options', base + '^{commit}').decode().strip()
    if len(commit) not in (40, 64) or any(c not in '0123456789abcdef' for c in commit):
        raise ValueError('Could not resolve an immutable baseline commit')
    original, gitlinks = read_commit(root, commit)
    if any(in_sources(link, roots) or any(in_sources(root_name, [link]) for root_name in roots) for link in gitlinks):
        raise ValueError('A production root overlaps a submodule without committed content')
    names = git(root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard').decode('utf-8').split('\0')
    names = [name for name in names if name]
    names.extend(support_names(root, support, excluded))
    current = local_files(root, names, excluded)
    for name in roots:
        if not any(in_sources(path, [name]) for path in set(original) | set(current)):
            raise ValueError('Production root contains no original or current files: ' + name)
    baseline = {name: raw for name, raw in current.items() if not in_sources(name, roots)}
    baseline.update({name: raw for name, raw in original.items() if in_sources(name, roots)})
    check_size(baseline)
    shared = inventory({name: raw for name, raw in current.items() if not in_sources(name, roots)})
    metadata = {'baseline_commit': commit, 'excluded_gitlinks': gitlinks, 'baseline_representation': 'Raw committed blob bytes; no archive or checkout conversions', 'source_roots': roots, 'support_paths': list(support),
                'baseline_files': inventory(baseline), 'current_files': inventory(current),
                'identical_nonproduction_files': shared,
                'source_differences': sorted(name for name in set(baseline) | set(current)
                                             if baseline.get(name) != current.get(name)),
                'limits': {'maximum_snapshot_bytes': MAX_BYTES, 'maximum_snapshot_files': MAX_FILES}}
    return baseline, current, metadata


def materialize(folder, files):
    folder.mkdir(parents=True, exist_ok=False)
    for name, raw in files.items():
        target = folder / relative_name(name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)


def source_inventory(folder, roots):
    files = {}
    for root_name in roots:
        path = folder / root_name
        paths = [path] if path.is_file() else list(path.rglob('*')) if path.exists() else []
        for item in paths:
            if item.is_symlink() or item.resolve() != item.absolute():
                raise ValueError('Executed source contains a link')
            if item.is_file() and '__pycache__' not in item.parts:
                if item.is_symlink() or not item.resolve().is_relative_to(folder.resolve()):
                    raise ValueError('Executed source contains an escaping link')
                files[item.relative_to(folder).as_posix()] = item.read_bytes()
    return inventory(files)


def parse_cases(path):
    if not path.exists():
        return None
    try:
        tree = ET.parse(path)
    except ET.ParseError:
        return None
    cases = []
    for case in tree.getroot().iter('testcase'):
        present = [name for name in ('failure', 'error', 'skipped') if case.find(name) is not None]
        if len(present) > 1 or not case.attrib.get('name'):
            return None
        cases.append({'name': case.attrib.get('classname', '') + '::' + case.attrib['name'],
                      'status': present[0] if present else 'passed'})
    return cases


def classify(before, after):
    """Use observed cases, never an absent outcome or a successful exit alone."""
    for record in (before, after):
        cases = record.get('cases')
        if (record.get('timed_out') or not record.get('source_unchanged') or not record.get('inputs_unchanged')
                or not record.get('imports_verified') or not cases):
            return {'observation': 'inconclusive', 'reason': 'Missing cases, timeout, changed inputs, or unverified imports.'}
        counts = Counter(case['status'] for case in cases)
        if set(counts) - {'passed', 'failure', 'skipped'} or counts['passed'] + counts['failure'] == 0:
            return {'observation': 'inconclusive', 'reason': 'Errors, unknown outcomes, or no executed cases.'}
        expected_exit = 1 if counts['failure'] else 0
        if record.get('exit_code') != expected_exit:
            return {'observation': 'inconclusive', 'reason': 'Exit code does not agree with case outcomes.'}
    identities = lambda record: Counter(case['name'] for case in record['cases'])
    if identities(before) != identities(after) or any(count != 1 for count in identities(before).values()):
        return {'observation': 'inconclusive', 'reason': 'Case identities changed or are ambiguous.'}
    previous = {case['name']: case['status'] for case in before['cases']}
    current = {case['name']: case['status'] for case in after['cases']}
    if {name for name, status in previous.items() if status == 'skipped'} != {name for name, status in current.items() if status == 'skipped'}:
        return {'observation': 'inconclusive', 'reason': 'Skipped-case set changed.'}
    corrected = sorted(name for name in previous if previous[name] == 'failure' and current[name] == 'passed')
    regressed = sorted(name for name in previous if previous[name] == 'passed' and current[name] == 'failure')
    failures_before = sum(value == 'failure' for value in previous.values())
    failures_after = sum(value == 'failure' for value in current.values())
    if failures_after == 0 and corrected:
        observation = 'witnessed_repair'
    elif failures_before == failures_after == 0:
        observation = 'test_does_not_detect_original_bug'
    elif regressed:
        observation = 'observed_regression'
    else:
        observation = 'repair_still_fails'
    return {'observation': observation, 'corrected_cases': corrected, 'regressed_cases': regressed,
            'baseline_failures': failures_before, 'current_failures': failures_after,
            'scope': 'Evidence for these supplied tests and source roots; not proof of task correctness.'}


def run_tests(folder, source_roots, modules, input_files, python, pytest_arguments, timeout, runner=None):
    """Execute only inside a retained copy, with the caller's permitted runtime."""
    output = folder / '.witness-output'
    output.mkdir(exist_ok=False)
    xml = output / 'cases.xml'
    arguments = list(pytest_arguments) + ['--junitxml', str(xml)]
    write_json(output / 'run.json', {'modules': modules, 'source_roots': source_roots,
                                   'runner': runner, 'arguments': arguments})
    (output / 'bootstrap.py').write_text(BOOTSTRAP, encoding='utf-8', newline='\n')
    command = [str(python), str(output / 'bootstrap.py')]
    env = os.environ.copy()
    # Explicit local source ordering avoids the caller's checkout on PYTHONPATH.
    env.update(PYTHONPATH=os.pathsep.join(map(str, (folder, folder / 'src'))),
               PYTHONDONTWRITEBYTECODE='1', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',
               TEMP=str(output), TMP=str(output), HYPOTHESIS_STORAGE_DIRECTORY=str(output / 'hypothesis'))
    before = source_inventory(folder, source_roots)
    started = time.perf_counter()
    flags = {'creationflags': subprocess.CREATE_NO_WINDOW} if os.name == 'nt' else {'start_new_session': True}
    timed_out, termination = False, None
    with (output / 'stdout.txt').open('wb') as stdout, (output / 'stderr.txt').open('wb') as stderr:
        process = subprocess.Popen(command, cwd=folder, env=env, stdout=stdout, stderr=stderr, **flags)
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            if os.name == 'nt':
                stopped = subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                                         capture_output=True, timeout=20)
                termination = {'exit_code': stopped.returncode,
                               'stdout': stopped.stdout.decode('utf-8', errors='replace'),
                               'stderr': stopped.stderr.decode('utf-8', errors='replace')}
            else:
                os.killpg(process.pid, signal.SIGKILL)
                termination = {'signal': 'SIGKILL', 'scope': 'process group'}
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
    elapsed = time.perf_counter() - started
    source_error = None
    try:
        after = source_inventory(folder, source_roots)
    except (OSError, ValueError) as error:
        after, source_error = None, str(error)
    changed_inputs = []
    for name, expected in input_files.items():
        path = folder / name
        if (not path.is_file() or path.is_symlink() or path.resolve() != path.absolute()
                or sha(path.read_bytes()) != expected):
            changed_inputs.append(name)
    cases = parse_cases(xml)
    imports_path = output / 'imports.json'
    imports = json.loads(imports_path.read_text(encoding='utf-8')) if imports_path.exists() else {}
    result = {'command': command, 'exit_code': process.returncode, 'timed_out': timed_out,
              'termination': termination, 'seconds': elapsed, 'cases': cases,
              'source_unchanged': before == after, 'source_before': before, 'source_after': after,
              'source_error': source_error,
              'inputs_unchanged': not changed_inputs, 'changed_input_files': changed_inputs,
              'imports': imports, 'imports_verified': all(imports.get(phase, {}).get('verified', False) for phase in ('before', 'after')),
              'case_counts': dict(Counter(case['status'] for case in cases)) if cases is not None else None,
              'stdout_path': str(output / 'stdout.txt'), 'stderr_path': str(output / 'stderr.txt'),
              'junit_path': str(xml),
              'outputs': {name: {'bytes': (output / name).stat().st_size,
                                 'sha256': sha((output / name).read_bytes())}
                          for name in ('stdout.txt', 'stderr.txt', 'cases.xml', 'imports.json') if (output / name).exists()}}
    write_json(output / 'result.json', result)
    return result


def check(root, base, source_roots, pytest_arguments, *, modules, python=sys.executable,
          runner=None, support=(), output_root='.repair-witness', timeout=120):
    if not 0 < timeout <= 600:
        raise ValueError('Each local test run must have a timeout in (0, 600] seconds')
    if not pytest_arguments:
        raise ValueError('Specify the regression tests to compare')
    if not modules or len(set(modules)) != len(modules):
        raise ValueError('Declare distinct Python import modules for source-origin verification')
    if any(arg.startswith('--junit') for arg in pytest_arguments):
        raise ValueError('The checker owns the JUnit output destination')
    root = Path(root).resolve()
    python = Path(python).resolve()
    if not python.is_file():
        raise ValueError('Python runtime is absent')
    if runner:
        runner = relative_name(runner)
    started = time.perf_counter()
    baseline, current, metadata = paired_snapshots(root, base, source_roots, support, output_root)
    if runner and runner not in current:
        raise ValueError('The test runner must be included among identical support files')
    destination = root / relative_name(output_root) / uuid.uuid4().hex
    if not destination.resolve().is_relative_to(root):
        raise ValueError('Output directory escapes workspace')
    destination.mkdir(parents=True, exist_ok=False)
    metadata.update(version=VERSION, python=str(python), python_sha256=sha(python.read_bytes()),
                    modules=list(modules),
                    pytest_arguments=list(pytest_arguments), runner=runner, timeout_seconds_per_version=timeout,
                    environment={'inherit': 'current process except explicit local import/temp/test-plugin settings',
                                 'network_and_filesystem': 'inherited caller permissions; no new sandbox',
                                 'plugins_autoload': False, 'source_pythonpath': ['current copy', 'current copy/src']},
                    source_tool_sha256=sha(Path(__file__).read_bytes()))
    write_json(destination / 'inputs.json', metadata)
    materialize(destination / 'baseline', baseline)
    materialize(destination / 'current', current)
    records = {}
    for name in ('baseline', 'current'):
        records[name] = run_tests(destination / name, metadata['source_roots'], list(modules), metadata[name + '_files'], python,
                                  pytest_arguments, timeout, runner)
    result = {'version': VERSION, **classify(records['baseline'], records['current']),
              'records': records, 'total_seconds': time.perf_counter() - started,
              'baseline_commit': metadata['baseline_commit'],
              'source_differences': metadata['source_differences'],
              'input_manifest': str(destination / 'inputs.json'), 'result_path': str(destination / 'result.json'),
              'model_calls': 0, 'limits': 'One paired local observation; test relevance and determinism are not established.'}
    write_json(destination / 'result.json', result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--base', required=True)
    parser.add_argument('--source', action='append', required=True, help='Production file or directory, repeatable')
    parser.add_argument('--module', action='append', required=True, help='Import module whose origin must be copied production source')
    parser.add_argument('--python', default=sys.executable)
    parser.add_argument('--runner', help='Workspace-relative pytest wrapper, otherwise python -m pytest')
    parser.add_argument('--support', action='append', default=[], help='Additional ignored support files/directories, identical in both copies')
    parser.add_argument('--output-root', default='.repair-witness')
    parser.add_argument('--timeout', type=float, default=120)
    parser.add_argument('pytest_arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    arguments = args.pytest_arguments[1:] if args.pytest_arguments[:1] == ['--'] else args.pytest_arguments
    try:
        result = check(args.root, args.base, args.source, arguments, modules=args.module, python=args.python, runner=args.runner,
                       support=args.support, output_root=args.output_root, timeout=args.timeout)
    except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError) as error:
        print(json.dumps({'observation': 'inconclusive', 'error': str(error)}))
        return 2
    print(json.dumps({key: result[key] for key in ('observation', 'total_seconds', 'source_differences', 'result_path')}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

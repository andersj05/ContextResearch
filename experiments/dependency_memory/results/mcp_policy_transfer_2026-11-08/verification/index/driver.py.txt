"""Retain ordinary offline repository checks and their exact input bindings."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from .acquire import ROOT, RUN
from .audit_intake import read, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['full', 'suite', 'paper', 'navigation', 'index'])
    args = parser.parse_args()
    output = RUN / 'verification' / args.mode
    output.mkdir(parents=True, exist_ok=False)
    suite_root = ROOT / 'build/mcp-policy-intake-offline-20261108'
    commands = {
        'full': ['scripts/validate_context_repo.py'],
        'suite': ['scripts/run_offline_tests_parallel.py', '--output', str(suite_root),
                  '--workers', '4', '--top-level-directory', '.'],
        'paper': ['scripts/build_paper.py'],
        'navigation': ['scripts/validate_context_repo.py', '--navigation-only'],
        'index': ['scripts/build_experiment_index.py', '--check'],
    }
    paths = list(Path(__file__).parent.glob('*.py'))
    paths += [ROOT / p for p in read(RUN / 'intake-freeze.json')['bindings_sha256']]
    paths += [ROOT / 'scripts/validate_context_repo.py', ROOT / 'scripts/run_offline_tests_parallel.py']
    bindings = {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}
    command = [sys.executable] + commands[args.mode]
    (output / 'driver.py.txt').write_bytes(Path(__file__).read_bytes())
    started = time.perf_counter()
    try:
        result = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True,
            timeout=1800, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1',
                     PYTHONPATH=os.pathsep.join([str(ROOT / 'experiments/dependency_memory'), str(ROOT)])))
        stdout, stderr, code = result.stdout, result.stderr, result.returncode
        timed_out = False
    except subprocess.TimeoutExpired as error:
        stdout, stderr, code = error.stdout or b'', error.stderr or b'', None
        timed_out = True
    (output / 'stdout.txt').write_bytes(stdout)
    (output / 'stderr.txt').write_bytes(stderr)
    record = {'mode': args.mode, 'command': command, 'exit_code': code, 'timed_out': timed_out,
              'seconds': time.perf_counter() - started, 'inputs_sha256': bindings,
              'changed_inputs': [p for p, digest in bindings.items() if sha(ROOT / p) != digest],
              'stdout_sha256': sha(output / 'stdout.txt'), 'stderr_sha256': sha(output / 'stderr.txt'),
              'model_calls': 0}
    (output / 'record.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8', newline='\n')
    if args.mode == 'suite':
        destination = RUN / 'verification/offline-suite'
        destination.mkdir(exist_ok=False)
        copied = []
        for path in sorted(suite_root.rglob('*')):
            relative = path.relative_to(suite_root)
            if not path.is_file() or any(part in ('tmp', '__pycache__') for part in relative.parts):
                continue
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            assert sha(path) == sha(target)
            copied.append({'source': path.relative_to(ROOT).as_posix(),
                           'retained': target.relative_to(ROOT).as_posix(), 'sha256': sha(target)})
        with (RUN / 'verification/suite-copy-manifest.json').open('x', encoding='utf-8', newline='\n') as stream:
            json.dump({'count': len(copied), 'all_copies_verified': True, 'files': copied}, stream, indent=2)
            stream.write('\n')
    print(json.dumps({k: v for k, v in record.items() if k != 'inputs_sha256'}))
    if code:
        print(stderr.decode('utf-8', errors='replace')[-1000:])
    raise SystemExit(code if code is not None else 124)


if __name__ == '__main__':
    main()

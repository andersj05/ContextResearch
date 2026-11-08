"""Local source/reference controls for ordered Markdown intake, no source selector."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import tomllib
from datetime import datetime, timezone
from .acquire import ROOT, RUN, WORK
from ..native_tool_transfer.source import extract_source

PYTHON = Path('C:/Users/jense/AppData/Local/Temp/contextresearch-native-tool-transfer-20261108/runtime/Scripts/python.exe')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def materialize(identity, condition):
    root = WORK / 'qualification' / (identity + '-' + condition)
    extract_source(RUN / 'source_archives' / (identity + '-base.tar.gz'), root)
    ref = WORK / 'sources' / (identity + '-reference')
    differences = []
    for path in sorted(ref.rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(ref)
        old = root / relative
        if not old.is_file() or old.read_bytes() != path.read_bytes():
            differences.append(relative.as_posix())
            if ((condition in ('base', 'reference') and relative.parts[0] == 'tests') or
                (condition in ('reference', 'reference-public') and relative.parts[0] == 'markdown')):
                old.parent.mkdir(parents=True, exist_ok=True)
                old.write_bytes(path.read_bytes())
    removed = [p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()
               and not (ref / p.relative_to(root)).exists()]
    if removed:
        raise ValueError('Archive removal requires explicit review: ' + repr(removed))
    # Materialize only the declared entry-point metadata, without invoking a
    # packaging backend or changing project code. Required for short extensions.
    config = tomllib.loads((root / 'pyproject.toml').read_text(encoding='utf-8'))
    metadata = root / '.qualification' / 'metadata' / 'Markdown-0.0.dist-info'
    metadata.mkdir(parents=True)
    (metadata / 'METADATA').write_text('Metadata-Version: 2.1\nName: Markdown\nVersion: 0.0\n', encoding='utf-8')
    lines = []
    for group, entries in config['project']['entry-points'].items():
        lines += ['[' + group + ']'] + [k + ' = ' + v for k, v in entries.items()] + ['']
    (metadata / 'entry_points.txt').write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    return root, differences


def grade(identity, condition):
    saved = RUN / 'qualification' / (identity + '-' + condition)
    saved.mkdir(parents=True, exist_ok=False)
    root, differences = materialize(identity, condition)
    driver = Path(__file__).with_name('unittest_runner.py')
    output = saved / 'cases.json'
    command = [str(PYTHON), '-B', str(driver), '--root', str(root), '--module', 'markdown', '--output', str(output)]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', PYTHONHASHSEED='0', PYTHONPATH='')
    started = time.perf_counter()
    record = {'identity': identity, 'condition': condition, 'command': command, 'cwd': str(root),
              'started_utc': datetime.now(timezone.utc).isoformat(), 'changed_paths': differences,
              'driver_sha256': digest(driver), 'grade_driver_sha256': digest(__file__),
              'python_sha256': digest(PYTHON), 'archive_sha256': digest(RUN / 'source_archives' / (identity + '-base.tar.gz'))}
    try:
        result = subprocess.run(command, cwd=root, env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=240)
        record.update(exit_code=result.returncode, timed_out=False)
        stdout, stderr = result.stdout, result.stderr
    except subprocess.TimeoutExpired as error:
        record.update(exit_code=None, timed_out=True)
        stdout, stderr = error.stdout or b'', error.stderr or b''
    record['seconds'] = time.perf_counter() - started
    (saved / 'stdout.txt').write_bytes(stdout)
    (saved / 'stderr.txt').write_bytes(stderr)
    if output.exists():
        cases = json.loads(output.read_text(encoding='utf-8'))
        record.update(success=cases['success'] and record['exit_code'] == 0, counts=cases['counts'],
                      cases_sha256=digest(output), collected=len(cases['collected']))
    else:
        record.update(success=False, counts=None, collected=None)
    (saved / 'grade.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('identity')
    parser.add_argument('--conditions', nargs='+', default=['public', 'base', 'reference'])
    args = parser.parse_args()
    if any(c not in ('public', 'base', 'reference', 'reference-public') for c in args.conditions):
        raise ValueError('Unknown control')
    for condition in args.conditions:
        grade(args.identity, condition)

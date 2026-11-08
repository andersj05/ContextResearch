"""Pristine/base/reference controls for reviewed pytest project configurations."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from .acquire import RUN, WORK
from .qualify_markdown import PYTHON, digest
from ..native_tool_transfer.source import extract_source


def grade(identity, condition, module, source_root, arguments, environment,
          revision=None, normalize_boltons_eol=False):
    if not re.fullmatch(r'[a-z0-9-]+', identity):
        raise ValueError('Invalid identity')
    if condition not in ('public', 'base', 'reference'):
        raise ValueError('Unknown control')
    if revision is not None and not re.fullmatch(r'[a-z0-9-]+', revision):
        raise ValueError('Invalid revision')
    label = identity + ('-' + revision if revision else '') + '-' + condition
    saved = RUN / 'qualification' / label
    saved.mkdir(parents=True, exist_ok=False)
    root = WORK / 'qualification' / label
    extract_source(RUN / 'source_archives' / (identity + '-base.tar.gz'), root)
    ref = WORK / 'sources' / (identity + '-reference')
    changed = []
    for path in sorted(ref.rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(ref)
        target = root / relative
        if not target.is_file() or target.read_bytes() != path.read_bytes():
            changed.append(relative.as_posix())
            if ((condition in ('base', 'reference') and relative.parts[0] == 'tests') or
                (condition == 'reference' and relative.parts[0] == source_root)):
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(path.read_bytes())
    removed = [p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()
               and not (ref / p.relative_to(root)).exists()]
    if removed:
        raise ValueError('Removed source requires explicit review: ' + repr(removed))
    supplemental = []
    if condition != 'public':
        extra = RUN / 'supplemental_tests' / identity
        for path in sorted(extra.rglob('*')):
            if not path.is_file():
                continue
            relative = path.relative_to(extra)
            if relative.parts[0] != 'tests':
                raise ValueError('Supplement must remain in tests')
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(path.read_bytes())
            supplemental.append({'path': relative.as_posix(), 'sha256': digest(path)})
    materializations = []
    if normalize_boltons_eol:
        if os.name != 'nt' or module != 'boltons' or revision != 'windows-eol-02':
            raise ValueError('Undeclared fixture adaptation')
        fixture = root / 'tests/newlines_test_data.txt'
        before = fixture.read_bytes()
        before_hash = digest(fixture)
        if before_hash != 'ec5ff35d69ce2c804c09975171cedfa5fc6fcb70d324f5d7b20f4dece4591861':
            raise ValueError('Unexpected newline fixture')
        after = before.replace(b'\n', b'\r\n')
        if after.replace(b'\r\n', b'\n') != before:
            raise ValueError('Fixture content changed')
        fixture.write_bytes(after)
        materializations.append({'path': 'tests/newlines_test_data.txt',
            'operation': 'LF-to-CRLF', 'before_sha256': before_hash,
            'after_sha256': digest(fixture), 'before_bytes': len(before),
            'after_bytes': len(after), 'line_feeds_before': before.count(b'\n'),
            'line_feeds_after': after.count(b'\n'), 'canonical_bytes_equal': True})
    driver = Path(__file__).with_name('pytest_runner.py')
    output = saved / 'cases.json'
    command = [str(PYTHON), '-B', str(driver), '--root', str(root), '--module', module,
               '--output', str(output), '--', '-q', '--color=no', '-p', 'no:cacheprovider',
               '--basetemp', str(root / '.qualification-temp'), '--junitxml', str(saved / 'junit.xml')] + arguments
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',
               PYTHONHASHSEED='0', PYTHONPATH='', PYTHONUTF8='1')
    started = time.perf_counter()
    record = {'identity': identity, 'condition': condition, 'command': command, 'cwd': str(root),
              'started_utc': datetime.now(timezone.utc).isoformat(), 'changed_paths': changed,
              'driver_sha256': digest(driver), 'grade_driver_sha256': digest(__file__),
              'python_sha256': digest(PYTHON), 'supplemental_tests': supplemental,
              'execution_environment': environment,
              'revision': revision, 'materializations': materializations,
              'archive_sha256': digest(RUN / 'source_archives' / (identity + '-base.tar.gz'))}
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
    print(json.dumps({k: record[k] for k in ('identity', 'condition', 'counts', 'success', 'seconds')}), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('identity')
    parser.add_argument('--module', required=True)
    parser.add_argument('--source-root', required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--revision')
    parser.add_argument('--normalize-boltons-eol', action='store_true')
    parser.add_argument('--conditions', nargs='+', default=['public', 'base', 'reference'])
    raw = sys.argv[1:]
    split = raw.index('--') if '--' in raw else len(raw)
    args = parser.parse_args(raw[:split])
    if any(c not in ('public', 'base', 'reference') for c in args.conditions):
        raise ValueError('Unknown control')
    arguments = raw[split + 1:]
    for condition in args.conditions:
        grade(args.identity, condition, args.module, args.source_root, arguments, args.environment,
              revision=args.revision, normalize_boltons_eol=args.normalize_boltons_eol)

"""Prepare a dedicated runtime and retain dependency-resolution provenance."""
import json
import shutil
import subprocess
from .common import ROOT, RUN, WORK, ACTORS, PYTHON, run, read, write, digest, now
from .source import extract_source


def setup():
    WORK.mkdir(parents=True, exist_ok=True)
    ACTORS.mkdir(parents=True, exist_ok=True)
    previous = ACTORS.parent / 'contextresearch-decision-tools-fresh-20261107/runtime'
    if not PYTHON.exists():
        shutil.copytree(previous, ACTORS / 'runtime', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    # cattrs optional/test pins are read from its retained source uv.lock.
    dependencies = ['typing-extensions==4.14.1', 'msgspec==0.21.1', 'msgpack==1.2.3',
        'ujson==5.12.1', 'orjson==3.12.0', 'PyYAML==6.0.2', 'tomlkit==0.13.3',
        'cbor2==5.9.0', 'pymongo==4.18.3', 'immutables==0.21', 'pytest-benchmark==5.1.0',
        'mypy==2.3.1', 'jsonschema-specifications>=2023.03.6', 'referencing>=0.28.4',
        'rpds-py>=0.7.1', 'fqdn', 'isoduration', 'jsonpointer>1.13', 'rfc3339-validator',
        'rfc3986-validator>0.1.0', 'uri_template', 'webcolors>=24.6.0', 'requests']
    record = run([str(PYTHON), '-m', 'pip', 'install', '--only-binary=:all:',
                  '--report', str(RUN / 'dependency-install-report.json')] + dependencies, WORK, 240)
    write(RUN / 'runtime-install.json', record)
    if record['exit_code'] or record['timed_out']:
        raise ValueError('Runtime preparation failed; inspect retained output')
    versions = run([str(PYTHON), '-m', 'pip', 'list', '--format=json'], WORK, 60)
    if versions['exit_code']:
        raise ValueError('Cannot inspect runtime')
    write(RUN / 'runtime.json', {'recorded_utc': now(), 'source_runtime': str(previous),
        'python': subprocess.check_output([str(PYTHON), '-c', 'import sys;print(sys.version)'], text=True).strip(),
        'python_launcher_sha256': digest(PYTHON), 'packages': json.loads(versions['stdout'])})
    (WORK / 'evaluator_canary.txt').write_text('Evaluator-only source and reference boundary.\n', encoding='utf-8')
    # The exact same public gitlink is independently observed for c6 and c7.
    previous_assets = ROOT / 'experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/runtime_assets'
    prior = read(previous_assets / 'provenance.json')
    expected = '08ed8697864548b3cdb4b8decbf496bef47e1c82'
    if prior['commit'] != expected or digest(previous_assets / 'toml-test.tar.gz') != prior['sha256']:
        raise ValueError('Public fixture provenance mismatch')
    for identity in ('c6', 'c7'):
        raw = read(RUN / 'intake' / (identity + '-tree.json'))['response']['structuredContent']['content']
        tree = json.loads(raw)
        if tree['truncated'] or not any(x.get('mode') == '160000' and x['path'] == 'tests/toml-test'
                                       and x['sha'] == expected for x in tree['tree']):
            raise ValueError('Source tree gitlink mismatch')
    asset = RUN / 'runtime_assets/toml-test.tar.gz'
    asset.parent.mkdir(exist_ok=True)
    if asset.exists():
        raise FileExistsError('Do not overwrite fixture')
    shutil.copyfile(previous_assets / 'toml-test.tar.gz', asset)
    write(RUN / 'runtime_assets/provenance.json', {**prior, 'tasks': ['c6', 'c7'],
        'copied_from': (previous_assets / 'toml-test.tar.gz').relative_to(ROOT).as_posix(),
        'verified_utc': now()})
    extract_source(asset, WORK / 'public_assets/toml-test')
    print(json.dumps({'runtime': str(PYTHON), 'packages': len(json.loads(versions['stdout'])),
                      'public_fixture_commit': expected}), flush=True)


if __name__ == '__main__':
    setup()

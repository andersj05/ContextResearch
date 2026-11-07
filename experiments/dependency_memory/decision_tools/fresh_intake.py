"""Acquire source-only pinned snapshots for the prospectively frozen comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
from . import exposure
from ..codex_workflow.acquire import extract

ROOT = exposure.ROOT
RUN = ROOT / 'experiments/dependency_memory/results/decision_tools_fresh_2026-11-06'
WORK = ROOT / 'build/decision-tools/fresh'


def acquire():
    freeze = exposure.read(RUN / 'controller_freeze.json')
    for path, expected in freeze['files'].items():
        if exposure.digest(ROOT / path) != expected:
            raise ValueError('Controller changed after freeze: ' + path)
    candidates = RUN / 'intake/candidates_v2.json'
    for task in exposure.read(candidates if candidates.exists() else RUN / 'intake/candidates.json'):
        assets = [(f"https://codeload.github.com/{task['repo']}/tar.gz/{task['base']}",
                   RUN / 'source_archives' / task.get('archive_name',task['id']+'.tar.gz'), 25_000_000)]
        assets += [(f"https://raw.githubusercontent.com/{task['repo']}/{task['head']}/{relative}",
                    RUN / 'reference' / task['id'] / relative, 2_000_000) for relative in task['files']]
        records = []
        for url, path, limit in assets:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                request = urllib.request.Request(url, headers={'User-Agent': 'ContextResearch-decision-tools-fresh'})
                with urllib.request.urlopen(request, timeout=90) as response:
                    data = response.read(limit + 1)
                if len(data) > limit:
                    raise ValueError('Source asset exceeds declared bound')
                with path.open('xb') as stream:
                    stream.write(data)
            records.append({'url':url,'path':path.relative_to(RUN).as_posix(),
                            'sha256':exposure.digest(path),'bytes':path.stat().st_size})
        destination = RUN / 'intake' / (task.get('source_folder',task['id']) + '-provenance.json')
        if destination.exists():
            if exposure.read(destination)['assets'] != records:
                raise ValueError('Saved source provenance differs')
        else:
            exposure.write(destination, {'acquired_utc':exposure.now(),'assets':records})
        source = WORK / 'source' / task.get('source_folder',task['id'])
        if not source.exists():
            extract(RUN / 'source_archives' / (task['id'] + '.tar.gz'), source)
        print(json.dumps({'task':task['id'],'assets':len(records),'bytes':sum(r['bytes'] for r in records)}),flush=True)


def public_fixture():
    pins = []
    for identity in ('b7','b8'):
        response = exposure.read(RUN / 'intake' / (identity + '-git-tree.json'))
        tree = json.loads(response['value']['structuredContent']['content'])
        if tree['truncated']:
            raise ValueError('Incomplete upstream tree')
        pins.append(next(row['sha'] for row in tree['tree'] if row['path']=='tests/toml-test' and row['mode']=='160000'))
    if len(set(pins)) != 1:
        raise ValueError('This public fixture acquisition expects the same declared gitlink')
    url = 'https://codeload.github.com/BurntSushi/toml-test/tar.gz/' + pins[0]
    output = RUN / 'runtime_assets/toml-test.tar.gz'
    output.parent.mkdir(parents=True,exist_ok=True)
    with urllib.request.urlopen(url,timeout=90) as response:
        data=response.read(25_000_001)
    if len(data)>25_000_000:
        raise ValueError('Fixture size bound')
    with output.open('xb') as stream:
        stream.write(data)
    exposure.write(RUN/'runtime_assets/provenance.json',{'url':url,'commit':pins[0],
        'tasks':['b7','b8'],'sha256':exposure.digest(output),'bytes':len(data),
        'purpose':'Public pinned TOML conformance fixtures omitted by GitHub source archives.'})
    extract(output,WORK/'public_assets/toml-test')
    print(json.dumps({'public_fixture':pins[0],'bytes':len(data)}))


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public-fixture',action='store_true')
    public_fixture() if parser.parse_args().public_fixture else acquire()

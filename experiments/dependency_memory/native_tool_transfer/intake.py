"""Pin public task assets; no model screening or repository setup execution."""
import argparse
import json
from pathlib import Path
import urllib.request
from ..decision_tools import exposure
from .source import extract_source

ROOT = exposure.ROOT
RUN = ROOT / 'experiments/dependency_memory/results/native_tool_transfer_2026-11-08'
WORK = ROOT / 'build/native-tool-transfer/20261108'


def verify_controller():
    for relative, expected in exposure.read(RUN / 'controller_freeze.json')['files'].items():
        if exposure.digest(ROOT / relative) != expected:
            raise ValueError('Policy or design changed after intake freeze: ' + relative)


def acquire():
    verify_controller()
    for task in exposure.read(RUN / 'intake/candidates.json'):
        assets = [(f"https://codeload.github.com/{task['repo']}/tar.gz/{task['base']}",
                   RUN / 'source_archives' / (task['id'] + '.tar.gz'), 25_000_000)]
        assets += [(f"https://raw.githubusercontent.com/{task['repo']}/{task['head']}/{relative}",
                    RUN / 'reference' / task['id'] / relative, 2_000_000) for relative in task['files']]
        records = []
        for url, path, limit in assets:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                request = urllib.request.Request(url, headers={'User-Agent': 'ContextResearch-tool-transfer'})
                with urllib.request.urlopen(request, timeout=90) as response:
                    data = response.read(limit + 1)
                if len(data) > limit:
                    raise ValueError('Source asset exceeds declared bound')
                with path.open('xb') as stream:
                    stream.write(data)
            records.append({'url': url, 'path': path.relative_to(RUN).as_posix(),
                            'sha256': exposure.digest(path), 'bytes': path.stat().st_size})
        destination = RUN / 'intake' / (task['id'] + '-provenance.json')
        if destination.exists():
            if exposure.read(destination)['assets'] != records:
                raise ValueError('Saved provenance differs')
        else:
            exposure.write(destination, {'acquired_utc': exposure.now(), 'assets': records})
        source = WORK / 'source' / task.get('source_folder', task['id'])
        if not source.exists():
            extract_source(RUN / 'source_archives' / (task['id'] + '.tar.gz'), source,
                           task.get('archive_directory_aliases', []))
        print(json.dumps({'task': task['id'], 'assets': len(records),
                          'bytes': sum(r['bytes'] for r in records)}), flush=True)


if __name__ == '__main__':
    acquire()

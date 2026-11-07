"""Acquire pinned public snapshots and exact changed test assets for v2."""
import json
from pathlib import Path
import urllib.request

from ..codex_workflow.acquire import acquire, sha
from .config import PACKAGE, RUN


def main():
    tasks = json.loads((PACKAGE / 'tasks.json').read_text(encoding='utf-8'))
    acquire(PACKAGE / 'tasks.json', RUN / 'source_archives')
    output = RUN / 'reference'
    records = []
    for task in tasks:
        for relative in task['files']:
            path_part = Path(relative)
            if path_part.is_absolute() or '..' in path_part.parts:
                raise ValueError('Unsafe reference path')
            url = f"https://raw.githubusercontent.com/{task['repo']}/{task['head']}/{relative}"
            path = output / task['id'] / relative
            if not path.exists():
                request = urllib.request.Request(url, headers={'User-Agent': 'ContextResearch-controller-v2-intake'})
                with urllib.request.urlopen(request, timeout=60) as response:
                    data = response.read(2_000_001)
                if len(data) > 2_000_000:
                    raise ValueError('Reference size bound')
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            records.append({'task_id': task['id'], 'path': path.relative_to(output).as_posix(),
                            'url': url, 'sha256': sha(path.read_bytes()), 'bytes': path.stat().st_size})
    (output / 'provenance.json').write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'reference_files': len(records), 'bytes': sum(r['bytes'] for r in records)}))


if __name__ == '__main__':
    main()

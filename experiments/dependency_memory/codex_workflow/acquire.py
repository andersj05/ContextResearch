"""Download pinned public source archives; never execute repository setup code."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile
import urllib.request


def sha(data):
    return hashlib.sha256(data).hexdigest()


def extract(archive, destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    with tarfile.open(archive, 'r:gz') as tar:
        for member in tar.getmembers():
            parts = Path(member.name).parts[1:]
            if not parts:
                continue
            target = destination.joinpath(*parts).resolve()
            if not target.is_relative_to(destination) or member.issym() or member.islnk():
                raise ValueError('Unsafe archive member')
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(tar.extractfile(member).read())
            else:
                raise ValueError('Unsupported archive member')


def runtime_metadata(task, folder):
    """Distribution identity for a source-only snapshot; no installed source copy."""
    if task['repo'] == 'pytoolz/toolz':
        path = Path(folder) / 'toolz-1.0+snapshot.dist-info'
        path.mkdir(exist_ok=True)
        (path / 'METADATA').write_text('Metadata-Version: 2.1\nName: toolz\nVersion: 1.0+snapshot.' + task['base'][:12] + '\n', encoding='utf-8')
    if task['repo'] == 'mahmoud/boltons':
        path = Path(folder) / 'tests/newlines_test_data.txt'
        path.write_bytes(path.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))


def acquire(manifest, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for task in json.loads(Path(manifest).read_text(encoding='utf-8')):
        url = f"https://codeload.github.com/{task['repo']}/tar.gz/{task['base']}"
        path = output / (task['id'] + '.tar.gz')
        if not path.exists():
            request = urllib.request.Request(url, headers={'User-Agent': 'ContextResearch-development-evaluation'})
            with urllib.request.urlopen(request, timeout=90) as response:
                data = response.read(25_000_001)
            if len(data) > 25_000_000:
                raise ValueError('Archive size bound')
            path.write_bytes(data)
        data = path.read_bytes()
        records.append({'task_id': task['id'], 'url': url, 'path': path.name,
                        'sha256': sha(data), 'bytes': len(data)})
        print(json.dumps(records[-1]), flush=True)
    (output / 'provenance.json').write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')


def references(manifest, changes, output):
    output = Path(output)
    changed = json.loads(Path(changes).read_text(encoding='utf-8'))
    records = []
    for task in json.loads(Path(manifest).read_text(encoding='utf-8')):
        for file in changed[task['id']]:
            relative = file['filename']
            if not relative.endswith('.py'):
                continue
            url = f"https://raw.githubusercontent.com/{task['repo']}/{task['head']}/{relative}"
            path = output / task['id'] / relative
            if not path.exists():
                with urllib.request.urlopen(url, timeout=60) as response:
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
    p = argparse.ArgumentParser()
    p.add_argument('manifest')
    p.add_argument('output')
    p.add_argument('--references')
    a = p.parse_args()
    if a.references:
        references(a.manifest, a.references, a.output)
    else:
        acquire(a.manifest, a.output)

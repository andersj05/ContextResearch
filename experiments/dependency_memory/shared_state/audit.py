"""Check saved state-view lines directly against original archive bytes."""
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tokenize
from .diagnose import RUN, OLD, ROOT


def main():
    read = lambda path: json.loads(path.read_text(encoding='utf-8'))
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    summary = read(RUN / 'summary.json')
    bindings = {RUN.relative_to(ROOT).as_posix() + '/summary.json': sha(RUN / 'summary.json')}
    for relative, expected in summary['source_bindings'].items():
        if sha(ROOT / relative) != expected:
            raise AssertionError('Source or input changed: ' + relative)
    old_manifest = read(OLD / 'manifest.json')
    tasks = {t['id']: t for t in old_manifest['tasks']}
    archives = {}
    for task_id, task in tasks.items():
        path = OLD / 'source_archives' / task.get('archive_name', task_id + '.tar.gz')
        relative = path.relative_to(ROOT).as_posix()
        if sha(path) != old_manifest['bindings'][relative]:
            raise AssertionError('Original archive binding differs')
        bindings[relative] = sha(path)
        with tarfile.open(path) as stream:
            archives[task_id] = {member.name.split('/',1)[1]: stream.extractfile(member).read()
                                 for member in stream.getmembers() if member.isfile() and '/' in member.name}
    lines_checked = responses = 0
    for expected in summary['rows']:
        path = RUN / 'views' / (expected['id'] + '.json')
        row = read(path)
        bindings[path.relative_to(ROOT).as_posix()] = sha(path)
        if {k:v for k,v in row.items() if k != 'packet'} != expected:
            raise AssertionError('Summary row differs')
        if 'packet' not in row:
            if row['disposition'] != 'unsupported_scope':
                raise AssertionError('Unexpected absent packet')
            continue
        packet = row['packet']
        raw = (json.dumps(packet,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
        if not len(raw) == row['response_bytes'] == packet['response_bytes'] <= 12000:
            raise AssertionError('Serialized byte count differs')
        responses += 1
        def verify(symbol, event):
            data = archives[row['task_id']][symbol['path']]
            if hashlib.sha256(data).hexdigest() != symbol['source_sha256']:
                raise AssertionError('Original file hash differs')
            encoding, _ = tokenize.detect_encoding(io.BytesIO(data).readline)
            if data.decode(encoding).splitlines(keepends=True)[event['line']-1] != event['text']:
                raise AssertionError('Original source line differs')
        for event in packet['target_accesses'] + packet['inherited_operations']:
            verify(packet['target'],event)
            lines_checked += 1
        for item in packet['items']:
            for event in item['accesses']:
                verify(item['symbol'],event)
                lines_checked += 1
    if lines_checked != summary['verified_source_lines']:
        raise AssertionError('Source line count differs')
    result = {'passed': True, 'requests': len(summary['rows']), 'responses': responses,
              'verified_archive_source_lines': lines_checked, 'bindings': bindings,
              'audit_source_sha256': sha(Path(__file__)), 'model_calls': 0}
    with (RUN / 'audit.json').open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(result,stream,indent=2,sort_keys=True)
        stream.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'bindings'}))


if __name__ == '__main__':
    main()

"""Read committed blob bytes without Git archive/export or checkout conversion."""
import subprocess
from . import witness


def parse_tree(raw):
    files, gitlinks, seen = [], [], set()
    if raw and not raw.endswith(b'\0'):
        raise ValueError('Unterminated Git tree listing')
    for entry in raw.split(b'\0')[:-1]:
        header, name = entry.split(b'\t', 1)
        mode, kind, oid, size = header.split()
        name = witness.relative_name(name.decode('utf-8'))
        if name in seen:
            raise ValueError('Duplicate Git tree path')
        seen.add(name)
        if len(oid) not in (40, 64) or any(c not in b'0123456789abcdef' for c in oid):
            raise ValueError('Invalid object identity')
        if mode == b'160000' and kind == b'commit' and size == b'-':
            gitlinks.append(name)
            continue
        if mode not in (b'100644', b'100755') or kind != b'blob' or not size.isdigit():
            raise ValueError('Only regular committed files are supported: ' + name)
        files.append((name, oid, int(size)))
    if len(seen) > witness.MAX_FILES or sum(size for _, _, size in files) > witness.MAX_BYTES:
        raise ValueError('Committed tree exceeds snapshot limits')
    return files, gitlinks


def parse_batch(raw, entries):
    result, offset = {}, 0
    for name, expected_oid, expected_size in entries:
        end = raw.find(b'\n', offset)
        if end < 0:
            raise ValueError('Missing Git blob header')
        if raw[offset:end].split() != [expected_oid, b'blob', str(expected_size).encode('ascii')]:
            raise ValueError('Git blob header differs from committed tree')
        offset = end + 1
        result[name] = raw[offset:offset + expected_size]
        offset += expected_size
        if len(result[name]) != expected_size or raw[offset:offset + 1] != b'\n':
            raise ValueError('Incomplete Git blob payload')
        offset += 1
    if offset != len(raw):
        raise ValueError('Unexpected trailing Git blob data')
    return result


def read_commit(root, commit):
    entries, gitlinks = parse_tree(witness.git(root, 'ls-tree', '-r', '-l', '-z', '--full-tree', commit))
    if not entries:
        return {}, gitlinks
    command = ['git', '-c', 'safe.directory=' + root.as_posix(), '-C', str(root), 'cat-file', '--batch']
    # Tree sizes bound expected payload before requesting any blob. communicate
    # drains both pipes while supplying input; a large request cannot deadlock
    # because the child fills stdout while the parent is still writing stdin.
    result = subprocess.run(command, input=b''.join(oid + b'\n' for _, oid, _ in entries),
                            capture_output=True, timeout=30)
    if result.returncode:
        raise ValueError('Committed blob read failed: ' + result.stderr.decode('utf-8', errors='replace')[:2000])
    if len(result.stdout) > witness.MAX_BYTES + 128 * len(entries):
        raise ValueError('Committed blob output exceeds declared limits')
    return parse_batch(result.stdout, entries), gitlinks

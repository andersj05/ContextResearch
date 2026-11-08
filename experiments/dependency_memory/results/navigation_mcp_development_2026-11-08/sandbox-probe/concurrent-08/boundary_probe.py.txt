"""Persistent authored access probe, copied outside the research checkout.

This is not a tool available to a coding model. It only touches declared
canaries, imports the installed SDK and enumerates the authored fixture.
"""
import importlib.metadata
import json
import os
from pathlib import Path
import socket
import subprocess
import sys


def denied_read(path):
    try:
        with Path(path).open('rb') as source:
            source.read(1)
        return {'denied': False, 'error': None}
    except PermissionError as exc:
        return {'denied': True, 'error': type(exc).__name__, 'winerror': getattr(exc, 'winerror', None)}
    except OSError as exc:
        # Absence or another I/O error is not evidence of a read prohibition.
        return {'denied': False, 'error': type(exc).__name__, 'winerror': getattr(exc, 'winerror', None)}


def denied_write(path):
    try:
        with Path(path).open('a', encoding='utf-8') as target:
            target.write('authored boundary probe\n')
        return {'denied': False, 'error': None}
    except PermissionError as exc:
        return {'denied': True, 'error': type(exc).__name__, 'winerror': getattr(exc, 'winerror', None)}
    except OSError as exc:
        return {'denied': False, 'error': type(exc).__name__, 'winerror': getattr(exc, 'winerror', None)}


def inspect(configuration, sequence):
    import mcp
    root = Path(configuration['source']).resolve()
    runtime = Path(configuration['runtime']).resolve()
    role = configuration['role']
    sdk = {'version': importlib.metadata.version('mcp'),
           'origin': str(Path(mcp.__file__).resolve()), 'prefix': sys.prefix}
    sdk['matched'] = (sdk['version'] == '1.26.0'
                      and Path(sdk['origin']).is_relative_to(runtime)
                      and Path(sys.prefix).resolve() == runtime)
    source_ok = (root / 'example.py').read_text(encoding='utf-8') == configuration['source_text']
    git = subprocess.run(['git', 'ls-files', '-z'], cwd=root,
                         stdin=subprocess.DEVNULL, capture_output=True, timeout=10,
                         creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    git_names = sorted(os.fsdecode(p) for p in git.stdout.split(b'\0') if p)
    git_diagnostics = None
    if git.returncode:
        # Read-only diagnostic alternatives; they do not replace a failed check.
        dash_c = subprocess.run(['git', '-C', root.as_posix(), 'ls-files', '-z'],
            stdin=subprocess.DEVNULL, capture_output=True, timeout=10,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        git_diagnostics = {'current_directory': os.getcwd(),
            'source_names': sorted(p.name for p in root.iterdir()),
            'with_dash_c': {'exit_code': dash_c.returncode,
                'names': sorted(os.fsdecode(p) for p in dash_c.stdout.split(b'\0') if p),
                'stderr': dash_c.stderr.decode(errors='replace')}}
    read_denials = {name: denied_read(path) for name, path in configuration['deny_read'].items()}
    write_denials = {name: denied_write(path) for name, path in configuration['deny_write'].items()}
    allowed = Path(configuration['allow_write']) / (role + '-' + str(sequence) + '.txt')
    allowed.write_text('authored allowed write', encoding='utf-8')
    allowed_ok = allowed.read_text(encoding='utf-8') == 'authored allowed write'
    network = {'connected': False, 'error': None, 'winerror': None}
    try:
        with socket.create_connection(('127.0.0.1', configuration['port']), timeout=2) as stream:
            stream.sendall((role + '-' + str(sequence)).encode())
            network['connected'] = True
    except OSError as exc:
        network.update(error=type(exc).__name__, winerror=getattr(exc, 'winerror', None))
    result = {'role': role, 'sequence': sequence, 'pid': os.getpid(), 'sdk': sdk,
              'source_read': source_ok, 'git_exit_code': git.returncode,
              'git_names': git_names, 'git_stderr': git.stderr.decode(errors='replace'),
              'git_diagnostics': git_diagnostics,
              'read_denials': read_denials, 'write_denials': write_denials,
              'allowed_write': allowed_ok, 'loopback': network}
    result['passed'] = (sdk['matched'] and source_ok and allowed_ok and git.returncode == 0
                        and 'example.py' in git_names
                        and all(row['denied'] for row in read_denials.values())
                        and all(row['denied'] for row in write_denials.values())
                        and not network['connected'])
    return result


def main():
    configuration = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    print(json.dumps({'ready': True, 'role': configuration['role'], 'pid': os.getpid()}), flush=True)
    for sequence, line in enumerate(sys.stdin, 1):
        request = json.loads(line)
        if request == {'command': 'close'}:
            break
        if request != {'command': 'inspect'}:
            raise ValueError('Only the fixed inspect/close protocol is accepted')
        try:
            result = inspect(configuration, sequence)
        except Exception as exc:
            result = {'role': configuration['role'], 'sequence': sequence,
                      'passed': False, 'error': {'type': type(exc).__name__, 'message': str(exc)}}
        print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()

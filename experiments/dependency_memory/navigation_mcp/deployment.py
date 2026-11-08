"""Copy only source-tool implementation into a fresh, self-contained directory.

This installs no dependencies, edits no agent configuration and calls no model.
The returned startup command uses Python isolation and trusted import aliases.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = Path('experiments/dependency_memory')
FILES = (
    'code_navigation/nav.py', 'context_controller_v2/controller.py',
    'decision_tools/bundle.py', 'shared_state/inspect.py',
    'navigation_mcp/adapter.py', 'navigation_mcp/index.py', 'navigation_mcp/serve.py',
    'navigation_mcp/telemetry.py', 'navigation_mcp/blocking_stdio.py',
)
LAUNCHER = '''"""Isolated entry point for the copied source tools."""
import sys
from pathlib import Path
if not sys.flags.isolated:
    raise SystemExit("Start this launcher with Python -I")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from experiments.dependency_memory.code_navigation import nav
sys.modules['nav'] = nav
from experiments.dependency_memory.context_controller_v2 import controller
sys.modules['source_views'] = controller
from experiments.dependency_memory.navigation_mcp.serve import main
if __name__ == '__main__':
    raise SystemExit(main())
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def deploy(destination, repository, python, *, mode='bundle', enable_state=False,
           journal=None, journal_directory=None, stdio_loop='asyncio'):
    destination = Path(destination).resolve()
    repository, python = Path(repository).resolve(strict=True), Path(python).resolve(strict=True)
    if not repository.is_dir() or not python.is_file() or mode not in ('reader', 'cost', 'bundle'):
        raise ValueError('Expected a repository directory, Python executable and fixed source policy')
    if type(enable_state) is not bool:
        raise ValueError('enable_state must be boolean')
    if stdio_loop not in ('asyncio', 'blocking'):
        raise ValueError('Unsupported stdio loop')
    journal = None if journal is None else Path(journal).resolve()
    journal_directory = None if journal_directory is None else Path(journal_directory).resolve(strict=True)
    if journal is not None and journal_directory is not None:
        raise ValueError('Choose a journal file or an instance journal directory')
    if journal is not None and (journal.is_relative_to(repository) or journal.exists()):
        raise ValueError('Journal must be a new path outside the source root')
    if journal_directory is not None and (not journal_directory.is_dir()
            or journal_directory.is_relative_to(repository)):
        raise ValueError('Journal directory must exist outside the source root')
    if destination.exists():
        raise FileExistsError('Deployment directory must be new; nothing is overwritten')
    # Read the complete declared implementation before creating an output tree.
    payload = {BASE / relative: (ROOT / BASE / relative).read_bytes() for relative in FILES}
    destination.mkdir(parents=True, exist_ok=False)
    paths = {}
    for relative, raw in payload.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        paths[relative.as_posix()] = sha(raw)
    packages = {Path('experiments'), BASE} | {BASE / Path(relative).parent for relative in FILES}
    for package in sorted(packages):
        target = destination / package / '__init__.py'
        target.write_bytes(b'')
        paths[target.relative_to(destination).as_posix()] = sha(b'')
    launcher = destination / 'launch.py'
    launcher.write_bytes(LAUNCHER.encode('utf-8'))
    paths['launch.py'] = sha(launcher.read_bytes())
    args = ['-I', str(launcher), '--root', str(repository), '--mode', mode]
    if stdio_loop != 'asyncio':
        args.extend(['--stdio-loop', stdio_loop])
    if enable_state:
        args.append('--enable-state')
    if journal is not None:
        args.extend(['--journal', str(journal)])
    if journal_directory is not None:
        args.extend(['--journal-directory', str(journal_directory)])
    startup = {'command': str(python), 'args': args, 'cwd': str(destination)}
    manifest = {'version': 'source-tool-deployment-v1', 'copied_files_sha256': paths,
        'repository': str(repository), 'mode': mode, 'state_enabled': enable_state, 'stdio_loop': stdio_loop,
        'journal': str(journal) if journal is not None else None,
        'journal_directory': str(journal_directory) if journal_directory is not None else None,
        'startup': startup, 'sdk_requirement': 'mcp==1.26.0',
        'dependency_scope': 'SDK/runtime installed separately; no tests, evaluator files or research notes copied.',
        'isolation_scope': 'Python import-path isolation, not an operating-system filesystem/network sandbox.',
        'generator_sha256': sha(Path(__file__).read_bytes())}
    (destination / 'deployment.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', required=True)
    parser.add_argument('--repository', required=True)
    parser.add_argument('--python', required=True)
    parser.add_argument('--mode', choices=('reader', 'cost', 'bundle'), default='bundle')
    parser.add_argument('--enable-state', action='store_true')
    parser.add_argument('--stdio-loop', choices=('asyncio', 'blocking'), default='asyncio')
    recording = parser.add_mutually_exclusive_group()
    recording.add_argument('--journal')
    recording.add_argument('--journal-directory')
    args = parser.parse_args(argv)
    manifest = deploy(args.destination, args.repository, args.python,
                      mode=args.mode, enable_state=args.enable_state, journal=args.journal,
                      journal_directory=args.journal_directory, stdio_loop=args.stdio_loop)
    print(json.dumps(manifest['startup'], indent=2))


if __name__ == '__main__':
    main()

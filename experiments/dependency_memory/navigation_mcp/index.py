"""Existing source index with Git stdin isolated from the MCP protocol pipe.

The frozen nav.py is not edited. This override preserves its enumeration and
fallback rules, but Git cannot inherit stdin that carries MCP messages.
"""
import os
from pathlib import Path
import subprocess

from ..code_navigation import nav


class ProtocolIndex(nav.Index):
    def _paths(self):
        paths = None
        options = {'stdin': subprocess.DEVNULL, 'capture_output': True,
                   'timeout': 10, 'check': False}
        if os.name == 'nt':
            options['creationflags'] = subprocess.CREATE_NO_WINDOW
        try:
            probe = subprocess.run(['git', '-C', str(self.root), 'rev-parse', '--show-toplevel'], **options)
            if probe.returncode == 0 and Path(os.fsdecode(probe.stdout).strip()).resolve() == self.root:
                result = subprocess.run(['git', '-C', str(self.root), 'ls-files', '-z',
                                         '--cached', '--others', '--exclude-standard'], **options)
                if result.returncode == 0:
                    paths = [os.fsdecode(item) for item in result.stdout.split(b'\0') if item]
                    self.enumeration = 'git tracked and untracked nonignored files'
        except (OSError, subprocess.TimeoutExpired):
            pass
        if paths is None:
            paths = []
            for folder, dirs, files in os.walk(self.root, followlinks=False):
                dirs[:] = sorted(name for name in dirs if name not in nav.IGNORED and not name.startswith('.')
                                 and not (Path(folder) / name).is_symlink())
                paths.extend((Path(folder) / name).relative_to(self.root).as_posix() for name in sorted(files))
        for relative in sorted(set(paths)):
            path = Path(relative)
            if path.suffix != '.py' or any(part in nav.IGNORED or part.startswith('.') for part in path.parts):
                continue
            if path.is_absolute() or '..' in path.parts:
                continue
            yield path.as_posix()

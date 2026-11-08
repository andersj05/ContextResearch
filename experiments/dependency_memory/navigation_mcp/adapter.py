"""Read-only source operations; no SDK, model, network or repository imports.

The returned-range ledger is recoverable process memory, not an irreversible
memory experiment. It records tool-delivered ranges, not the agent's knowledge.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import threading
import time

from ..decision_tools import bundle
from ..shared_state import inspect as shared_state
from .index import ProtocolIndex

nav, views = bundle.nav, bundle.views
VERSION = 'navigation-mcp-v1'
MODES = ('reader', 'cost', 'bundle')


def integer(value, name, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f'{name} must be an integer in {minimum}..{maximum}')


def string(value, name, maximum=8192):
    if not isinstance(value, str) or len(value) > maximum:
        raise ValueError(f'{name} must be a string of at most {maximum} characters')


@dataclass(frozen=True)
class Emission:
    text: str
    receipt: dict


class SourceTools:
    """Fix root/policy at startup and serialize calls within this process.

    Reindex every successful request with the existing parsing/link policy. A read
    of several files is not an atomic filesystem snapshot; hashes bind each
    returned file. No repository Python code is imported or executed.
    """

    def __init__(self, root, mode='bundle', *, enable_state=False):
        root = Path(root).resolve(strict=True)
        if not root.is_dir() or mode not in MODES or type(enable_state) is not bool:
            raise ValueError('Expected a directory, fixed source policy and boolean state flag')
        self._root, self._mode, self._enable_state = root, mode, enable_state
        self._ledger = {}
        self._lock = threading.RLock()

    def _run(self, command, operation, max_bytes, expected_snapshot):
        integer(max_bytes, 'max_bytes', 1200, 2_000_000)
        if expected_snapshot is not None:
            string(expected_snapshot, 'expected_snapshot', 64)
            if len(expected_snapshot) != 64 or any(c not in '0123456789abcdef' for c in expected_snapshot):
                raise ValueError('expected_snapshot must be a lowercase SHA-256 hex digest')
        with self._lock:
            started = time.perf_counter()
            index = ProtocolIndex(self._root)
            if expected_snapshot is not None and index.snapshot != expected_snapshot:
                raise ValueError('Indexed source changed; refresh the map before using its identifiers')
            before = self._ledger
            _, invalidated = views.valid_seen(index, before)
            packet, audit = operation(index, before)
            data = nav.encode(packet)
            if len(data) > max_bytes or packet['response_bytes'] != len(data):
                raise AssertionError('Source packet byte accounting failed')
            # State-map access lines are deliberately not counted as full-body
            # source exposure. Mapping still invalidates changed/deleted files.
            after = views.update_state(index, before, packet if command == 'read' else {})
            self._ledger = after
            return Emission(data.decode('utf-8'), {
                **audit, 'adapter_version': VERSION, 'command': command,
                'mode': self._mode, 'state_view_enabled': self._enable_state,
                'snapshot_sha256': index.snapshot,
                'packet_bytes': len(data), 'packet_sha256': nav.digest(data),
                'budget_scope': 'UTF-8 inner JSON text, excluding MCP/JSON-RPC framing',
                'index_seconds': index.index_seconds,
                'total_seconds': time.perf_counter() - started,
                'state_invalidated_files': invalidated,
                'state_before': before, 'state_after': after,
            })

    def code_map(self, query='', offset=0, max_bytes=12000, expected_snapshot=None):
        string(query, 'query')
        integer(offset, 'offset', 0, 2_000_000)
        return self._run('map', lambda index, state: (
            nav.bounded(index.map(query, offset=offset), max_bytes), {'view': 'map'}
        ), max_bytes, expected_snapshot)

    def code_read(self, targets, question='', max_bytes=12000, start_line=None,
                  detail='auto', support='auto', expected_snapshot=None):
        if not isinstance(targets, list) or not 1 <= len(targets) <= 12:
            raise ValueError('targets must contain one to twelve symbol identifiers')
        for target in targets:
            string(target, 'target', 4096)
            if not target:
                raise ValueError('Empty target is unavailable; use an identifier from code_map')
        string(question, 'question')
        if start_line is not None:
            integer(start_line, 'start_line', 1, 2_000_000)
        if detail not in ('auto', 'full') or support not in ('auto', 'none'):
            raise ValueError('Use auto/full detail and auto/none support')
        return self._run('read', lambda index, state: bundle.select(
            index, targets, question, self._mode, max_bytes, state, start_line,
            detail, support=support == 'auto'
        ), max_bytes, expected_snapshot)

    def code_state(self, target, offset=0, max_bytes=12000, expected_snapshot=None):
        if not self._enable_state:
            raise ValueError('Shared-state views were not enabled at server startup')
        string(target, 'target', 4096)
        integer(offset, 'offset', 0, 2_000_000)
        return self._run('state_map', lambda index, state: (
            shared_state.inspect(index, target, offset=offset, max_bytes=max_bytes),
            {'view': 'same_class_field_references'}
        ), max_bytes, expected_snapshot)

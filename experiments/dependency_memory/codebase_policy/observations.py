"""Shared observation adapter and actual unchanged reader invocation."""
import copy
from hashlib import sha256
import json

from ..code_navigation import nav


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False,
                       separators=(',', ':')) + '\n').encode('utf-8')


def digest(value):
    return sha256(encode(value)).hexdigest()


def adapt(raw):
    # Hashes identify unseen finite-world variants. Timing/global totals are
    # separate channels. Source and local interpretation metadata stay intact.
    excluded = {'snapshot_sha256', 'source_sha256', 'index', 'response_bytes'}
    def scrub(value):
        if isinstance(value, dict):
            return {k: scrub(v) for k, v in value.items() if k not in excluded}
        if isinstance(value, list):
            return [scrub(v) for v in value]
        return value
    result = scrub(raw)
    result['adapter'] = 'finite-observation-v1'
    result['response_bytes'] = 0
    for _ in range(8):
        actual = len(encode(result))
        if result['response_bytes'] == actual:
            break
        result['response_bytes'] = actual
    assert result['response_bytes'] == len(encode(result))
    return result


def read_packet(index, action):
    raw = index.context(action['selectors'], depth=action['depth'], limit=12)
    # Canonical timing is an audit normalization, not a measured zero runtime.
    raw['index']['seconds'] = 0.0
    raw = nav.bounded(raw, 12000)
    if raw['truncated'] or raw['omitted_items'] or any(
            i.get('next_start_line') is not None for i in raw['items']):
        raise ValueError('Fixture response was truncated')
    return copy.deepcopy(raw), adapt(raw)

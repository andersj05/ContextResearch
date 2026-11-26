"""Shared data formats for the reviewed-change experiment."""
import json
from pathlib import Path
from ..repair_feasibility.data import read, save, sha

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]
OUT = PACKAGE.parent / 'results' / 'guard_feedback_2026-11-26'
WORK = ROOT / 'build' / 'guard-feedback'
PRIOR = '90c61a84e99cc9422b11a5549aee177b891bd917'
SEED = 'guard-feedback-20261126'
ARMS = ('counts', 'change-counts', 'changed-inputs')


def literal(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False)


def rank(namespace, value):
    return sha(f'{SEED}/{namespace}/{value}'.encode())


def cases():
    paths = sorted((PACKAGE / 'cases').glob('*/*.json'))
    rows = [read(p) for p in paths]
    return {r['slug']: r for r in rows if 'probes' in r}


def sealed(path, data):
    if path.exists() and read(path) != data:
        raise ValueError(f'Previously frozen input changed: {path}')
    if not path.exists():
        save(path, data)

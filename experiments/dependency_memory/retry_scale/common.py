"""Release paths, deterministic rankings and stable artifact serialization."""
import hashlib
from pathlib import Path
from ..repair_feasibility.data import read,save,sha

PACKAGE=Path(__file__).resolve().parent
ROOT=PACKAGE.parents[2]
OUT=PACKAGE.parent/'results'/'retry_scale_2026-11-26'
WORK=ROOT/'build'/'retry-scale'


def rank(namespace,value):
    return hashlib.sha256(f'retry-scale-20261126/{namespace}/{value}'.encode()).hexdigest()

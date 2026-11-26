"""Paths, immutable benchmark inputs and deterministic JSON storage."""
import base64
import gzip
import hashlib
import json
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]
OUT = PACKAGE.parent / 'results' / 'repair_feasibility_2026-11-26'
WORK = ROOT / 'build' / 'repair-feasibility'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
    path.write_bytes(gzip.compress(raw,mtime=0) if path.suffix=='.gz' else raw)


def read(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)


def sources():
    data=read(OUT/'sources.json.gz')
    result={}
    for name,row in data['files'].items():
        raw=base64.b64decode(row['base64'],validate=True)
        if sha(raw)!=row['sha256']:
            raise ValueError('Source digest differs: '+name)
        result[name]=raw.decode('utf-8-sig')
    return result

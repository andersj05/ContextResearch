"""File exchange between the credentialed text transport and the offline tool broker."""
import hashlib
import json
import os
from random import Random
from time import monotonic, sleep
from .capture import WORK

BRIDGE = WORK/'exchange'
ARMS = ('ordinary','function','test')
SEED = 20261126


def blocks(names):
    rng = Random(SEED)
    groups = {}
    for name in sorted(names):
        arms = list(ARMS)
        rng.shuffle(arms)
        groups[name] = [dict(id=f'{name}-{rep}-{arm}',case=name,arm=arm,rep=rep)
                        for rep,order in [(1,arms),(2,list(reversed(arms)))] for arm in order]
    return groups


def digest(data):
    return hashlib.sha256(data).hexdigest()


def post(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp = path.with_suffix('.writing')
    tmp.write_bytes((json.dumps(data, ensure_ascii=False, indent=2)+'\n').encode())
    os.replace(tmp,path)


def wait(paths, limit):
    end = monotonic()+limit
    while monotonic()<end:
        for path in paths:
            if path.exists(): return path
        sleep(.08)
    raise TimeoutError('Timed out waiting for '+paths[0].name)

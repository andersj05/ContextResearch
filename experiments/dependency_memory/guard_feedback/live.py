"""Launch text-only isolated editors from an immutable stage allocation."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from ..handoff_reuse import model_session
from ..repair_feasibility import live as transport
from ..trace_repair.transport import CLIENT
from .common import OUT, PACKAGE, ROOT, rank, read, sealed, sha

BASE = ('Edit the supplied Python source using only the text in this request. '
        'Return the requested code or permitted instruction word in the JSON answer string. Tools are disabled.')
CAL = 'A toy module contains def triple(x): return 2 * x. Return a complete corrected module for tripling the input.'
CAP = 70000
WAVE = 4
BUDGETS = {'calibration': 20000, 'acquire': 350000, 'first': 500000, 'extension': 500000,
           'final': 2200000, 'control': 600000}


def allocation(stage, rows, inputs=()):
    schedule = []
    for ident, meta, text in sorted(rows, key=lambda r: rank('order-' + stage, r[0])):
        raw = text.encode()
        if len(raw) > CAP:
            raise ValueError(f'{ident} exceeds {CAP} byte cap')
        path = OUT / 'allocations' / stage / (ident + '.txt')
        path.parent.mkdir(exist_ok=True, parents=True)
        if path.exists() and path.read_bytes() != raw:
            raise ValueError(f'Sealed packet changed: {ident}')
        path.write_bytes(raw)
        schedule.append(dict(id=ident, **meta, bytes=len(raw), sha256=sha(raw)))
    immutable = [PACKAGE/'PROTOCOL.md', PACKAGE/'LAUNCH.md', PACKAGE/'live.py', PACKAGE/'common.py',
                 PACKAGE.parent/'repair_feasibility/live.py', PACKAGE.parent/'review_editors/live.py',
                 PACKAGE.parent/'handoff_reuse/model_session.py', *inputs]
    frozen = dict(stage=stage, model=model_session.MODEL, effort='low', client=CLIENT, wave=WAVE, token_stop=BUDGETS[stage],
                  cap=CAP, instructions=BASE, schedule=schedule,
                  hashes={p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in immutable})
    sealed(OUT/'allocations'/(stage+'.json'), frozen)
    print(stage, len(schedule), 'sealed requests')


def launch(stage):
    path = OUT/'allocations'/(stage+'.json')
    f = read(path)
    rel = path.relative_to(ROOT).as_posix()
    rev = subprocess.check_output(['git','log','-1','--format=%H','--',rel], text=True).strip()
    if not rev or json.loads(subprocess.check_output(['git','show',rev+':'+rel])) != f:
        raise ValueError('Allocation has no matching commit')
    for name, digest in f['hashes'].items():
        if sha((ROOT/name).read_bytes()) != digest:
            raise ValueError(f'Sealed input changed: {name}')
    if stage != 'calibration':
        cal = read(OUT/'actors/episodes/calibration.json')
        if cal['status'] != 'answered' or not cal['usage'] or 'def triple(' not in cal['answer']:
            raise ValueError('Calibration did not qualify')
    exe, info = model_session.client()
    if info != f['client']:
        raise ValueError('Unexpected native client')
    model_session.BASE = f['instructions']
    transport.OUT = OUT/'actors'
    transport.OUT.mkdir(exist_ok=True)
    total = 0
    with ThreadPoolExecutor(max_workers=f['wave']) as pool:
        for start in range(0,len(f['schedule']),f['wave']):
            if total >= f['token_stop']:
                break
            jobs = []
            for row in f['schedule'][start:start+f['wave']]:
                ident = row['id']
                raw = (OUT/'allocations'/stage/(ident+'.txt')).read_bytes()
                if len(raw) != row['bytes'] or sha(raw) != row['sha256']:
                    raise ValueError('Changed participant packet')
                jobs.append(pool.submit(transport.dispatch,exe,info,ident,raw.decode(),rev))
            results = [j.result() for j in jobs]
            total += sum(r['usage']['totalTokens'] for r in results if r.get('usage'))
            if sum(r['status']!='answered' or not r.get('usage') for r in results) >= 2:
                break


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=('prepare-calibration', *BUDGETS))
    stage = p.parse_args().stage
    if stage == 'prepare-calibration':
        allocation('calibration', [('calibration', {}, CAL)])
    else:
        launch(stage)

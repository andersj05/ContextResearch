"""Send sealed participant packets through the existing isolated native text transport."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from ..handoff_reuse import model_session
from ..repair_feasibility import live
from ..trace_repair.transport import CLIENT
from .common import OUT,ROOT,read,sha

BASE='Implement or repair the supplied Python module. Use only the supplied statement, starter and public tests. Return the complete module as the JSON answer string. Tools are disabled.'
CAL='A toy Python function def triple(n): return n + 3 should return triple the input. Return the corrected complete Python module in the JSON answer string.'


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=('calibration','editors','repairs'))
    stage=parser.parse_args().stage;repair=stage=='repairs'
    path=OUT/('repair-freeze.json' if repair else 'actor-freeze.json')
    relative=path.relative_to(ROOT).as_posix();f=read(path)
    commit=subprocess.check_output(['git','log','-1','--format=%H','--',relative],text=True).strip()
    if not commit or json.loads(subprocess.check_output(['git','show',f'{commit}:{relative}']))!=f:raise ValueError('Unfrozen allocation')
    for p,h in f['sha256'].items():
        if sha((ROOT/p).read_bytes())!=h:raise ValueError('Changed sealed file '+p)
    exe,info=model_session.client()
    if info!=CLIENT:raise ValueError('Native client does not match pinned executable')
    model_session.BASE=BASE;live.OUT=OUT/('repairs' if repair else 'actors');live.OUT.mkdir(exist_ok=True)
    if stage=='calibration':
        live.dispatch(exe,info,'calibration',CAL,commit);return
    cal=read(OUT/'actors/episodes/calibration.json')
    if cal.get('status')!='answered' or 'def triple(' not in cal['answer'] or not cal.get('usage'):
        raise ValueError('Calibration did not qualify')
    total=0 if repair else cal['usage']['totalTokens']
    rows=[r for r in f['schedule'] if r.get('route',True)]
    with ThreadPoolExecutor(max_workers=f['wave']) as pool:
        for i in range(0,len(rows),f['wave']):
            if total>=f['budget']:break
            futures=[]
            for r in rows[i:i+f['wave']]:
                key=r['id'] if repair else r['slug']
                packet=(OUT/('repair-packets' if repair else 'actor-packets')/(key+'.txt')).read_bytes()
                if len(packet)>f['cap'] or sha(packet)!=f['packets'][key]['sha256']:raise ValueError('Changed packet')
                futures.append(pool.submit(live.dispatch,exe,info,r['id'],packet.decode(),commit))
            results=[v.result() for v in futures]
            total+=sum(r['usage']['totalTokens'] for r in results if r.get('usage'))
            if sum(r.get('status')!='answered' or not r.get('usage') for r in results)>=2:break


if __name__=='__main__':main()

"""Send only the sealed, routed repair packets. Never execute an editor submission."""
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from ..handoff_reuse import model_session
from ..trace_repair.transport import CLIENT
from . import live
from .data import OUT, ROOT, read, sha


def main():
    retry=OUT/'retry'; path=retry/'freeze.json'; freeze=read(path)
    rel=path.relative_to(ROOT).as_posix()
    commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip()
    if not commit or json.loads(subprocess.check_output(['git','show',f'{commit}:{rel}']))!=freeze:
        raise ValueError('Retry allocation must match its committed freeze')
    for n,h in freeze['pinned_files'].items():
        if sha((ROOT/n).read_bytes())!=h: raise ValueError('Frozen dependency differs: '+n)
    exe,info=model_session.client()
    calibration=read(OUT/'episodes/calibration.json')
    if info!=CLIENT or calibration['status']!='answered' or not calibration['usage']:
        raise ValueError('Calibration or executable mismatch')
    model_session.BASE='Debug the supplied Python module using only the text provided. Return one complete corrected module in the JSON answer string.'
    live.OUT=retry
    rows=[r for r in freeze['schedule'] if r['route']]
    total=0
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i in range(0,len(rows),2):
            if total>=freeze['token_stop']: break
            jobs=[]
            for r in rows[i:i+2]:
                data=(retry/'packets'/(r['id']+'.txt')).read_bytes()
                if len(data)>18000 or sha(data)!=r['prompt_sha256']: raise ValueError('Packet mismatch')
                jobs.append(pool.submit(live.dispatch,exe,info,r['id'],data.decode(),commit))
            recs=[f.result() for f in jobs]
            total+=sum(r['usage']['totalTokens'] for r in recs if r.get('usage'))
            if sum(r['status']!='answered' or not r.get('usage') for r in recs)>=2: break


if __name__=='__main__': main()

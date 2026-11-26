"""Dispatch sealed text only. The authenticated process never executes an answer."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import subprocess
from time import monotonic

from ..handoff_reuse import model_session
from ..review_editors.live import now, receive_reply
from ..trace_repair.transport import CLIENT
from .data import OUT, ROOT, read, save, sha

CAL='A toy Python module contains def increment(x): return x - 1. The expected value for input 2 is 3. Return a complete corrected Python module in the JSON answer string.'


def dispatch(exe, info, ident, prompt, commit):
    folder=OUT/'episodes'; folder.mkdir(exist_ok=True)
    path=folder/(ident+'.json')
    if path.exists(): return read(path)
    start=monotonic()
    rec=dict(id=ident,status='admitted',client=info,effort='low',utc=now(),usage=None,
             prompt_sha256=sha(prompt.encode()),frozen_at=commit)
    with path.open('x',encoding='utf8') as f: json.dump(rec,f)
    try:
        with model_session.session(exe) as (server,thread,metadata):
            rec.update(thread=thread,model=metadata,setup_seconds=monotonic()-start)
            generation=monotonic()
            try:
                receive_reply(server,thread,prompt,rec)
            finally:
                rec['seconds']=monotonic()-generation
    except Exception as exc:
        rec.update(status='unavailable',error=f'{type(exc).__name__}: {exc}'[:220])
    rec.update(wall_seconds=monotonic()-start,finished_utc=now())
    tmp=path.with_suffix('.part');save(tmp,rec);tmp.replace(path)
    print(ident,rec['status'],bool(rec['usage']),round(rec['wall_seconds'],2),flush=True)
    return rec


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('calibration','editors'))
    args=parser.parse_args()
    path=OUT/'freeze.json'; freeze=read(path)
    rel=path.relative_to(ROOT).as_posix()
    commit=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip()
    if not commit or json.loads(subprocess.check_output(['git','show',f'{commit}:{rel}']))!=freeze:
        parser.error('Launch manifest is uncommitted or changed')
    for name,digest in freeze['pinned_files'].items():
        if sha((ROOT/name).read_bytes())!=digest: parser.error('Sealed input differs: '+name)
    exe,info=model_session.client()
    if info!=CLIENT: parser.error('Client revision mismatch')
    model_session.BASE='Debug the supplied Python module using only the text provided. Return one complete corrected module in the JSON answer string.'
    if args.stage=='calibration':
        dispatch(exe,info,'calibration',CAL,commit); return
    cal=read(OUT/'episodes/calibration.json')
    if cal['status']!='answered' or 'def increment(' not in cal['answer'] or not cal.get('usage'):
        parser.error('Toy transport calibration did not qualify')
    total=cal['usage']['totalTokens']; schedule=freeze['schedule']
    with ThreadPoolExecutor(max_workers=freeze['wave_size']) as pool:
        for start in range(0,len(schedule),freeze['wave_size']):
            if total>=freeze['token_stop']: break
            futures=[]
            for row in schedule[start:start+freeze['wave_size']]:
                data=(OUT/'packets'/(row['program']+'.txt')).read_bytes()
                if len(data)>freeze['packet_cap'] or sha(data)!=freeze['packets'][row['program']]['sha256']:
                    parser.error('Packet mismatch')
                futures.append(pool.submit(dispatch,exe,info,row['id'],data.decode(),commit))
            results=[f.result() for f in futures]
            total+=sum(r['usage']['totalTokens'] for r in results if r.get('usage'))
            if sum(r['status']!='answered' or not r.get('usage') for r in results)>=2: break


if __name__=='__main__': main()

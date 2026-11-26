"""Post-hoc replay of a second timestamp format on fixed patches. Zero editors."""
from concurrent.futures import ThreadPoolExecutor
import shutil
from time import monotonic
from .capture import OUT,WORK,read,save
from .broker import patch
from .navigation import Repository
from .restart import DEST
from ..trace_repair.runtime import run


def main():
    begin=monotonic(); task=read(OUT/'cases.json')['timestamp']; base=WORK/'trees'/task['before']
    checks={k:task['public'].replace("format='timestamp'",f"format='{k}'") for k in ('timestamp','timestamp_ms')}
    traces={k:run(task,base,'trace',check=q) for k,q in checks.items()}
    source={k:[f'{p}:{name}' for p,_,name,_ in t['frames']] for k,t in traces.items()}
    shared=sorted(set(source['timestamp']) & set(source['timestamp_ms']))
    rows=[]
    for row in read(DEST/'freeze.json')['blocks']['timestamp']:
        rec=read(DEST/'episodes'/(row['id']+'.json'))
        for i in range(len(rec['submissions'])): rows.append((row['id'],rec['submissions'][:i+1]))
    def apply(args):
        key,sub=args; ident=key+'-s'+str(len(sub)); root=WORK/'witnesses'/ident
        shutil.copytree(base,root,dirs_exist_ok=True);repo=Repository(root)
        for s in sub:
            ok,_=patch(repo,s['edits']);assert ok==s['applied']
        checks_run={k:run(task,root,'example',check=q) for k,q in checks.items()}
        return ident,dict(paths=sub[-1]['paths'],outcomes={k:r['status'] for k,r in checks_run.items()},
                          seconds={k:r['seconds'] for k,r in checks_run.items()})
    with ThreadPoolExecutor(3) as pool: results=dict(pool.map(apply,rows))
    save(DEST/'timestamp-audit.json',dict(stage='post-hoc offline fixed-patch diagnostic',checks=checks,incumbent_traces=traces,
                                          shared_frames=shared,patches=results,elapsed_seconds=monotonic()-begin))
    print(shared,[(k,v['outcomes']) for k,v in results.items()],flush=True)


if __name__=='__main__': main()

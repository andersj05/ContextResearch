"""Offline broker for source reads, patch application and public feedback."""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import shutil
from time import monotonic

from ..repair_check_pilot.actors import edit
from ..trace_repair.runtime import run
from .capture import OUT, WORK, read
from .navigation import Repository, bounded
from .wire import BRIDGE, digest, post, wait

RULES = '''Produce the patch you would submit for the review. You may search and read any available text file in the checkout. Source edits can target existing Python files or stubs, including tests. Use exact repository-relative paths. `lookups` is an ordered list of up to three operations per turn. `search` is case-insensitive literal text, with an optional path prefix; an empty query lists paths. `read` uses inclusive first and last line numbers, up to 140 lines. Use empty strings and zeros for unused fields. You have ten lookup slots in all. An initial repository lookup, if supplied, consumes one. Use `edits` only at submission. Each edit replaces an inclusive line range against the currently displayed version; to insert before N, use start=N,end=N-1. Preserve indentation, omit displayed line numbers. Set submit=true when ready and include all file edits together. If the public example still fails, you may submit one correction after seeing the result. Hidden checks will assess other inputs. You can finish early. No shell or Git history is available.'''


def exchange(folder,i,prompt):
    path=folder/f'request-{i}.json'
    post(path,dict(id=folder.name,prompt=prompt,sha256=digest(prompt.encode())))
    response=wait([folder/'error.json',folder/f'reply-{i}.json'],205)
    if response.name=='error.json': raise RuntimeError(read(response)['error'])
    return read(response)


def calibration():
    folder=BRIDGE/'calibration'
    p1='A toy Python module toy.py needs a repair. Request a read of lines 1 to 3 of toy.py, leave edits empty and submit false.'
    p2='toy.py\n1: def twice(x):\n2:     return x\nThe review asks to return twice x. Submit an edit to line 2 and leave lookups empty.'
    a=exchange(folder,1,p1); b=exchange(folder,2,p2)
    post(folder/'done.json',{})
    assert a['answer']['lookups'][0]['path']=='toy.py' and b['answer']['submit'] and 'return' in b['answer']['edits'][0]['text']
    assert a['usage']['totalTokens']<b['usage']['totalTokens']
    print('Two-turn toy search and edit verified.',flush=True)


def patch(repo,edits):
    groups=defaultdict(list)
    for item in edits: groups[item['path']].append(item)
    changes={}
    for path,items in groups.items():
        if path not in repo.files or not path.endswith(('.py','.pyi')):
            return False,'Unknown or non-editable path: '+path
        source=repo.files[path].read_text(encoding='utf8')
        updated,status=edit(source,items)
        if status not in ('kept','applied'): return False,f'{path}: {status}. No changes applied.'
        changes[path]=updated
    for path,updated in changes.items():
        repo.files[path].write_bytes(updated.encode())
        repo.cache.pop(path,None)
    return True,'Applied submitted edits.'


def effective(repo,base,paths):
    return sorted(p for p in paths if p in repo.files and repo.files[p].read_text(encoding='utf8')!=(base/p).read_text(encoding='utf8'))


def perform(row,task,freeze):
    key,arm=row['id'],row['arm']; folder=BRIDGE/key
    dest=OUT/'episodes'/(key+'.json')
    if dest.exists(): return
    wait([folder/'ready.json'],1800)
    start=monotonic()
    rec=dict(**row,utc=datetime.now(timezone.utc).isoformat(),actions=[],submissions=[],lookups=[],status='admitted')
    base=WORK/'trees'/task['before']; root=WORK/'actors'/key
    touched=set(); used=0; submissions=0
    try:
        shutil.copytree(base,root)
        repo=Repository(root)
        t=monotonic()
        public=run(task,root,'trace' if arm=='test' else 'example',check=task['public'],timeout=15)
        if public['status']!=task['public_failure']: raise ValueError('public control drift')
        source=''
        if arm!='ordinary':
            seeds=[task['anchor']] if arm=='function' else public['frames']
            snippet,paths=repo.neighbors(seeds)
            source='\nInitial repository lookup from '+('the reviewed function' if arm=='function' else 'calls reached by the failing example')+'\n'+snippet
            rec['lookups'].append(dict(op='seed',paths=sorted(set(paths)),query='',seeds=seeds,round=0)); used=1
        rec['starter_seconds']=monotonic()-t
        rec['starter_sha256']=digest(source.encode())
        path=task['path']; line=task['line']; anchor=task['anchor'][2]
        excerpt,_=repo.read(path,max(1,line-7),line+7)
        prompt=(RULES+'\n\nPull request: '+task['title']+'\nFiles changed so far:\n'+'\n'.join(task['diff'])+
                '\nReview at '+path+f' line {line} (enclosing function {anchor}):\n'+task['body']+
                '\nCurrent lines at the review:\n'+excerpt+'\nCommon failing example written from the review:\n'+task['public']+
                '\nCurrent result: '+public['status']+'\n'+public['detail']+source)
        for i in range(1,7):
            last=i==4 if not submissions else i-rec['submissions'][0]['round']>=2
            suffix=f'\nTurn {i}. {10-used} lookup slots remain. '+('Submit your patch in this turn.' if last else 'Choose lookups or submit with edits.')
            reply=exchange(folder,i,prompt+suffix); action=reply['answer']; rec['actions'].append(dict(round=i,**reply))
            if reply['usage']['totalTokens']>=45000 or monotonic()-start>=600:
                rec['status']='budget';break
            prompt=''
            if action['submit'] or last or action['edits']:
                before=monotonic(); ok,feedback=patch(repo,action['edits'])
                if ok: touched.update(e['path'] for e in action['edits'])
                probe=run(task,root,'example',check=task['public'],timeout=15)
                paths=effective(repo,base,touched)
                submissions+=1
                rec['submissions'].append(dict(round=i,applied=ok,feedback=feedback,paths=paths,public=probe,
                                               submitted_seconds=before-start,checked_seconds=monotonic()-start,edits=action['edits']))
                if (ok and probe['status']=='pass') or submissions==2 or i==6:
                    rec['status']='submitted';break
                prompt='First submission result: '+feedback+'\nPublic example: '+probe['status']+'\n'+probe['detail']+'\nOne correction is available. Current source includes accepted edits.'
                continue
            for lookup in action['lookups'][:min(3,10-used)]:
                op,p=lookup['op'],lookup['path']; before=monotonic()
                if op=='read': value,paths=repo.read(p,lookup['start'],lookup['end'])
                else: value,paths=repo.search(lookup['query'],p)
                value=bounded(value,6500)
                # For lists and search snippets, count only filenames actually delivered.
                shown=[s for s in dict.fromkeys(paths) if (s==p if op=='read' else any(l==s or l.startswith(s+':') for l in value.splitlines()))]
                rec['lookups'].append(dict(round=i,**lookup,paths=shown,seconds=monotonic()-before,observation_sha256=digest(value.encode())))
                prompt+=f'\n{op} result:\n{value}\n'; used+=1
            if not prompt: prompt='No lookup requested or no slots left. Submit your patch.'
        else: rec['status']='turn limit'
    except Exception as exc:
        rec.update(status='unavailable',error=f'{type(exc).__name__}: {exc}'[:220])
    rec['final_seconds']=monotonic()-start
    post(folder/'done.json',{})
    rec['transport']=read(wait([folder/'transport.json'],180))
    # Raw model narration and private state are never saved. Actions and controlled receipts suffice.
    rec['transport'].pop('turns',None)
    for item in rec['actions']: item.pop('answer',None)
    rec['freeze']=freeze
    post(dest,rec)
    print(key,rec['status'],len(rec['submissions']),round(rec['final_seconds'],1),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['calibration','editors']);stage=p.parse_args().stage
    if stage=='calibration': calibration();return
    from .freeze import verify, frozen_at, tree_digest
    f=verify(); cases=read(OUT/'cases.json'); pin=frozen_at()
    for case in cases.values():
        if tree_digest(WORK/'trees'/case['before'])!=case['trees']['before']:
            raise ValueError('Incumbent source differs from the freeze')
    def run_group(group):
        for row in group: perform(row,cases[row['case']],pin)
    with ThreadPoolExecutor(4) as pool: list(pool.map(run_group,f['blocks'].values()))


if __name__=='__main__': main()

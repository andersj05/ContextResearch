"""Native text-only sessions. This process never runs patches or checkout code."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from time import monotonic

from ..handoff_reuse import model_session
from ..review_editors.live import FIELDS, valid_usage
from ..trace_repair.transport import CLIENT, schema, INTEGER, STRING
from .capture import OUT, read
from .wire import BRIDGE, digest, post, wait

LOOK = schema({'op':{'type':'string','enum':['search','read']}, 'path':STRING,'query':STRING,'start':INTEGER,'end':INTEGER})
EDIT = schema({'path':STRING,'start':INTEGER,'end':INTEGER,'text':STRING})
FORMAT = schema({'lookups':{'type':'array','items':LOOK}, 'edits':{'type':'array','items':EDIT},'submit':{'type':'boolean'}})


def turn(server, thread, prompt, previous):
    params = dict(threadId=thread, input=[dict(type='text',text=prompt,text_elements=[])],
                  environments=[],runtimeWorkspaceRoots=[],model=model_session.MODEL,effort='low',summary='none',outputSchema=FORMAT)
    identity = server.rpc('turn/start',params)['turn']['id']
    pending,server.notifications=server.notifications,[]
    messages, usage, last = {}, None, None
    complete = False
    deadline = monotonic()+150
    while monotonic()<deadline:
        msg = pending.pop(0) if pending else server.receive(max(.01,deadline-monotonic()))
        event, p = msg.get('method',''),msg.get('params',{})
        if p.get('threadId',thread)!=thread: raise ValueError('unrelated thread')
        if p.get('turnId') in previous: continue
        if p.get('turnId') not in (None,identity): raise ValueError('unrelated turn')
        if event in ('error','model/rerouted'): raise ValueError('provider error or reroute')
        if event=='thread/tokenUsage/updated':
            totals = p.get('tokenUsage') or {}
            if valid_usage(totals.get('total')):
                usage = {k:totals['total'][k] for k in FIELDS}
            if valid_usage(totals.get('last')):
                last = {k:totals['last'][k] for k in FIELDS}
        if event in ('item/started','item/completed','turn/completed'):
            items = p['turn'].get('items',[]) if event=='turn/completed' else [p['item']]
            for item in items:
                if item['type'] not in ('reasoning','userMessage','agentMessage'):
                    raise ValueError('unexpected external action')
                if event!='item/started' and item['type']=='agentMessage' and item.get('phase')!='commentary':
                    messages[item['id']] = item['text']
        if event=='turn/completed':
            if p['turn']['id']!=identity or p['turn']['status']!='completed': raise ValueError('unsuccessful generation')
            complete = True
        if complete and usage:
            break
    if not complete or not usage or len(messages)!=1: raise ValueError('missing final answer or usage')
    previous.add(identity)
    return dict(turn=identity, usage=usage,last=last, answer=json.loads(next(iter(messages.values()))))


def editor(exe, row):
    key = row['id']; folder = BRIDGE/key
    if (folder/'transport.json').exists(): return
    ready = folder/'ready.json'
    post(ready, {'id':key})
    wait([folder/'request-1.json'],220)
    start = monotonic()
    meta = dict(id=key,client=CLIENT,utc=datetime.now(timezone.utc).isoformat(),status='starting',turns=[])
    try:
        with model_session.session(exe) as (server,thread,route):
            meta.update(thread=thread,route=route,setup_seconds=monotonic()-start)
            seen = set()
            for i in range(1,8):
                incoming = wait([folder/'done.json',folder/f'request-{i}.json'],100)
                if incoming.name=='done.json': break
                packet = read(incoming); prompt=packet['prompt']
                if packet['id']!=key or len(prompt.encode())>32_000 or digest(prompt.encode())!=packet['sha256']:
                    raise ValueError('public request integrity')
                called = monotonic()
                answer = turn(server,thread,prompt,seen)
                meta['turns'].append(dict(round=i,prompt_sha256=packet['sha256'],seconds=monotonic()-called,**answer))
                post(folder/f'reply-{i}.json',meta['turns'][-1])
            meta['status']='completed'
    except Exception as exc:
        meta.update(status='unavailable',error=f'{type(exc).__name__}: {exc}'[:170])
        post(folder/'error.json', {'status':meta['status'],'error':meta['error']})
    meta['seconds']=monotonic()-start
    post(folder/'transport.json',meta)
    print(key,meta['status'],len(meta['turns']),flush=True)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['calibration','editors']);stage=parser.parse_args().stage
    exe,client=model_session.client()
    if client!=CLIENT: raise ValueError('pinned executable differs')
    model_session.BASE = 'Work as the editor of the supplied historical Python checkout. Use only the text and named source operations provided by the study. Return the requested structured action.'
    if stage=='calibration':
        editor(exe,{'id':'calibration'})
        return
    from .freeze import verify
    groups=verify()['blocks']
    cal=read(BRIDGE/'calibration'/'transport.json')
    if cal['status']!='completed' or len(cal['turns'])!=2: raise ValueError('unqualified multi-turn transport')
    def group(rows):
        for row in rows: editor(exe,row)
    with ThreadPoolExecutor(4) as pool: list(pool.map(group,groups.values()))


if __name__=='__main__': main()

"""Same editor and exchange contract with one validated owner for the round field."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch as bind
from . import broker, dispatch
from .capture import OUT, PACKAGE, ROOT, WORK, read, save
from .freeze import frozen_at, tree_digest, verify
from .wire import digest, post
from ..handoff_reuse import model_session

DEST=OUT/'restart'
EXCHANGE=WORK/'exchange-restart'
ORIGINAL=broker.exchange
BASE='Work as the editor of the supplied historical Python checkout. Use only the text and named source operations provided by the study. Return the requested structured action.'


def action_reply(folder,i,prompt):
    reply=ORIGINAL(folder,i,prompt)
    if reply.pop('round')!=i: raise ValueError('wrong round in tool exchange')
    return reply


@contextmanager
def connected(work=WORK,out=DEST,bridge=EXCHANGE,exchange=action_reply):
    with ExitStack() as stack:
        for module,name,value in [(broker,'WORK',work),(broker,'OUT',out),(broker,'BRIDGE',bridge),
                                  (broker,'exchange',exchange),(dispatch,'BRIDGE',bridge)]:
            stack.enter_context(bind.object(module,name,value))
        yield


def toy(work):
    path='toy_review/__init__.py'; dest=work/'trees'/'toy-source'/path
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b'def twice(value):\n    return value\n')
    return dict(before='toy-source',package='toy_review',path=path,line=2,anchor=[path,1,'twice',2],
                title='Double numeric input',body='Please make twice return twice its input.',diff=[path],
                public='from toy_review import twice\nassert twice(4) == 8\n',public_failure='assertion failed')


def dry_run():
    with tempfile.TemporaryDirectory(dir=WORK) as name:
        work=Path(name); out=work/'out'; bridge=work/'exchange'; key='toy-scripted'; folder=bridge/key
        task=toy(work); path=task['path']; row=dict(id=key,case='toy',arm='ordinary',rep=1)
        post(folder/'ready.json',{});post(folder/'transport.json',{'turns':[],'status':'scripted'})
        def peer(f,i,prompt):
            if i==1: answer=dict(lookups=[dict(op='read',path=path,query='',start=1,end=2)],edits=[],submit=False)
            elif i==3: answer=dict(lookups=[dict(op='search',path='',query='twice',start=0,end=0)],edits=[],submit=False)
            else: answer=dict(lookups=[],edits=[dict(path=path,start=2,end=2,text='    return value * '+('3' if i==2 else '2'))],submit=True)
            post(f/f'reply-{i}.json',dict(round=i,answer=answer,usage={'totalTokens':100*i}))
            return action_reply(f,i,prompt)
        with connected(work,out,bridge,peer): broker.perform(row,task,'unrelated scripted test')
        receipt=read(out/'episodes'/(key+'.json'))
        assert receipt['status']=='submitted' and [s['public']['status'] for s in receipt['submissions']]==['assertion failed','pass']
        assert [a['op'] for a in receipt['lookups']]==['read','search']


CAL=dict(id='restart-calibration',case='toy',arm='function',rep=1)


def manifest():
    old=verify(); groups={k:[dict(r,id='r2-'+r['id']) for r in group] for k,group in old['blocks'].items()}
    cal=read(DEST/'episodes'/(CAL['id']+'.json'))
    assert cal['status']=='submitted' and cal['submissions'][-1]['public']['status']=='pass' and cal['transport']['status']=='completed'
    return dict(parent=frozen_at(),blocks=groups,code={p.name:digest(p.read_bytes().replace(b'\r\n',b'\n')) for p in [Path(__file__),PACKAGE/'RESTART.md']},
                calibration_sha256=digest((DEST/'episodes'/(CAL['id']+'.json')).read_bytes()))


def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['dry','cal-broker','cal-dispatch','freeze','broker','dispatch']);stage=p.parse_args().stage
    if stage=='dry': dry_run();return
    if stage=='freeze': save(DEST/'freeze.json',manifest());return
    if stage.startswith('cal-'): groups={'toy':[CAL]}; cases={'toy':toy(WORK)}; pin='restart calibration'
    else:
        f=manifest();path=DEST/'freeze.json'; rel=path.relative_to(ROOT).as_posix()
        pin=subprocess.check_output(['git','log','-1','--format=%H','--',rel],text=True).strip()
        if f!=read(path) or not pin or subprocess.check_output(['git','show',pin+':'+rel]).replace(b'\r\n',b'\n')!=path.read_bytes().replace(b'\r\n',b'\n'):
            raise ValueError('uncommitted restart freeze')
        groups=f['blocks'];cases=read(OUT/'cases.json')
    if stage.endswith('dispatch'):
        model_session.BASE=BASE; exe,client=model_session.client()
        if client!=dispatch.CLIENT: raise ValueError('client mismatch')
        def one(row): dispatch.editor(exe,row)
    else:
        if stage=='broker' and any(tree_digest(WORK/'trees'/c['before'])!=c['trees']['before'] for c in cases.values()):
            raise ValueError('incumbent differs')
        def one(row): broker.perform(row,cases[row['case']],pin)
    def group(rows):
        for row in rows: one(row)
    with connected(),ThreadPoolExecutor(4) as pool: list(pool.map(group,groups.values()))


if __name__=='__main__': main()

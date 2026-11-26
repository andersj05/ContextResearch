"""Seal case selection, source and grading controls before admission."""
from collections import Counter
import gzip
import json
from pathlib import Path
import subprocess

from .capture import OUT, PACKAGE, ROOT, WORK, read, save
from .cases import rows
from .wire import blocks, digest
from ..handoff_reuse import model_session
from ..repair_check_pilot import actors
from ..rollback_pilot.subscription import process
from ..trace_repair import runtime, worker
from ..trace_repair.transport import CLIENT

DISPOSITIONS = {
    1588024422:'complexity wording',1638639419:'optimization with equivalent intended outputs',
    1867166764:'documentation',1868360702:'source attribution',1868364865:'redundant postcondition for positive input',
    1868377567:'number formatting',1868386915:'example spelling',1868483105:'typo',1868491653:'style',1868507054:'type annotations',
    1872004168:'typo',1893345085:'documentation',1901068227:'documentation',1921086312:'test assertion style',
    2085289757:'documentation index',2248741649:'question about existing index conversion',2248785589:'named other API unchanged in next commit',
    2275726135:'historical test collection and naming only',2275843133:'test construction only',
    1442262636:'type annotation and docs; no runtime example of a changed input',1442639000:'equivalent collection construction',
    1445241426:'documentation',1445243629:'static typing question',1445243909:'static typing question',
    2029406755:'test variable names',2042575787:'docstring',2071285705:'comment',
    1584700295:'None already rejected',1881035331:'next revision still converts to float at the reviewed site',
    1881035771:'version documentation',1899271138:'parameter removal cleanup, no new executable expectation in comment',
    1903343592:'next revision changes only changelog',1903343642:'review agrees to keep the existing implementation',
}


def tree_digest(root):
    return digest('\n'.join(p.relative_to(root).as_posix()+' '+digest(p.read_bytes()) for p in sorted(root.rglob('*'))
                            if p.is_file() and p.name!='.complete').encode())


def deps():
    return sorted([*PACKAGE.glob('*.py'),PACKAGE/'PROTOCOL.md',PACKAGE/'LAUNCH.md',
                   OUT/'cases.json',OUT/'controls.json',OUT/'screen.json.gz',OUT/'calibration.json',
                   *[Path(m.__file__) for m in (model_session,actors,process,runtime,worker)]])


def paths():
    return {p.relative_to(ROOT).as_posix():digest(p.read_bytes().replace(b'\r\n',b'\n') if p.suffix in ('.py','.md','.json') else p.read_bytes()) for p in deps()}


def prepare():
    controls=read(WORK/'controls.json'); cases=rows()
    for key,row in cases.items():
        c=controls[key]; reference='reference' if 'reference' in row else 'hidden'
        assert c['before']['public']['status'] in ('assertion failed','exception') and c['after']['public']['status']=='pass'
        assert c['before'][reference]['status']!='pass' and c['after'][reference]['status']=='pass'
        row.update(anchor=c['anchor'],public_failure=c['before']['public']['status'],
                   archives={k:(WORK/'trees'/row[k]/'.complete').read_text() for k in ('before','after')},
                   trees={k:tree_digest(WORK/'trees'/row[k]) for k in ('before','after')})
        row.pop('hunk'); row.pop('state')
    selected={v['comment'] for v in cases.values()}; ledger=[]
    for r in read(WORK/'screen.json'):
        result={k:r[k] for k in ('repo','pr','comment','created','path','state')}
        if r['state']=='inspect':
            result.update(disposition='selected' if r['comment'] in selected else DISPOSITIONS[r['comment']],outside=r['outside'])
        ledger.append(result)
    assert len(ledger)==len({r['comment'] for r in ledger})
    save(OUT/'cases.json',cases);save(OUT/'controls.json',controls)
    (OUT/'screen.json.gz').write_bytes(gzip.compress(json.dumps(ledger,separators=(',',':')).encode(),mtime=0))
    from .wire import BRIDGE
    calibration=read(BRIDGE/'calibration'/'transport.json')
    assert calibration['status']=='completed' and len(calibration['turns'])==2
    save(OUT/'calibration.json',calibration)
    save(OUT/'freeze.json',dict(blocks=blocks(cases),client=CLIENT,sha256=paths(),screen=dict(Counter(r['state'] for r in ledger))))


def frozen_at():
    return subprocess.check_output(['git','log','-1','--format=%H','--',(OUT/'freeze.json').relative_to(ROOT).as_posix()],text=True).strip()


def verify():
    pin=frozen_at(); f=read(OUT/'freeze.json')
    if not pin or json.loads(subprocess.check_output(['git','show',pin+':'+(OUT/'freeze.json').relative_to(ROOT).as_posix()]))!=f:
        raise ValueError('No matching committed freeze')
    for rel,sha in f['sha256'].items():
        p=ROOT/rel; data=p.read_bytes()
        if p.suffix in ('.py','.md','.json'): data=data.replace(b'\r\n',b'\n')
        if digest(data)!=sha: raise ValueError('Frozen file differs: '+rel)
    return f


if __name__=='__main__': prepare()

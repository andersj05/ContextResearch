"""Use the compatibility referee after false import rejections were found before final feedback."""
import argparse
import json
import subprocess
import sys
import tempfile
from time import perf_counter
from . import analysis, controls, design, persistent
from .common import OUT, PACKAGE, WORK, literal, read, save, sealed, sha


def observations(case, source, probe_ids=None, refresh=False):
    probes=[p for p in case['probes'] if probe_ids is None or p['id'] in probe_ids]
    worker=PACKAGE/'worker_compat.py'
    sig=sha(literal([sha(worker.read_bytes()),sha((PACKAGE/'worker.py').read_bytes()),case['adapter'],probes]).encode())
    path=WORK/'cache'/case['slug']/sig/(sha(source.encode())+'.json')
    if path.exists() and not refresh:
        return read(path)
    start=perf_counter()
    try:
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            proc=subprocess.run([sys.executable,'-I','-B',str(worker)],cwd=tmp,capture_output=True,timeout=35,
                input=literal(dict(source=source,adapter=case['adapter'],probes=probes)).encode())
        result=json.loads(proc.stdout) if not proc.returncode else dict(error='worker exit '+str(proc.returncode))
    except (subprocess.TimeoutExpired,json.JSONDecodeError) as exc:
        result=dict(error=type(exc).__name__)
    result['seconds']=perf_counter()-start
    if 'observed' in result:
        result['values']=dict(zip((p['id'] for p in probes),result.pop('observed'),strict=True))
    save(path,result)
    return result


def setup():
    design.observations=analysis.observations=controls.observations=observations
    design.FILES=design.FILES+[PACKAGE/'worker_compat.py',PACKAGE/'amended.py',PACKAGE/'AMENDMENT.md']


def check():
    refs=read(OUT/'references.json.gz')
    for slug,c in design.cases().items():
        for kind in ('starter','reference'):
            for _ in range(2):
                assert observations(c,c[kind],refresh=True)['values']==refs[slug][kind]
    def audit_memory(path,data):
        sealed(OUT/'amended-memory-audit.json',data)
    design.sealed=audit_memory
    try:
        design.memory()
    finally:
        design.sealed=sealed
    a,b=read(OUT/'memories.json'),read(OUT/'amended-memory-audit.json')
    print('Changed selected acquisition input/source:',{s:[a[s]['id'],b[s]['id'],a[s]['source'],b[s]['source']]
          for s in a if a[s]['id']!=b[s]['id'] or a[s]['source']!=b[s]['source']})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('check','assess-first','assess-pooled','final','control','control-select','persistent','grade'))
    a=p.parse_args().action
    setup()
    if a=='check':
        check()
    elif a.startswith('assess'):
        design.transition(['first'] if a=='assess-first' else ['first','extension'])
    elif a=='control-select':
        controls.main()
    elif a=='persistent':
        persistent.prepare()
    elif a=='grade':
        rs={'natural':analysis.rollup(analysis.analyze('final')),'cost':analysis.timing()}
        if (OUT/'allocations/control.json').exists():
            rs['control']=analysis.rollup(analysis.analyze('control'))
        save(OUT/'results.json',rs)
        if (OUT/'allocations/persistent.json').exists():
            persistent.analyze()
    else:
        design.final(a)

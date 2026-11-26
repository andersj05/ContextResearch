"""Secondary cross-check against the contributor's own tests on separate trees."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import shutil
from time import monotonic
from zipfile import ZipFile

from ..trace_repair.runtime import run
from .broker import patch
from .capture import OUT, WORK, read, save
from .navigation import Repository
from .restart import DEST
from .wire import digest

WHEEL='simplejson-3.19.3-cp312-cp312-win_amd64.whl'
WHEEL_SHA='1e662336db50ad665777e6548b5076329a94a0c3d4a0472971c588b3ef27de3a'

NODES={
    'permutations':('tests/test_more.py',['DistinctPermutationsTests']),
    'prime':('tests/test_recipes.py',['PrimeFunctionTests::test_is_prime_pseudoprimes','PrimeFunctionTests::test_primes']),
    'timestamp':('tests/test_deserialization.py',['TestFieldDeserialization::test_invalid_datetime_deserialization','TestFieldDeserialization::test_timestamp_field_deserialization']),
    'lock-markers':('tests/test_markers.py',['TestMarker::test_extras_and_dependency_groups','TestMarker::test_extras_and_dependency_groups_disallowed']),
}


def grade(case,task,which,rec=None):
    source=WORK/'trees'/task['before']; root=WORK/'upstream'/which
    shutil.copytree(source,root,dirs_exist_ok=True)
    if case=='timestamp':
        wheel=WORK/'wheels'/WHEEL
        if digest(wheel.read_bytes())!=WHEEL_SHA: raise ValueError('historical test dependency differs')
        # Add only the wheel's pure Python package to this private judge tree.
        with ZipFile(wheel) as archive:
            for member in archive.namelist():
                if member.startswith('simplejson/') and member.endswith('.py') and '..' not in member.split('/'):
                    target=root/member;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(archive.read(member))
    if rec:
        repo=Repository(root)
        for s in rec['submissions']:
            ok,_=patch(repo,s['edits']); assert ok==s['applied']
    path,nodes=NODES[case]
    shutil.copyfile(WORK/'trees'/task['after']/path,root/path)
    result=run(task,root,'test',scope=[path+'::'+node for node in nodes],timeout=45)
    return dict(status=dict(Counter(result['cases'].values())),cases=result['cases'],rc=result['rc'],
                detail=result['detail'][-900:] if not result['cases'] else '',seconds=result['seconds'])


def main():
    start=monotonic();cases=read(OUT/'cases.json');results={}
    # Distinct root names for each case and both controls.
    def control(arg):
        case,side=arg; row=cases[case]; tag=case+'-'+side
        task=dict(row)
        if side=='human': task['before']=task['after']
        return tag,grade(case,task,tag)
    with ThreadPoolExecutor(3) as pool:
        controls=dict(pool.map(control,[(c,s) for c in cases for s in ('incumbent','human')]))
        jobs=[]
        for c,group in read(DEST/'freeze.json')['blocks'].items():
            if not controls[c+'-human']['cases'] or controls[c+'-human']['rc']!=0: continue
            for r in group:
                rec=read(DEST/'episodes'/(r['id']+'.json'))
                if rec['submissions']: jobs.append((c,r,rec))
        def one(args):
            c,r,rec=args;return r['id'],grade(c,cases[c],r['id'],rec)
        results=dict(pool.map(one,jobs))
    save(DEST/'upstream.json',dict(controls=controls,final=results,seconds=monotonic()-start,
                                  dependency=dict(wheel=WHEEL,sha256=WHEEL_SHA,scope='Marshmallow private judge trees only, pure Python files')))
    print({k:(v['status'],v['detail'][-160:]) for k,v in controls.items()},flush=True)


if __name__=='__main__': main()

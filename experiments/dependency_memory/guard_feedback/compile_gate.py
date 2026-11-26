"""Replay a parse-and-apply gate on raw final answers before replacing a working proposal."""
from collections import Counter
from time import perf_counter
import warnings
from .common import ARMS,OUT,cases,read,save
from .design import source_of
from .referee import get_answer


def replay():
    cs=cases()
    results={}
    for which in ('final','control'):
        rows=read(OUT/(which+'-grades.json.gz'))
        out={}
        for arm in ARMS:
            details=[]
            passes=errors=0
            before=perf_counter()
            for r in rows:
                if not r['first']:
                    continue
                c=cs[r['slug']]
                base,_=source_of(r['stage'],r['id'],c)
                src,kind=get_answer(r['id']+'-'+arm,base,c['starter'])
                reason=None
                if src is None:
                    reason=kind
                else:
                    try:
                        with warnings.catch_warnings():
                            warnings.simplefilter('ignore')
                            compile(src,'<candidate>','exec')
                    except (SyntaxError,ValueError,TypeError) as exc:
                        reason=type(exc).__name__+': '+str(exc)[:150]
                new=r[arm] if reason is None else r['first']
                assert new is not None
                passes+=new['private_pass']
                errors+=new['private_errors']
                if reason is not None:
                    details.append(dict(id=r['id'],why=reason,literal_NUL=src is not None and chr(0) in src))
            out[arm]=dict(rejected=details,with_gate_passes=passes,with_gate_errors=errors,
                          without_gate_passes=sum(bool(r.get(arm) and r[arm]['private_pass']) for r in rows),
                          wall_seconds=round(perf_counter()-before,5))
        results[which]=out
    save(OUT/'compile-gate.json',results)
    print({w:{a:(len(r['rejected']),r['with_gate_passes']) for a,r in t.items()} for w,t in results.items()})


if __name__=='__main__':
    replay()

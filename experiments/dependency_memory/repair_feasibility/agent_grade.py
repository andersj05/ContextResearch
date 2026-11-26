"""Shadow-grade a natural first patch offline. An unknown is never scored as a known bad patch."""
from collections import Counter
import re

from .benchmark import grade, original_results
from .data import OUT, read, save, sources
from .mutations import match
from .probe import Probes, disposition
from .runtime import checked_tree, compile_program


def all_grade(results):
    if 'fail' in results: return 'fail'
    if results and all(x=='pass' for x in results): return 'pass'
    return 'unknown'


def evaluate(case, source, answer):
    submitted=answer.strip()
    fenced=re.fullmatch(r'```(?:python)?\s*\n(.*?)\n```',submitted,re.DOTALL)
    if fenced: submitted=fenced.group(1)
    try:
        tree=checked_tree(source); candidate=checked_tree(submitted)
        functions=[n.name for n in candidate.body if hasattr(n,'name')]
        if case['program'] not in functions: raise SyntaxError('entry function missing')
        program=compile_program(candidate)
    except SyntaxError as exc:
        return dict(status='invalid',detail=str(exc),public='fail',private='fail',veto='inconclusive')
    except (ValueError,TypeError) as exc:
        return dict(status='unsupported',detail=str(exc),public='unknown',private='unknown',veto='inconclusive')
    public=grade(program,case['program'],case['public'])
    private=grade(program,case['program'],case['private'])
    comparison=match(tree,candidate)
    veto='inconclusive'
    if comparison['kind']=='predicate' and comparison['scope']!='unsupported':
        ordinary=original_results(compile_program(tree),case['program'],case['public'])
        probes=Probes(tree,case['program'],case['public'],ordinary)
        veto=disposition(probes.inspect(comparison['line']),comparison['scope'])
    if veto!='inconclusive' and all_grade(public)!='fail':
        raise AssertionError('A certificate did not reproduce on the submitted patch')
    return dict(status='graded',edit=comparison,public=all_grade(public),private=all_grade(private),
                public_cases=public,private_cases=private,veto=veto)


def main():
    files=sources(); frame=read(OUT/'intake.json')
    cases={r['program']:r for r in frame['rows']}
    schedule=read(OUT/'freeze.json')['schedule']; results=[]
    for row in schedule:
        path=OUT/'episodes'/(row['id']+'.json')
        rec=read(path) if path.exists() else {'status':'unassigned after stop'}
        if rec['status']=='answered':
            name=row['program']
            result=evaluate(cases[name],files[f'python_programs/{name}.py'],rec['answer'])
        else:
            result=dict(status=rec['status'],public='unknown',private='unknown',veto='inconclusive')
        results.append(dict(row,**result,elapsed=rec.get('wall_seconds'),generation=rec.get('seconds'),
                            usage=rec.get('usage')))
    triggers=sorted({r['program'] for r in results if r['veto'] not in ('coverage','inconclusive')})
    save(OUT/'agent-grades.json',dict(assignments=results,trigger_programs=triggers,follow_up=len(triggers)>=2))
    print(Counter((r['status'],r['public'],r['private'],r['veto']) for r in results), triggers)


if __name__=='__main__': main()

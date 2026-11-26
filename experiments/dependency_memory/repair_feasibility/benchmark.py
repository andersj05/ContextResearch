"""Time complete fail-fast searches; validate every veto with an uninstrumented mutant."""
import ast
from collections import Counter
import platform
from statistics import median
from time import perf_counter

from .data import OUT, read, save, sources
from .mutations import proposals, replaced, scope
from .probe import Probes, disposition
from .runtime import checked_tree, compile_program, execute, sites

POLICIES=('ordinary','coverage','forcing','scoped')
REPEATS=8


def original_results(program,function,public):
    return {e['id']:execute(program,function,e) for e in public}


def search(source, case, policy):
    start=perf_counter()
    name,public=case['program'],case['public']
    tree=checked_tree(source)
    outcomes=original_results(compile_program(tree),name,public)
    common=perf_counter()-start
    probes=Probes(tree,name,public,outcomes) if policy!='ordinary' else None
    attempted=[]; checks=0; winner=None
    for line,branch in sites(tree).items():
        # Coverage is free to consult after the traced baseline. Only probe a site we reach in the search.
        report=None
        if probes:
            report=probes.inspect(line,'coverage')
            if not report['coverage'] and policy in ('forcing','scoped'):
                report=probes.inspect(line,'forcing')
                if policy=='scoped' and not report['forcing']:
                    report=probes.inspect(line,'scoped')
        for index, expr in enumerate(proposals(branch.test)):
            klass=scope(branch.test,expr)
            if report and klass!='unsupported' and disposition(report,klass)!='inconclusive':
                continue
            ident=f'{line}.{index}'
            attempted.append(ident)
            program=compile_program(replaced(tree,line,expr))
            for e in public:
                checks+=1
                if execute(program,name,e)['outcome']!='pass':
                    break
            else:
                winner=ident; break
        if winner: break
    return dict(attempted=attempted, winner=winner, original_runs=len(public),
                probe_runs=probes.calls if probes else 0, candidate_runs=checks,
                seconds=perf_counter()-start, common_seconds=common)


def grade(program,function,examples):
    return [execute(program,function,e)['outcome'] for e in examples]


def audit(source, case):
    tree=checked_tree(source)
    name,public=case['program'],case['public']
    probes=Probes(tree,name,public,original_results(compile_program(tree),name,public))
    checks={}; reports={}
    for line,node in sites(tree).items():
        report=probes.inspect(line)
        reports[str(line)]=dict(report, predicate=ast.unparse(node.test))
        for index,expr in enumerate(proposals(node.test)):
            program=compile_program(replaced(tree,line,expr))
            pub=grade(program,name,public)
            priv=grade(program,name,case['private'])
            klass=scope(node.test,expr)
            veto=disposition(report,klass) if klass!='unsupported' else 'inconclusive'
            checks[f'{line}.{index}']=dict(edit=ast.unparse(expr),scope=klass,veto=veto,
                                           public=pub,private=priv)
            if veto!='inconclusive' and 'fail' not in pub:
                raise AssertionError(f'Independent grade failed to verify {name}/{line}.{index}')
    return dict(sites=reports, candidates=checks, fully_traced=len(probes.records)==len(public))


def main():
    frame=read(OUT/'intake.json')
    files=sources(); cases=[r for r in frame['rows'] if r['reason']=='eligible']
    audits={}; runs={r['program']:{p:[] for p in POLICIES} for r in cases}
    for r in cases:
        name=r['program']
        audits[name]=audit(files[f'python_programs/{name}.py'],r)
    # Each order and its reverse are represented twice within one program.
    for repeat in range(REPEATS):
        for i,r in enumerate(cases):
            name=r['program']; source=files[f'python_programs/{name}.py']
            order=list(POLICIES if repeat<4 else reversed(POLICIES))
            k=(repeat+i)%4
            for policy in order[k:]+order[:k]:
                result=search(source,r,policy)
                runs[name][policy].append(result)
    summary={}
    for name,rows in runs.items():
        summary[name]={}
        for policy,trials in rows.items():
            first=trials[0]; base=rows['ordinary'][0]
            if any((t['attempted'],t['winner'])!=(first['attempted'],base['winner']) for t in trials):
                raise ValueError('Winner or search order differs')
            qualified=audits[name]['candidates'].get(first['winner'])
            summary[name][policy]=dict(attempts=len(first['attempted']),winner=first['winner'],
                private_all=all(x=='pass' for x in qualified['private']) if qualified else None,
                executions=sum(first[k] for k in ('original_runs','probe_runs','candidate_runs')),
                median_seconds=median(t['seconds'] for t in trials))
    save(OUT/'audit.json.gz',audits); save(OUT/'timings.json.gz',runs)
    save(OUT/'search.json',dict(runtime=platform.python_version(),repeats=REPEATS,programs=summary))
    for p in POLICIES:
        print(p,sum(s[p]['attempts'] for s in summary.values()),
              round(sum(s[p]['median_seconds'] for s in summary.values()),4))
    print('full grid',Counter(c['veto'] for a in audits.values() for c in a['candidates'].values()))


if __name__=='__main__': main()

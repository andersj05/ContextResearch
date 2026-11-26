"""Check whether replacing literal LCS equality changes the original branch-study conclusions."""
from contextlib import ExitStack
from unittest.mock import patch
from . import benchmark,intake,probe,runtime
from .data import OUT,read,save,sources
from .oracles import LCS,valid_string


def main():
    files=sources(); raw=runtime.execute
    def property_run(program,function,example,recorder=None):
        result=raw(program,function,example,recorder)
        if function==LCS and 'returned' in result['detail']:
            result['outcome']='pass' if valid_string(example['args'],result['detail']['returned']) else 'fail'
        return result
    old_case=next(c for c in read(OUT/'intake.json')['rows'] if c['program']==LCS)
    old=read(OUT/'audit.json.gz')[LCS]
    with ExitStack() as stack:
        for module in (benchmark,intake,probe): stack.enter_context(patch.object(module,'execute',property_run))
        case=intake.screen(files,LCS)
        new=benchmark.audit(files['python_programs/'+LCS+'.py'],case)
        runs={p:benchmark.search(files['python_programs/'+LCS+'.py'],case,p) for p in benchmark.POLICIES}
    cases={k:{'old':[e['id'] for e in old_case[k]],'new':[e['id'] for e in case[k]]} for k in ('public','private')}
    if any(v['old']!=v['new'] for v in cases.values()): raise ValueError('Cohort change requires a fresh accounting')
    if old['candidates'].keys()!=new['candidates'].keys():raise ValueError('Candidate order differs')
    diffs={k:[c for c in new['candidates'] if new['candidates'][c][k]!=old['candidates'][c][k]]
           for k in ('public','private','veto')}
    result=dict(example_ids=cases,original_eligibility=old_case['reason'],corrected_eligibility=case['reason'],
                changed_candidate_grades=diffs,candidates=len(new['candidates']),
                new_winners={p:v['winner'] for p,v in runs.items()},
                new_attempts={p:len(v['attempted']) for p,v in runs.items()})
    save(OUT/'semantic-search.json',result);print(result)


if __name__=='__main__':main()

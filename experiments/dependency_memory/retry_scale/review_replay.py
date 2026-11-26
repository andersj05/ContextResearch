"""Reuse the frozen selector across separately launched real-review cohorts on identical inputs."""
from collections import Counter
from .common import OUT, read, save, sha, ROOT
from .next_check import choose_tests, uniform_probability


def main():
    prior=OUT.parent/'review_transfer_2026-11-24'
    later=OUT.parent/'review_examples_2026-11-25'
    files=[prior/'formatting-editors.json',prior/'grid.json',prior/'formatting-freeze.json',later/'editors.json',later/'freeze.json']
    old,grid,first,now,second=map(read,files)
    results={}
    for case,full in now.items():
        train=old[case];data=grid[case]
        assert [r[0] for r in data['cells']['historical']]==full['inputs']['primary']
        reference=full['runs'][full['labels']['next']]
        assert [r[1] for r in data['cells']['historical']]==reference['outputs']['primary']
        tests=list(range(len(full['inputs']['primary'])))
        assert len(tests)==48
        n_public=reference['public_assertions']
        assert n_public>0
        previous=[];proposals=[]
        for r in first['schedule']:
            if r['case']!=case or r['id'] not in train['labels']:continue
            digest=train['labels'][r['id']]
            if train['runs'][digest]['passed_public']:
                previous.append((digest,set(data['runs'][digest]['historical']['failed_indices'])))
        for r in second['schedule']:
            if r['case']!=case or r['id'] not in full['labels']:continue
            digest=full['labels'][r['id']]
            g=full['runs'][digest]
            if g['public_status']=='pass' and g['public_assertions']==n_public:
                mis=g['mismatch_indices']
                proposals.append(dict(id=r['id'],arm=r['arm'],source=digest,primary=mis['primary'],
                    wider=bool(mis['primary'] or mis['extension']),expert=1 in mis['examples']))
        seen_first={s for s,_ in previous}
        source_ever={v for k,v in train['labels'].items() if k not in ('start','next')}
        assert seen_first<=source_ever
        results[case]={}
        for name in ('all','new_distinct_source','decision_only'):
            train_rows=previous
            validation=proposals
            if name=='new_distinct_source':
                train_rows=list(dict(previous).items())
                validation=list({r['source']:r for r in proposals if r['source'] not in source_ever}.values())
            if name=='decision_only':
                validation=[r for r in proposals if r['arm']=='decision']
            history=[failed for _,failed in train_rows]
            out=dict(train=len(history),train_failing=sum(map(bool,history)),n=len(validation),
                     wider_fail=sum(r['wider'] for r in validation),detectable=sum(bool(r['primary']) for r in validation),
                     expert=sum(r['expert'] for r in validation),expert_only_positive=sum(r['expert'] and not r['wider'] for r in validation),budgets={})
            for k in (1,3):
                best=choose_tests(tests,history,k)
                source=tests[:k]
                pairs=[]
                for r in validation:
                    catch=bool(set(best)&set(r['primary']))
                    base=bool(set(source)&set(r['primary']))
                    pairs.append(dict(id=r['id'],history=catch,source=base,
                                      uniform=float(uniform_probability(len(tests),len(r['primary']),k))))
                out['budgets'][str(k)]=dict(chosen=best,source=source,history_caught=sum(p['history'] for p in pairs),
                    source_caught=sum(p['source'] for p in pairs),uniform=sum(p['uniform'] for p in pairs),
                    history_only=sum(p['history'] and not p['source'] for p in pairs),
                    source_only=sum(p['source'] and not p['history'] for p in pairs),paired=pairs)
            results[case][name]=out
    save(OUT/'review-replay.json',dict(inputs={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in files},results=results))
    for case,scopes in results.items():
        for scope,v in scopes.items():
            print(case,scope,{k:v[k] for k in ('train','train_failing','n','wider_fail','detectable','expert')},
                  [(k,b['chosen'],b['source_caught'],b['history_caught'],round(b['uniform'],2)) for k,b in v['budgets'].items()])


if __name__=='__main__':
    main()

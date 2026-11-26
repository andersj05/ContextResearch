"""Exploratory replay of one incumbent-passing guard on real reviews after receiving a repair."""
import json
from .common import OUT, read, save
from .next_check import uniform_probability


def distance(a,b):
    return sum(json.dumps(x,sort_keys=True)!=json.dumps(y,sort_keys=True) for x,y in zip(a,b,strict=True))


def main():
    f=read(OUT/'witness-freeze.json')
    first=read(OUT.parent/'review_examples_2026-11-25/editors.json')
    grades=read(OUT/'witness-results.json')['grades']
    rows=[]
    for s in f['schedule']:
        c=f['candidates'][s['proposal']]
        if c['group']!='review':continue
        case=first[c['task']];old=case['runs'][case['labels'][s['proposal']]]['mismatch_indices']
        after=grades[s['id']]['mismatches'];bad0=set(old['primary']);bad1=set(after['primary'])
        public=case['inputs']['primary']
        eligible=[i for i in range(len(public)) if i not in bad0]
        # No source, current patch outcomes or wider-grid results enter selection.
        nearest=min(eligible,key=lambda i:(distance(public[c['selected']],public[i]),i))
        first_pass=eligible[0]
        regressions=sum(len(set(after[g])-set(old[g])) for g in ('primary','extension'))
        rows.append(dict(id=s['id'],task=c['task'],arm=s['arm'],example_passes=c['selected'] not in bad1,
            incumbent_passing_pool=len(eligible),new_failures=regressions,new_in_pool=len(bad1-bad0),
            first_guard=first_pass,nearest_guard=nearest,first_flags=first_pass in bad1,nearest_flags=nearest in bad1,
            uniform_expected=len(bad1-bad0)/len(eligible)))
    summary={}
    for name,cells in [('all',rows),('selected_example_passes',[r for r in rows if r['example_passes']])]:
        summary[name]=dict(candidates=len(cells),with_new_failures=sum(r['new_failures']>0 for r in cells),
            first=sum(r['first_flags'] for r in cells),nearest=sum(r['nearest_flags'] for r in cells),
            detectable_with_any_pool_guard=sum(r['new_in_pool']>0 for r in cells),
            uniform={str(k):float(sum(uniform_probability(r['incumbent_passing_pool'],r['new_in_pool'],k)
                                       for r in cells)) for k in (1,3,5)})
    save(OUT/'passing-guard.json',dict(status='exploratory after viewing aggregate regressions',summary=summary,rows=rows))
    print(summary,[(v['task'],v['arm'],v['nearest_flags'],v['nearest_guard']) for v in rows])


if __name__=='__main__':
    main()

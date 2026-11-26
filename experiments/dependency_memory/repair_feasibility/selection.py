"""Estimate what reordering two real first proposals could buy, relative to a public-failure retry."""
import argparse
from collections import Counter, defaultdict
import itertools
import json
from pathlib import Path

from .data import OUT, read, save, sha


def score_pair(pair):
    if len(pair)!=2:
        raise ValueError('Each pair must contain two submissions from the same case and policy')
    for row in pair:
        if any(type(row.get(k)) is not bool for k in ('public','correct')):
            raise ValueError('Both grades must be known Booleans')
        if row['correct'] and not row['public']:
            raise ValueError('The target must include passing the public check')
    count=sum(r['correct'] for r in pair)
    ordinary=count/2
    retry=sum(a['correct'] if a['public'] else b['correct'] for a,b in (pair,pair[::-1]))/2
    generations=1+sum(not x['public'] for x in pair)/2
    perfect=int(count>0)
    silent_mixed=count==1 and all(r['public'] for r in pair)
    if perfect-retry!=int(silent_mixed)/2:
        raise AssertionError('Exact selection identity failed')
    return dict(correct_submissions=count,one=ordinary,public_retry=retry,perfect=perfect,
                public_retry_generations=generations,hidden_mixed=silent_mixed)


def aggregate(pairs):
    measured=[score_pair(pair) for pair in pairs]
    counts=Counter(m['correct_submissions'] for m in measured)
    n=len(measured)
    return dict(complete_pairs=n,zero=counts[0],one_correct=counts[1],two_correct=counts[2],
                hidden_mixed=sum(m['hidden_mixed'] for m in measured),
                **{key:sum(m[key] for m in measured) for key in ('one','public_retry','perfect','public_retry_generations')})


def grouped(rows):
    groups=defaultdict(list)
    for row in rows: groups[row['case'],row['arm']].append(row)
    pairs=[]; complete=[]
    for (case,arm),group in sorted(groups.items()):
        group.sort(key=lambda r:r['repeat'])
        if len(group)%2: raise ValueError('Unexpected odd allocation')
        for a,b in zip(group[::2],group[1::2]):
            data=dict(case=case,arm=arm,submissions=[a,b])
            if all(type(r['correct']) is bool and type(r['public']) is bool for r in (a,b)):
                data['score']=score_pair([a,b]);complete.append([a,b])
            pairs.append(data)
    return dict(pairs=pairs,assigned=len(rows),incomplete=len(pairs)-len(complete),**aggregate(complete))


def row(ident,case,arm,repeat,public,wider):
    return dict(id=ident,case=case,arm=arm,repeat=repeat,public=public,
                correct=False if public is False else wider if public is True else None)


def cohorts():
    base=OUT.parent
    example_path=base/'review_examples_2026-11-25'/'summary.json'
    search_path=base/'review_search_2026-11-26'/'restart'/'summary.json'
    new_path=OUT/'agent-grades.json'
    histories=[]
    for r in read(example_path)['records']:
        s=r['scores']
        histories.append(row(r['id'],r['case'],r['arm'],r['block'],s['public'],s['joint']))
    reviews=[]
    for r in read(search_path)['rows']:
        present=r['first_checked'] and r['status']=='submitted'
        reviews.append(row(r['id'],r['case'],r['arm'],r['rep'],r['public_first'] if present else None,
                           r['wide_first'] if present else None))
    current=[]
    grade={'pass':True,'fail':False,'unknown':None}
    for r in read(new_path)['assignments']:
        current.append(row(r['id'],r['program'],'ordinary',r['repeat'],grade[r['public']],grade[r['private']]))
    return dict(source_sha256={p.relative_to(base).as_posix():sha(p.read_bytes()) for p in (example_path,search_path,new_path)},
                cohorts={name:grouped(rows) for name,rows in [('challenges',current),('historical_search',reviews),('review_examples',histories)]})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pairs',type=Path,help='JSON array of pairs of {public: bool, correct: bool}')
    args=parser.parse_args()
    if args.pairs:
        print(json.dumps(aggregate(read(args.pairs)),indent=2)); return
    # All public/target combinations compatible with correct => public, for both orders.
    states=[{'public':p,'correct':c} for p,c in ((False,False),(True,False),(True,True))]
    for pair in itertools.product(states,repeat=2): score_pair(list(pair))
    result=cohorts();save(OUT/'selection.json',result)
    for name,data in result['cohorts'].items(): print(name,{k:v for k,v in data.items() if k!='pairs'})


if __name__=='__main__': main()

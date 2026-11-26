"""Enumerate how much fixture order and arbitrary training ties mattered in the two reviews."""
from collections import Counter
from itertools import product
from .common import OUT,read,save


def main():
    train_dir=OUT.parent/'review_transfer_2026-11-24'
    eval_dir=OUT.parent/'review_examples_2026-11-25'
    train=read(train_dir/'formatting-editors.json')
    matrix=read(train_dir/'grid.json')
    test=read(eval_dir/'editors.json')
    replay=read(OUT/'review-replay.json')['results']
    out={};all_scores=[]
    for case,entry in test.items():
        x=train[case]
        older=[set(matrix[case]['runs'][h]['historical']['failed_indices']) for key,h in x['labels'].items()
               if key not in ('next','start') and x['runs'][h]['passed_public']]
        newer=[set(entry['runs'][entry['labels'][row['id']]]['mismatch_indices']['primary'])
               for row in replay[case]['all']['budgets']['1']['paired']]
        old=[sum(i in failures for failures in older) for i in range(48)]
        scores=[sum(i in failures for failures in newer) for i in range(48)]
        ties=[i for i,k in enumerate(old) if k==max(old)]
        assert ties[0]==replay[case]['all']['budgets']['1']['chosen'][0]
        out[case]=dict(training_ties=ties,selected=ties[0],training_best=max(old),
                       later_at_ties=[scores[i] for i in ties],later_range=[min(scores),max(scores)],
                       perfect_choices=scores.count(max(scores)),all_scores=scores)
        all_scores.append(scores)
    joint=Counter(sum(pair) for pair in product(*all_scores))
    chosen=sum(r['all']['budgets']['1']['history_caught'] for r in replay.values())
    result=dict(by_review=out,total_possible=sum(joint.values()),at_least_selected=sum(n for k,n in joint.items() if k>=chosen),
                maximum=max(joint),pair_counts=dict(sorted(joint.items())))
    save(OUT/'choice-sensitivity.json',result)
    print([(k,len(v['training_ties']),sorted(set(v['later_at_ties'])),v['perfect_choices']) for k,v in out.items()],
          'uniform pairs reaching selected score',result['at_least_selected'],'of',result['total_possible'])


if __name__=='__main__':
    main()

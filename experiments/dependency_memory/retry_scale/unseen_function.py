"""Cold-start sensitivity: can tolerance inferred from other exercises accept a new function's outputs?"""
from collections import Counter,defaultdict
from .common import OUT,rank,save
from .track_analysis import flatten


def main():
    rows=[r for r in flatten() if r['verdict'] in ('pass','fail','error')]
    train=defaultdict(lambda:defaultdict(lambda:defaultdict(set)))
    held=[]
    for r in rows:
        if int(rank('method-split',r['slug']+'/'+r['method']),16)%3==0:
            held.append(r)
        else:
            key=(r['original'][0],r['op'])
            train[key][r['slug']][r['verdict']].add(r['method'])
    scores=Counter()
    for r in held:
        evidence=train[r['original'][0],r['op']]
        others=[group for slug,group in evidence.items() if slug!=r['slug']]
        allowed=(sum(len(group['pass']) for group in others)>=2 and
                 not any(group['error'] or group['fail'] for group in others))
        accepted=r['literal'] or allowed
        scores[('accept_' if accepted else 'reject_')+('pass' if r['verdict']=='pass' else 'failure')]+=1
    save(OUT/'unseen-function.json',dict(status='exploratory',n=len(held),counts=scores,
        features=['typed return kind','transformation'],same_task_training=False))
    print(dict(scores))


if __name__=='__main__':
    main()

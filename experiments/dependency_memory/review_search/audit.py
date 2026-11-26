"""Audit the committed receipts, optionally restoring public source and rerunning grades."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
from .capture import OUT, WORK, archive, read
from .evaluation import classify, score, summaries
from .freeze import tree_digest, verify
from .necessity import production
from .restart import DEST


def audit():
    parent=verify(); tasks=read(OUT/'cases.json'); summary=read(DEST/'summary.json'); grades=read(DEST/'grades.json')
    schedule=[r for group in read(DEST/'freeze.json')['blocks'].values() for r in group]
    rows=[classify(r,tasks[r['case']],read(DEST/'episodes'/(r['id']+'.json')),grades[r['id']]) for r in schedule]
    assert rows==summary['rows'] and summaries(rows)==summary['arms']
    assert len({(r['case'],r['arm'],r['rep']) for r in rows})==24
    first=read(OUT/'first-launch-accounting.json');assert len(first)==24 and all(r['status']=='unavailable' for r in first)
    old_threads={r['thread'] for r in first}; current={read(DEST/'episodes'/(r['id']+'.json'))['transport']['thread'] for r in rows}
    assert len(current)==24 and current.isdisjoint(old_threads)
    primary=json.loads(gzip.decompress((OUT/'screen.json.gz').read_bytes()));follow=json.loads(gzip.decompress((OUT/'necessity-screen.json.gz').read_bytes()))
    assert Counter(r['state'] for r in primary)==parent['screen']
    assert {r['comment'] for r in primary if r.get('disposition')=='selected'}=={r['comment'] for r in tasks.values()}
    assert len(follow)==300 and not any(production(p) for r in follow for p in r.get('outside',[]))
    c=read(DEST/'collision.json');groups={}
    for o in c['observations']:
        assert o['incumbent_check']['status']==o['human_check']['status']=='pass'
        groups.setdefault((o['helper_type'],o['helper_hex']),Counter())[o['should_accept']]+=1
    assert sum(max(count.values()) for count in groups.values())==c['best_correct']==2
    assert all(p['correct']==2 for p in c['deterministic_policies'])
    print('Verified 24 fresh assignments, 24 earlier interruptions, 819 screening rows and the two indistinguishable input pairs.')
    return tasks,schedule,grades


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--restore',action='store_true',help='Download the eight pinned public source archives if absent')
    p.add_argument('--regrade',action='store_true',help='Run public and held-out Python checks on clean copies of all actual submissions')
    opts=p.parse_args();tasks,schedule,grades=audit()
    if opts.restore or opts.regrade:
        for task in tasks.values():
            for rev in ('before','after'):
                if opts.restore: archive(task['repo'],task[rev])
                root=WORK/'trees'/task[rev]
                if tree_digest(root)!=task['trees'][rev]: raise ValueError('Source tree is absent or differs: '+task[rev])
    if opts.regrade:
        with ThreadPoolExecutor(3) as pool: results=list(pool.map(lambda r:score(r,tasks[r['case']]),schedule))
        for key,observed,_ in results:
            assert len(observed)==len(grades[key])
            for a,b in zip(observed,grades[key]):
                assert a['applied']==b['applied']
                for outcome in (k for k in a if k!='applied'):
                    assert (a[outcome]['status'],a[outcome]['assertions'])==(b[outcome]['status'],b[outcome]['assertions'])
        print('Reproduced public and hidden verdicts on all',sum(len(g) for g in grades.values()),'submissions.')


if __name__=='__main__': main()

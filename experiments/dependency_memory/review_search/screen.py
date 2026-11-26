"""Resolve contemporaneous, direct-child review handoffs in the fixed frame."""
import argparse
from concurrent.futures import ThreadPoolExecutor

from .capture import REPOS, WORK, compare, detail, read, save


def framed():
    for repo in REPOS:
        for path in sorted(WORK.glob(repo.split('/')[1]+'-frame-*.json')):
            for c in read(path):
                yield repo, c


def eligible_comment(c):
    return ('2024' <= c['created_at'] < '2026' and c['user']['type'] != 'Bot'
            and c['path'].endswith('.py') and c.get('side', 'RIGHT') == 'RIGHT')


def candidates(fetch=False):
    rows, base_pairs = [], set()
    for repo, c in framed():
        slug, number = repo.split('/')[1], int(c['pull_request_url'].split('/')[-1])
        row = {'repo': repo, 'pr': number, 'comment': c['id'], 'created': c['created_at'], 'path': c['path']}
        rows.append(row)
        if not eligible_comment(c):
            row['state'] = 'date, non-Python, bot or parent side'
            continue
        pr = read(WORK / slug / f'{number}.json')
        if not pr['merged'] or pr['owner'] == c['user']['login']:
            row['state'] = 'unmerged or self-review'
            continue
        revisions = pr['commits']
        review = next((r for r in pr['reviews'] if r['id'] == c['pull_request_review_id']), {})
        cutoff = review.get('submitted_at')
        i = next((i for i,x in enumerate(revisions) if x['sha'] == c['original_commit_id']), -1)
        if (i < 0 or i+1 >= len(revisions) or pr['commit_count'] != len(revisions) or not cutoff
                or c['updated_at'] > cutoff or review['commit_id'] != c['original_commit_id']):
            row['state'] = 'unavailable, edited later or no next revision'
            continue
        inc, nxt = revisions[i:i+2]
        if (len(revisions[0]['parents']) != 1 or any(x['parents'] != [y['sha']] for y,x in zip(revisions[:i+1],revisions[1:i+2]))
                or not inc['date'] <= cutoff < nxt['date']):
            row['state'] = 'changed base or timestamp order'
            continue
        base = revisions[0]['parents'][0]
        row.update(state='inspect', base=base, before=inc['sha'], after=nxt['sha'], cutoff=cutoff,
                   title=pr['title'], body=c['body'], hunk=c['diff_hunk'], line=c.get('original_line'), url=c['html_url'])
        base_pairs.update([(repo,base,inc['sha']), (repo,inc['sha'],nxt['sha'])])
    if fetch:
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(lambda x: compare(*x), sorted(base_pairs)))
    for row in rows:
        if row['state'] != 'inspect':
            continue
        folder = WORK / row['repo'].split('/')[1]
        b,i,n = [row[k] for k in ('base','before','after')]
        a,z = [read(folder / f'{p}-{q}.json') for p,q in [(b,i),(i,n)]]
        if (a['base'],z['base']) != (b,i) or max(len(a['files']),len(z['files'])) >= 300:
            row['state'] = 'incomplete comparison'
            continue
        row['diff'] = [f['filename'] for f in a['files']]
        row['next'] = [f['filename'] for f in z['files']]
        row['outside'] = [f['filename'] for f in z['files'] if f['filename'] not in row['diff'] and f['status']=='modified']
    save(WORK/'screen.json',rows)


def main():
    p = argparse.ArgumentParser(); p.add_argument('stage', choices=['metadata','evaluate']); mode=p.parse_args().stage
    if mode == 'metadata':
        jobs = sorted({(r,int(c['pull_request_url'].split('/')[-1])) for r,c in framed() if eligible_comment(c)})
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(lambda x: detail(*x), jobs))
        print('PRs',len(jobs),flush=True)
    candidates(fetch=True)


if __name__ == '__main__':
    main()

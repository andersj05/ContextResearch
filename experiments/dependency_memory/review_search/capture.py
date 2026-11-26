"""Snapshot public GitHub review metadata and fetch immutable source archives."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
from urllib.request import urlopen

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]
OUT = PACKAGE.parent / 'results' / 'review_search_2026-11-26'
WORK = ROOT / 'build' / 'review-search'
REPOS = ('more-itertools/more-itertools', 'pypa/packaging', 'marshmallow-code/marshmallow')


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def read(path):
    return json.loads(path.read_bytes())


def api(route):
    return json.loads(subprocess.check_output(['gh', 'api', route]))


def frame(repo, page):
    slug = repo.split('/')[1]
    dest = WORK / f'{slug}-frame-{page}.json'
    if not dest.exists():
        route = f'repos/{repo}/pulls/comments?sort=created&direction=asc&since=2024-01-01T00:00:00Z&per_page=100&page={page}'
        save(dest, api(route))
    print(repo, page, len(read(dest)), flush=True)


def detail(repo, number):
    dest = WORK / repo.split('/')[1] / f'{number}.json'
    if dest.exists():
        return
    prefix = f'repos/{repo}/pulls/{number}'
    pr = api(prefix)
    if not pr['merged']:
        save(dest, {'merged': False})
        return
    commits = api(prefix+'/commits?per_page=100')
    save(dest, {'merged': True, 'owner': pr['user']['login'], 'title': pr['title'], 'commit_count': pr['commits'],
                'commits': [{'sha': c['sha'], 'parents': [p['sha'] for p in c['parents']],
                             'date': c['commit']['committer']['date'], 'title': c['commit']['message'].splitlines()[0]} for c in commits],
                'reviews': [{k: r.get(k) for k in ('id','submitted_at','state','commit_id')} for r in api(prefix+'/reviews?per_page=100')]})


def compare(repo, before, after):
    dest = WORK / repo.split('/')[1] / f'{before}-{after}.json'
    if not dest.exists():
        response = api(f'repos/{repo}/compare/{before}...{after}')
        save(dest, {'base': response['merge_base_commit']['sha'], 'files': response['files']})


def archive(repo, sha):
    dest = WORK / 'trees' / sha
    if (dest / '.complete').exists():
        return
    url = f'https://codeload.github.com/{repo}/tar.gz/{sha}'
    with urlopen(url, timeout=90) as stream:
        data = stream.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
        for member in tar:
            rel = Path(*Path(member.name).parts[1:])
            if not member.isfile() or not rel.parts or rel.is_absolute() or '..' in rel.parts:
                continue
            target = dest / rel
            if not target.resolve().is_relative_to(dest.resolve()):
                raise ValueError('archive member outside checkout')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(tar.extractfile(member).read())
    (dest / '.complete').write_text(hashlib.sha256(data).hexdigest(), encoding='ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['frame','detail','compare','archive'])
    parser.add_argument('args', nargs='*')
    opts = parser.parse_args()
    if opts.operation == 'frame':
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda repo: frame(repo, int(opts.args[0])), REPOS))
    elif opts.operation == 'detail':
        with ThreadPoolExecutor(3) as pool:
            list(pool.map(lambda n: detail(opts.args[0], int(n)), opts.args[1:]))
    else:
        {'archive': archive, 'compare': compare}[opts.operation](*opts.args)


if __name__ == '__main__':
    main()

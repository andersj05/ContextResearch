"""Recruit a distinct challenge frame with an existing outside production edit."""
from concurrent.futures import ThreadPoolExecutor
from . import capture, screen

REPOS = ('pallets/click','python-attrs/attrs','pytest-dev/pytest')
WORK = capture.WORK/'necessity'


def production(path):
    parts = path.lower().split('/')
    return (path.endswith('.py') and not any(part in {'test','tests','testing','docs','doc','examples','scripts'} for part in parts)
            and not parts[-1].startswith(('test_','conftest')) and not parts[-1].endswith('_test.py'))


def capture_frame():
    # Isolate these API caches and the frame from the original recruitment.
    capture.WORK = screen.WORK = WORK
    screen.REPOS = REPOS
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda r: capture.frame(r,1),REPOS))
        jobs=sorted({(r,int(c['pull_request_url'].split('/')[-1])) for r,c in screen.framed() if screen.eligible_comment(c)})
        list(pool.map(lambda arg:capture.detail(*arg),jobs))
    screen.candidates(fetch=True)
    rows=capture.read(WORK/'screen.json')
    possible=[r for r in rows if r['state']=='inspect' and any(production(p) for p in r['outside'])]
    print('comments',len(rows),'verified handoffs',sum(r['state']=='inspect' for r in rows),'outside production candidates',len(possible))
    for r in sorted(possible,key=lambda x:x['created']):
        print(r['repo'],r['pr'],r['comment'],r['body'].replace('\n',' ')[:270],r['outside'])


if __name__=='__main__': capture_frame()

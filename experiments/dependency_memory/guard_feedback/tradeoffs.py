"""Describe which old successes and failures a controller exchanges on held-out inputs."""
from fractions import Fraction
from .common import OUT,read,save


def main():
    refs=read(OUT/'references.json.gz')
    result={}
    for stage in ('final','control'):
        groups={}
        for r in read(OUT/(stage+'-grades.json.gz')):
            if not r['first'] or r['accept']['counts']==r['accept']['preservation']:
                continue
            ref=refs[r['slug']]
            private=set(ref['splits']['private']+ref['splits']['challenge'])
            old=set(ref['historical_errors'])&private
            new=set(r['first']['bad'])&private
            lost=sorted(new-old)
            gained=sorted(old-new)
            k=r['slug']+'/'+r['first']['behavior_sha256']
            if k not in groups:
                groups[k]=dict(slug=r['slug'],ids=[],panel_lost=r['lost'],panel_gained=r['gained'],
                               heldout_lost=lost,heldout_gained=gained,
                               heldout_break_even=str(Fraction(len(gained),len(lost))) if lost else None)
            groups[k]['ids'].append(r['id'])
        result[stage]=groups
    save(OUT/'policy-trades.json',result)
    print({s:len(v) for s,v in result.items()})


if __name__=='__main__':
    main()

"""Count successes gained and incumbent successes lost on the same 144 dated review inputs."""
from .common import OUT,read,save


def main():
    freeze=read(OUT/'witness-freeze.json')
    final=read(OUT/'witness-results.json')['grades']
    prior=read(OUT.parent/'review_examples_2026-11-25/editors.json')
    rows=[]
    for item in freeze['schedule']:
        key=item['proposal'];base=freeze['candidates'][key]
        if base['group']!='review':continue
        case=prior[base['task']]
        before=case['runs'][case['labels'][key]]['mismatch_indices']
        after=final[item['id']]['mismatches']
        def indices(m):return {(g,i) for g in ('primary','extension') for i in m[g]}
        old,new=indices(before),indices(after)
        rows.append(dict(id=item['id'],case=base['task'],arm=item['arm'],before=len(old),after=len(new),
                         repaired=len(old-new),introduced=len(new-old),witness_fixed=('primary',base['selected']) not in new))
    save(OUT/'witness-changes.json',rows)
    print([(r['case'],r['arm'],r['before'],r['after'],r['repaired'],r['introduced']) for r in rows])


if __name__=='__main__':
    main()

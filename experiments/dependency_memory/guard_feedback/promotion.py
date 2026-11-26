"""Exploratory replay of promotion after a final edit, using only visible pass/fail state."""
from .common import ARMS,OUT,read,save


def replay(stage):
    grades=read(OUT/(stage+'-grades.json.gz'))
    refs=read(OUT/'references.json.gz')
    mem=read(OUT/'memories.json')
    out={}
    for arm in ARMS:
        group={}
        for rule in ('always','keep_first','weak_count','strict_count','no_new_loss','clean_only'):
            picks=[]
            for r in grades:
                if not r['first']:
                    continue
                slug=r['slug']
                ref=refs[slug]
                m=mem[slug]['id']
                visible=set(ref['splits']['panel'])|{m}
                first=r['first']
                final=r.get(arm)
                if final is None:
                    # No new source to promote. Score a missing submission as failure in the always-return policy.
                    final=dict(private_pass=False,private_errors=len(ref['splits']['private']+ref['splits']['challenge']),
                               bad=list(ref['reference']),memory_pass=False,source_sha256=None)
                a=visible&set(first['bad'])
                b=visible&set(final['bad'])
                memory_preserved=m not in b or m in a
                choose={'always':True,'keep_first':False,'weak_count':memory_preserved and len(b)<=len(a),
                        'strict_count':memory_preserved and len(b)<len(a),'no_new_loss':not (b-a),
                        'clean_only':not b}[rule]
                pick=final if choose else first
                picks.append(dict(id=r['id'],choose_final=choose,source_changed=final.get('source_sha256')!=first['source_sha256'],
                                  private_pass=pick['private_pass'],private_errors=pick['private_errors'],
                                  raw_private_pass=final['private_pass'],raw_private_errors=final['private_errors'],
                                  newly_failing_visible=sorted(b-a),newly_fixed_visible=sorted(a-b)))
            group[rule]=dict(rows=picks,n=len(picks),passes=sum(x['private_pass'] for x in picks),
                             private_errors=sum(x['private_errors'] for x in picks),
                             changed_edits_blocked=sum(not x['choose_final'] and x['source_changed'] for x in picks),
                             better_than_raw=sum(x['private_errors']<x['raw_private_errors'] for x in picks),
                             worse_than_raw=sum(x['private_errors']>x['raw_private_errors'] for x in picks))
        out[arm]=group
    return out


if __name__=='__main__':
    result={s:replay(s) for s in ('final','control') if (OUT/(s+'-grades.json.gz')).exists()}
    save(OUT/'promotion.json.gz',result)
    for group,arms in result.items():
        print(group,{a:{k:(v['passes'],v['private_errors']) for k,v in rules.items()} for a,rules in arms.items()})

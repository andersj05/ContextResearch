"""Verify sealed trial identities, partitioning, observed outcomes, aggregate scores and costs."""
from collections import Counter
import json
from .common import ARMS, OUT, ROOT, cases, read, sha


def verify():
    refs,cs,mem=read(OUT/'references.json.gz'),cases(),read(OUT/'memories.json')
    grade=read(OUT/'results.json')
    allocations={}
    sessions=set()
    tokens=0
    for f in sorted((OUT/'allocations').glob('*.json')):
        stage=read(f)
        for name,digest in stage['hashes'].items():
            assert sha((ROOT/name).read_bytes())==digest,name
        for row in stage['schedule']:
            ident=row['id']
            assert ident not in allocations
            allocations[ident]=row
            raw=(OUT/'allocations'/f.stem/(ident+'.txt')).read_bytes()
            assert sha(raw)==row['sha256'] and len(raw)==row['bytes']
            ep=OUT/'actors/episodes'/(ident+'.json')
            if ep.exists():
                rec=read(ep)
                assert rec['prompt_sha256']==sha(raw) and rec['id']==ident
                if rec.get('model'):
                    assert rec['model']['prior_turns']==rec['model']['active_mcp']==rec['model']['project_instructions']==0
                    assert rec['thread'] not in sessions
                    sessions.add(rec['thread'])
                if rec.get('usage'):
                    tokens+=rec['usage']['totalTokens']
    assert grade['cost']['all']['tokens']['totalTokens']==tokens
    nprobe=0
    for slug,c in cs.items():
        p={x['id']:x for x in c['probes']}
        s=refs[slug]['splits']
        all_ids=[k for group in s.values() for k in group]
        assert len(all_ids)==len(set(all_ids))==len(p)
        assert set(all_ids)==set(p)==set(refs[slug]['reference'])
        assert len({json.dumps(x['args'],sort_keys=True) for x in p.values()})==len(p)
        assert mem[slug]['id'] in s['training']
        assert mem[slug]['actual']!=mem[slug]['expected']
        challenge={p[k]['family'] for k in s['challenge']}
        assert len(challenge)==1 and not challenge.intersection(p[k]['family'] for k in s['training']+s['panel']+s['private'])
        nprobe+=len(p)
    npaired=0
    for stage,name in [('final','natural'),('control','control')]:
        if not (OUT/(stage+'-grades.json.gz')).exists():
            continue
        recompute=Counter()
        for row in read(OUT/(stage+'-grades.json.gz')):
            s=refs[row['slug']]['splits']
            private=set(s['private']+s['challenge'])
            seen=set(s['panel'])|{mem[row['slug']]['id']}
            for arm in ARMS:
                final=row.get(arm)
                if final is None:
                    continue
                bad=set(final['bad'])
                assert final['private_errors']==len(bad&private)
                assert final['private_pass']==private.isdisjoint(bad)
                assert final['joint_pass']==(private|seen).isdisjoint(bad)
                recompute[arm]+=int(final['private_pass'])
                if row['observed_regression']:
                    assert set(row['lost'])<=set(s['panel'])
            if row.get('first'):
                key=row['id']
                a=allocations[key+'-change-counts']
                b=allocations[key+'-changed-inputs']
                assert (a['sha256']!=b['sha256'])==row['observed_regression']
                npaired+=1
        assert all(grade[name]['groups']['all'][arm]['private_pass']==recompute[arm] for arm in ARMS)
    smoke=read(OUT/'smoke-timing.json')
    single=read(OUT/'one-check.json.gz')['final']
    replay={(row['id']+'-'+arm):row for arm,group in single.items() for row in group['rows']}
    assert len(replay)==smoke['calls']==len(smoke['rows'])
    assert len({x['final'] for x in smoke['rows']})==len(replay)
    for item in smoke['rows']:
        expected=replay[item['final']]
        assert (item['input'],item['blocked'])==(expected['selected'],expected['blocked'])
    imports=read(OUT/'import-check.json.gz')
    assert {x['id'] for x in imports['rows']}==set(replay)
    assert imports['load_failed']==sum(not x['module_loaded'] for x in imports['rows'])
    assert imports['load_and_smoke_disagreed']==sum((not x['module_loaded'])!=replay[x['id']]['blocked'] for x in imports['rows'])
    return dict(reviews=len(cs),distinct_inputs=nprobe,allocated=len(allocations),observed_threads=len(sessions),
                paired_proposals_including_controls=npaired,tokens=tokens)


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))

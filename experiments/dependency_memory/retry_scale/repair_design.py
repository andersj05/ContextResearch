"""Seal paired one-turn retry decisions on identical first patches before any retry opens."""
from collections import Counter, defaultdict
from .actor_grade import grade
from .common import OUT, PACKAGE, ROOT, WORK, rank, read, save, sha
from .track_analysis import contract

CAP=30000


def alternative(slug, score, task):
    if score.get('official_public') is not True or score.get('heldout') is not True or score.get('literal_public') is not False:
        return False
    refs={r['method']:r for r in read(WORK/'track'/slug/'observations.json.gz')['methods']}
    for name in task['public']:
        item=score['methods'][name]
        if item.get('literal') is None:
            return False
        if item['literal']:
            continue
        if slug not in ('dominoes','pythagorean-triplet'):
            return False
        before=refs[name]['record']
        try:
            label,_=contract(dict(slug=slug,op='candidate',value=item['actual'],arguments=before['arguments'],original=before['returned']))
        except (ValueError,TypeError,KeyError,AssertionError,IndexError):
            return False
        if label!='permitted':
            return False
    return True


def balanced(items, key):
    groups=defaultdict(list)
    for x in sorted(items,key=lambda a:rank(key,a['id'])):
        groups[x['slug']].append(x)
    return [a for k in range(max((len(v) for v in groups.values()),default=0))
            for slug in sorted(groups,key=lambda s:rank(key+'-task',s))
            for a in groups[slug][k:k+1]]


def feedback(score, public):
    failing=[f"{n}\n{score['methods'][n].get('detail','Test failed.')}" for n in public if score.get('methods',{}).get(n,{}).get('status') in ('fail','error')]
    if score['official_public'] is False:
        return 'The public test suite rejected the module.\n'+'\n'.join(failing or ['The submitted module could not be loaded.'])
    mismatches=[f"{n}\nActual typed return: {score['methods'][n]['actual']}\nReference typed return: {score['methods'][n]['ref']}"
                for n in public if score['methods'][n].get('literal') is False]
    return 'The public reference-output check rejected these observed differences.\n'+'\n'.join(mismatches)


def main():
    edits=read(OUT/'actor-freeze.json')
    scores=read(OUT/'editors-grades.json.gz')
    tasks={r['slug']:r for r in edits['frame']}
    groups=defaultdict(list)
    seen=set()
    for row in sorted(edits['schedule'],key=lambda r:rank('repair-proposal',r['id'])):
        slug,ident=row['slug'],row['id']
        score=scores[ident]
        if any(score.get(k) is None for k in ('official_public','heldout','literal_public')):
            continue
        source=read(OUT/'actors/episodes'/(ident+'.json'))['answer']
        digest=sha(source.strip().encode())
        if (slug,digest) in seen:
            continue
        seen.add((slug,digest))
        if alternative(slug,score,tasks[slug]):
            kind='confirmed alternative'
        elif score['official_public'] and not score['literal_public']:
            kind='other disagreement'
        elif not score['official_public']:
            kind='public failure'
        elif not score['heldout']:
            kind='private-only failure'
        else:
            kind='all checks pass'
        groups[kind].append(dict(id=ident,slug=slug,source=source,score=score,kind=kind,origin='fresh'))
    if not groups['confirmed alternative']:
        wrappers={'dominoes': '\n\n_original = can_chain\ndef can_chain(stones):\n    chain = _original(stones)\n    return chain[1:] + chain[:1] if chain else chain\n',
                  'pythagorean-triplet':'\n\n_original = triplets_with_sum\ndef triplets_with_sum(number):\n    return list(reversed(_original(number)))\n'}
        for slug,wrapper in wrappers.items():
            src=read(WORK/'track'/slug/'spec.json')['reference']+wrapper
            score=grade(slug,src,tasks[slug]['public'])
            if alternative(slug,score,tasks[slug]):
                groups['constructed alternative'].append(dict(id='control-'+slug,slug=slug,source=src,score=score,
                    kind='constructed alternative',origin='constructed'))
    order=['confirmed alternative','other disagreement','constructed alternative','public failure','private-only failure','all checks pass']
    selected=[]
    for kind in order:
        selected+=balanced(groups[kind],'retry-pick')
    schedule=[];packets={};starting={};exclusions=[]
    for item in selected:
        if len(starting)==24:
            break
        slug,score,ident=item['slug'],item['score'],item['id']
        pkt=(OUT/'actor-packets'/(slug+'.txt')).read_text(encoding='utf8')
        packet=(pkt+'\nThe previous submission follows.\n'+item['source']+'\n\n'+feedback(score,tasks[slug]['public'])+
                '\nRepair the submission as needed. Follow the task statement. Return the complete module.\n').encode()
        if len(packet)>CAP:
            exclusions.append(dict(id=ident,reason='paired packet too large'))
            continue
        starting[ident]=dict(slug=slug,kind=item['kind'],origin=item['origin'],source_sha=sha(item['source'].strip().encode()),
            official_public=score['official_public'],literal_public=score['literal_public'],heldout=score['heldout'])
        if item['origin']=='constructed':
            save(OUT/'repair-controls'/(ident+'.json'),dict(source=item['source'],grade=score))
        for gate,grade_key in (('literal','literal_public'),('upstream','official_public')):
            key=ident+'-'+gate
            route=score[grade_key] is False
            schedule.append(dict(id=key,slug=slug,proposal=ident,gate=gate,route=route))
            if route:
                path=OUT/'repair-packets'/(key+'.txt');path.parent.mkdir(exist_ok=True)
                path.write_bytes(packet)
                packets[key]=dict(sha256=sha(packet),bytes=len(packet))
    schedule.sort(key=lambda r:rank('repair-dispatch',r['id']))
    files=[PACKAGE/n for n in ('repair_design.py','actor_grade.py','fresh.py','LAUNCH.md','PROTOCOL.md','track_analysis.py')]
    files.extend([OUT/'actor-freeze.json',OUT/'editors-grades.json.gz'])
    freeze=dict(starting=starting,schedule=schedule,packets=packets,exclusions=exclusions,
        eligible_unique={k:len(v) for k,v in groups.items()},wave=4,cap=CAP,budget=400000,
        sha256={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in files})
    save(OUT/'repair-freeze.json',freeze)
    print('Paired',len(starting),'turns',len(packets),'selected',Counter(r['kind'] for r in starting.values()),'eligible',freeze['eligible_unique'])


if __name__=='__main__':
    main()

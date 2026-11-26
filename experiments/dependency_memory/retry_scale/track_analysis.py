"""Score frozen acceptance rules and audit selected accepted outputs against the task text."""
from collections import Counter, defaultdict, deque

from .actors import REPRESENTATION
from .common import OUT, rank, read, save


def flatten():
    rows = []
    for exercise in read(OUT / 'track-observations.json.gz'):
        for method in exercise.get('methods', []):
            for op, change in method.get('mutants', {}).items():
                record = method['record']
                rows.append(dict(slug=exercise['slug'], method=method['method'], op=op,
                                 function=record['function'], call=record['call'], output=change['output'],
                                 arguments=record['arguments'], original=record['returned'],
                                 value=change['value'], literal=change['literal_equal'], verdict=change['upstream']))
    return rows


def evaluate(rows, unit):
    train = defaultdict(lambda: defaultdict(set))
    held = []
    for r in rows:
        if r['verdict'] not in ('pass', 'fail', 'error'):
            continue
        key = r['slug'] + '/' + r[unit]
        if int(rank(unit + '-split', key), 16) % 3 == 0:
            held.append(r)
        else:
            train[r['slug'], r['function'], r['op']][r['verdict']].add(r['method'])
    items = []
    for r in held:
        evidence = train[r['slug'], r['function'], r['op']]
        learned = len(evidence['pass']) >= 2 and not (evidence['fail'] or evidence['error'])
        decisions = [r['literal'], r['literal'] or r['op'] in REPRESENTATION, r['literal'] or learned]
        items.append((r, decisions))

    def score(items):
        totals = {name: Counter() for name in ('literal', 'blanket', 'learned')}
        for r, decisions in items:
            for name, accepted in zip(totals, decisions):
                totals[name][('accept_' if accepted else 'reject_') + ('pass' if r['verdict']=='pass' else 'failure')] += 1
        return totals

    by_pair = defaultdict(list)
    for r, decisions in items:
        by_pair[r['slug'], r['call'], r['output']].append((r, decisions))
    unique = []
    conflict = Counter()
    for group in by_pair.values():
        if len({r['verdict']=='pass' for r, _ in group}) > 1:
            conflict['opposing upstream verdicts'] += 1
            continue
        if len({tuple(d) for _, d in group}) > 1:
            conflict['policy differences between aliases'] += 1
        unique.append(min(group, key=lambda v:(rank('op', v[0]['op']), v[0]['method'])))
    return dict(method_operations=score(items), distinct_pairs=score(unique), distinct_groups=len(by_pair),
                unresolved=dict(conflict), by_task={slug: score([v for v in items if v[0]['slug']==slug])
                    for slug in sorted({r['slug'] for r,_ in items})}, n=len(items), n_unique=len(unique))


def decode(x):
    kind = x[0]
    if kind == 'none':
        return None
    if kind == 'dict':
        return {decode(k):decode(v) for k,v in x[1]}
    if kind in ('list','tuple','set','frozenset'):
        return {'list':list,'tuple':tuple,'set':set,'frozenset':frozenset}[kind](decode(a) for a in x[1])
    return float.fromhex(x[1]) if kind=='float' else x[1]


def contract(r):
    name, value = r['slug'], decode(r['value'])
    args = decode(r['arguments'][0])
    if r['op']=='reverse_map':
        assert value == decode(r['original'])
        return 'permitted', 'Identical keys and values. The requested mapping or tree fields retain all associations.'
    if name=='dominoes':
        assert Counter(tuple(sorted(t)) for t in value)==Counter(tuple(sorted(t)) for t in args[0])
        assert all(t[1]==value[(i+1)%len(value)][0] for i,t in enumerate(value))
        return 'permitted', 'Uses each supplied stone once and closes every adjacent pair, including the join to the first.'
    if name=='pythagorean-triplet':
        assert type(value) is list and all(type(p) is list and all(type(a) is int for a in p) for p in value)
        n, = args
        triples=set()
        for a in range(1, n//3+1):
            b, remainder=divmod(n*(n-2*a),2*(n-a))
            c=n-a-b
            if not remainder and a<b<c and a*a+b*b==c*c:
                triples.add((a,b,c))
        assert len(value)==len(triples) and set(map(tuple,value))==triples
        return 'permitted', 'All ascending triples are present once. The track explicitly permits any outer order.'
    if name=='anagram':
        word, candidates=args
        valid=[w for w in candidates if w.casefold()!=word.casefold() and sorted(w.casefold())==sorted(word.casefold())]
        assert Counter(value)==Counter(valid)
        if not all(s.isascii() for s in [word,*candidates]):
            return 'inconclusive','Matches by case folding, but the statement specifies ASCII inputs.'
        return 'inconclusive','Contains every qualifying candidate with its original case. The text does not specify result order.'
    if name=='saddle-points':
        grid=args[0]
        valid={(i+1,j+1) for i,row in enumerate(grid) for j,v in enumerate(row)
               if v==max(row) and v==min(line[j] for line in grid)}
        assert len(value)==len(valid) and {(p['row'],p['column']) for p in value}==valid
        return 'inconclusive','Exhaustive row-and-column check agrees on every location. No output order is specified.'
    if name=='twelve-days':
        first,last=args
        assert len(value)>last-first+1 and value[-1]==value[-2]
        return 'violation','A one-day request returned two copies of its verse. This fixture indexed the first copy while constructing the expected range.'
    return 'inconclusive','Insufficient contract evidence.'


def audit(rows):
    pools=defaultdict(list)
    for r in rows:
        if r['verdict']=='pass':
            ident='/'.join([r['slug'],r['call'],r['output']])
            pools[r['slug'],r['op']].append((rank('contract-item',ident),r))
    queues=[deque(sorted(pools[k],key=lambda p:(p[0],p[1]['method']))) for k in
            sorted(pools,key=lambda k:rank('contract-cell','/'.join(k)))]
    seen=set()
    output=[]
    while len(output)<40 and any(queues):
        for q in queues:
            while q:
                ident,r=q.popleft()
                if ident not in seen:
                    seen.add(ident)
                    verdict,reason=contract(r)
                    output.append(dict(id=ident,slug=r['slug'],op=r['op'],method=r['method'],
                                       call=r['call'],output=r['output'],verdict=verdict,reason=reason))
                    break
            if len(output)==40:
                break
    return output


def main():
    rows=flatten()
    stats=defaultdict(Counter)
    for r in rows:
        stats[r['op']][r['verdict']]+=1
    by_pair=defaultdict(set)
    repeated=defaultdict(list)
    for r in rows:
        by_pair[r['slug'],r['call'],r['output']].add(r['verdict'])
        if r['verdict'] in ('pass','fail','error'):
            repeated[r['slug'],r['call'],r['output']].append((r['method'],r['op'],r['verdict']=='pass'))
    accepted=audit(rows)
    save(OUT/'contract-audit.json',accepted)
    conflicts=[]
    for (slug,call,out),labels in repeated.items():
        passes=sum(v[2] for v in labels)
        if 0<passes<len(labels):
            conflicts.append(dict(slug=slug,call=call,output=out,labels=labels,
                                  minimum_disagreements=min(passes,len(labels)-passes)))
    result=dict(operations=len(rows),by_operation=dict(stats),distinct_pairs=len(by_pair),conflicts=conflicts,
        minimum_output_only_disagreements=sum(z['minimum_disagreements'] for z in conflicts),
        mixed_pass_fail=sum('pass' in s and bool({'error','fail'}&s) for s in by_pair.values()),
        independent_contracts=dict(Counter(a['verdict'] for a in accepted)),
        heldout_methods=evaluate(rows,'method'),heldout_calls=evaluate(rows,'call'))
    save(OUT/'track-analysis.json',result)
    print('operations',len(rows),'distinct',len(by_pair),'mixed',result['mixed_pass_fail'],'audit',result['independent_contracts'])
    print(result['heldout_methods']['method_operations'])


if __name__=='__main__':
    main()

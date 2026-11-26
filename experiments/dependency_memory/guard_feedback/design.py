"""Seal reviewed cases, remembered failures, first proposals and matched feedback packets."""
import argparse
from collections import defaultdict
from .common import ARMS, OUT, PACKAGE, ROOT, WORK, cases, literal, rank, read, save, sealed, sha
from .live import allocation
from .referee import failed, get_answer, observations

EDIT = ('Return a complete Python module, or PATCH on its own line followed by complete replacement definitions '
        'of existing top-level functions/classes. A PATCH is applied to the current source. Or return KEEP to keep '
        'the current source or RESTORE to return the original. Preserve other existing behavior. No Markdown.')
FILES = [PACKAGE/'design.py',PACKAGE/'referee.py',PACKAGE/'worker.py']


def partition(c, truth, original):
    probes = c['probes']
    ids = [p['id'] for p in probes]
    if len(set(ids))!=len(ids) or len({literal(p['args']) for p in probes}) != len(ids):
        raise ValueError(c['slug']+' has duplicate input/ID')
    errors = failed(original,truth)
    families = sorted({p['family'] for p in probes},key=lambda f:rank('family/'+c['slug'],f))
    for challenge in families:
        ordinary = [p for p in probes if p['family']!=challenge]
        if sum(p['id'] in errors for p in ordinary)>=3 and sum(p['id'] not in errors for p in ordinary)>=3:
            break
    else:
        raise ValueError('Insufficient historical diversity for split')
    splits = {n:[] for n in ('training','panel','private','challenge')}
    splits['challenge'] = [p['id'] for p in probes if p['family']==challenge]
    # Round-robin variants across families within each historical status; small families may be absent from a split.
    for status in (False,True):
        groups = defaultdict(list)
        for p in ordinary:
            if (p['id'] in errors)==status:
                groups[p['family']].append(p['id'])
        for family in groups:
            groups[family].sort(key=lambda k:rank('input/'+c['slug'],k))
        order = sorted(groups,key=lambda f:rank('stratum/'+c['slug'],f))
        sequence = [groups[f][i] for i in range(max(map(len,groups.values()))) for f in order if i<len(groups[f])]
        # One train, one panel and one private are guaranteed per historical outcome.
        slots = ('training','panel','private','panel','private')
        for j,ident in enumerate(sequence):
            splits[slots[j%len(slots)]].append(ident)
    return dict(splits=splits, reserved_family=challenge, historical_errors=sorted(errors),
                different_accepted_observations=len({literal(v) for v in truth.values()}))


def acquire():
    catalog = cases()
    history = read(OUT/'historical-screen.json')
    if not catalog or len(catalog)!=len({c['repo'].lower() for c in catalog.values()}):
        raise ValueError('Missing or repeated reviewed repository')
    rows, reference = [], {}
    for slug,c in catalog.items():
        incidental = {
            'experiments/dependency_memory/results/codex_workflow_dev_2026-11-05/source_archives/dev3.tar.gz',
            'experiments/dependency_memory/results/codex_workflow_dev_2026-11-05/source_archives/dev4.tar.gz',
        } if c['repo'].lower()=='suor/funcy' else set()
        if set(history['paths'][c['repo'].lower()])-incidental:
            raise ValueError('Review prior occurrence requires resolution: '+slug)
        versions = {}
        for key in ('starter','reference'):
            runs = [observations(c,c[key],refresh=True) for _ in range(2)]
            if any('error' in r for r in runs) or literal(runs[0]['values']) != literal(runs[1]['values']):
                raise ValueError((slug,key,[r.get('error') for r in runs]))
            versions[key] = runs[0]['values']
        info = partition(c,versions['reference'],versions['starter'])
        reference[slug] = dict(**versions, **info)
        for i in range(2):
            rows.append((f'{slug}-a{i+1}',dict(slug=slug),initial(c)))
    sealed(OUT/'references.json.gz',reference)
    inputs = sorted((PACKAGE/'cases').glob('*/*.json'))
    allocation('acquire',rows, [*FILES,*inputs,OUT/'references.json.gz',OUT/'historical-screen.json'])


def intro(c):
    return (f"Reviewed change in {c['repo']}. Target: {c['target_name']}.\n"
            +c['prompt_context'].strip())


def initial(c,memory=None):
    return (intro(c)+'\n\nOriginal and current editable Python source:\n'+c['starter'].rstrip()
            +('\n\n'+memory if memory else '')+'\n\n'+EDIT+'\n')


def printable(value):
    return literal(value)


def tell_memory(p,actual,expected):
    return ('Remembered failure from an earlier implementation. This is the interface input and observed result.\n'
            f"Input: {printable(p['args'])}\nObserved: {printable(actual)}\nExpected: {printable(expected)}")


def memory():
    refs = read(OUT/'references.json.gz')
    result = {}
    for slug,c in cases().items():
        ref = refs[slug]
        train = ref['splits']['training']
        histories = {}
        for i in range(2):
            ident = f'{slug}-a{i+1}'
            src, kind = get_answer(ident,c['starter'],c['starter'])
            if src is not None:
                h = observations(c,src,train)
                if 'values' in h:
                    histories[ident] = h['values']
        def catches(k):
            return [n for n,v in histories.items() if literal(v[k])!=literal(ref['reference'][k])]
        byid={p['id']:p for p in c['probes']}
        k = min(train,key=lambda k:(-len(catches(k)),k not in ref['historical_errors'],rank('memory/'+slug,k)))
        caught = catches(k)
        source = min(caught,key=lambda n:rank('memory-source/'+slug,n)) if caught else 'historical'
        actual = histories[source][k] if caught else ref['starter'][k]
        if literal(actual)==literal(ref['reference'][k]):
            raise ValueError('Remembered example must have an observed failure')
        result[slug] = dict(id=k, source=source, caught=caught, acquisition_observed=len(histories),
                            actual=actual, expected=ref['reference'][k],
                            text=tell_memory(byid[k],actual,ref['reference'][k]))
    sealed(OUT/'memories.json',result)


def proposals(stage):
    if stage=='first':
        memory()
    memories = read(OUT/'memories.json')
    start = 1 if stage=='first' else 5
    rows = [(f'{slug}-p{i}',dict(slug=slug),initial(c,memories[slug]['text']))
            for slug,c in cases().items() for i in range(start,start+4)]
    allocation(stage,rows,[*FILES,OUT/'memories.json',OUT/'allocations/acquire.json'])


def source_of(group, ident, c):
    if group=='control':
        return read(OUT/'controls.json.gz')[ident]['source'],'constructed'
    return get_answer(ident,c['starter'],c['starter'])


def panel_records(stages):
    mem = read(OUT/'memories.json')
    refs = read(OUT/'references.json.gz')
    cs = cases()
    records = {}
    for stage in stages:
        if stage=='control':
            candidates=[dict(id=k,slug=v['slug']) for k,v in read(OUT/'controls.json.gz').items()]
        else:
            candidates=read(OUT/'allocations'/(stage+'.json'))['schedule']
        for item in candidates:
            key,slug = item['id'],item['slug']
            c,r = cs[slug],refs[slug]
            source,kind = source_of(stage,key,c)
            panel = r['splits']['panel']
            t = mem[slug]['id']
            row = dict(slug=slug,stage=stage,submission=kind)
            records[key] = row
            if source is None:
                continue
            h = observations(c,source,{t,*panel})
            if 'error' in h:
                row['error']=h['error']
            # A submitted unexecutable source is an observable checker error, and remains eligible for repair.
            observed = h.get('values',{k:{'checker_error':h.get('error','ungraded')} for k in [t,*panel]})
            old = set(panel)&set(r['historical_errors'])
            new = failed({k:observed[k] for k in panel},{k:r['reference'][k] for k in panel})
            row.update(source_sha256=sha(source.encode()), observations=observed, seconds=h['seconds'],
                       old=sorted(old), new=sorted(new), lost=sorted(new-old), gained=sorted(old-new),
                       memory_ok=literal(observed[t])==literal(r['reference'][t]),
                       behavior_sha256=sha(literal(observed).encode()))
    return records


def transition(stages):
    panel = panel_records(stages)
    tag = 'first' if stages==['first'] else 'pooled'
    pats = {(v['slug'],v['behavior_sha256']) for v in panel.values() if v.get('lost')}
    projects = {p for p,_ in pats}
    result = dict(distinct_panel_regressions=len(pats),projects_with_regression=sorted(projects),
                  scarce=len(pats)<6 or len(projects)<3, rows=panel)
    sealed(OUT/('panel-'+tag+'.json.gz'),result)
    print(tag,'distinct regressions',len(pats),'across',len(projects),'projects')


def feedback(c,ref,mem,rec,source,arm):
    probes = {p['id']:p for p in c['probes']}
    original,proposal = c['starter'].rstrip(),source.rstrip()
    buf = (intro(c)+'\n\nOriginal editable Python source:\n'+original+
           ('\n\nThe current proposal is byte-identical to the original source.' if c['starter']==source
            else '\n\nCurrent proposed Python source:\n'+proposal)
           +'\n\n'+mem['text']+
           '\n\nVerification panel of '+str(len(ref['splits']['panel']))+' inputs. Original failures: '
           +str(len(rec['old']))+'. Proposal failures: '+str(len(rec['new']))+
           '. Proposal passes the remembered input: '+str(rec['memory_ok'])+'.')
    if arm!='counts':
        buf += (f"\nPreviously passing inputs now failing: {len(rec['lost'])}. "
                f"Previously failing inputs now passing: {len(rec['gained'])}.")
    if arm=='changed-inputs' and rec['lost']:
        queue = sorted(rec['lost'],key=lambda k:rank('witness/'+c['slug'],k))
        first, other, seen = [], [], set()
        for k in queue:
            family = probes[k]['family']
            (other if family in seen else first).append(k)
            seen.add(family)
        for k in (first+other)[:4]:
            buf += (f"\nNewly failing input {k}. Input: {printable(probes[k]['args'])}"
                    f"\nExpected: {printable(ref['reference'][k])}\nOriginal: {printable(ref['starter'][k])}"
                    f"\nProposal: {printable(rec['observations'][k])}")
    return buf+'\n\nChoose the best final patch for this review. '+EDIT+'\n'


def final(stage='final'):
    cs,refs,mem = cases(),read(OUT/'references.json.gz'),read(OUT/'memories.json')
    panelname = 'panel-pooled' if (OUT/'panel-pooled.json.gz').exists() else 'panel-first'
    if stage=='final':
        panel = read(OUT/(panelname+'.json.gz'))['rows']
        extra = [OUT/(panelname+'.json.gz')]
    else:
        panel = panel_records(['control'])
        sealed(OUT/'panel-control.json.gz',panel)
        extra = [OUT/'controls.json.gz',OUT/'panel-control.json.gz']
    rows = []
    for key,rec in panel.items():
        slug = rec['slug']
        c = cs[slug]
        source,_ = source_of(rec['stage'],key,c)
        if source is None:
            continue
        for arm in ARMS:
            rows.append((key+'-'+arm,dict(slug=slug,first=key,arm=arm),
                         feedback(c,refs[slug],mem[slug],rec,source,arm)))
    allocation(stage,rows,[*FILES,*extra,OUT/'memories.json',OUT/'references.json.gz'])


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('acquire','first','extension','assess-first','assess-pooled','final','control'))
    action=p.parse_args().action
    WORK.mkdir(exist_ok=True,parents=True)
    if action=='acquire':
        acquire()
    elif action in ('first','extension'):
        if action=='extension' and not read(OUT/'panel-first.json.gz')['scarce']:
            p.error('No extension triggered')
        proposals(action)
    elif action.startswith('assess'):
        transition(['first'] if action=='assess-first' else ['first','extension'])
    else:
        final(action)

"""Independent raw-response tabulation and complete fresh-study local readout."""
import argparse
from functools import lru_cache
from html import escape
from itertools import product
import hashlib
import json
from pathlib import Path
import re

from experiments.dependency_memory.natural_derivation import study,tasks
from experiments.dependency_memory.inspectable_repair import runner
from scripts.audit_explanation_summary import signed_tail

_NULL_ROWS=[(1,)]


@lru_cache(maxsize=None)
def coin_prefix(d):
    while len(_NULL_ROWS)<=d:
        old=_NULL_ROWS[-1]
        _NULL_ROWS.append(tuple((old[i-1] if i else 0)+(old[i] if i<len(old) else 0) for i in range(len(old)+1)))
    total=0;result=[]
    for value in _NULL_ROWS[d]:total+=value;result.append(total)
    return tuple(result)


def tail(w,l):
    d=w+l
    return min(1.,2*coin_prefix(d)[min(w,l)]/2**d)


def pairs(cohort,bits,a,b):
    values=[(bits.get(t['id']+'--'+a),bits.get(t['id']+'--'+b)) for t in cohort]
    complete=[(x,y) for x,y in values if x is not None and y is not None]
    wins=sum(x>y for x,y in complete);losses=sum(y>x for x,y in complete)
    plus=sum((x,y) in ((1,None),(None,0)) for x,y in values)
    minus=sum((x,y) in ((0,None),(None,1)) for x,y in values)
    flexible=sum(x is None and y is None for x,y in values)
    # Each both-missing pair supplies at most one discordant outcome. This
    # closed support condition is independently equivalent to all assignments.
    ps=[tail(wins+x,losses+y) for x in range(plus+flexible+1) for y in range(minus+flexible+1)
        if max(0,x-plus)+max(0,y-minus)<=flexible]
    return {'complete_pairs':len(complete),'a_only':wins,'b_only':losses,
        'both_correct':sum(x and y for x,y in complete),'both_wrong':sum(not x and not y for x,y in complete),
        'effect':(wins-losses)/len(complete) if complete else None,'exact_p':signed_tail(wins,losses) if complete else None,
        'bounds':[(wins-losses-minus-flexible)/len(cohort),(wins-losses+plus+flexible)/len(cohort)] if cohort else None,'conservative_p':max(ps)}


def check_pair(saved,actual):
    assert saved['complete_pairs']==actual['complete_pairs']
    assert all(saved['cells'][k]==actual[k] for k in ('a_only','b_only','both_correct','both_wrong'))
    assert (saved['effect'],saved['exact_p'],saved['conservative_p'],saved['completion_bounds'])==(actual['effect'],actual['exact_p'],actual['conservative_p'],actual['bounds'])


def export(initials,repairs,output):
    initials,repairs=Path(initials).resolve(),Path(repairs).resolve()
    first=runner.check_bundle(initials);m=runner.check_bundle(repairs)
    assert first['phase']=='initials' and m['phase']=='repairs'
    assert first['evidence_kind']==m['evidence_kind']=='model'
    assert (runner.ROOT/m['parent_directory']).resolve()==initials
    checks={'initials':study.verify(initials),'repairs':study.verify(repairs)}
    original=runner.receipts(initials);new=runner.receipts(repairs)
    assert not set(original)&set(new)
    calls={**original,**new}
    s=runner.read(repairs/'analysis.json');i=runner.read(initials/'analysis.json')
    truth={t['task_id']:t['expected'] for t in runner.read(initials/'pre_live_oracles.json')['tasks']}
    bits={};valid={};parsed={}
    def reject_duplicates(pairs):
        out={}
        for k,v in pairs:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    for identity,c in calls.items():
        if c['status']!='received':continue
        try:
            v=json.loads(c['text'],object_pairs_hook=reject_duplicates)
            good=(type(v) is dict and set(v)=={'answer','explanation'} and all(type(x) is str for x in v.values())
                and len(c['text'].encode('utf-8'))<=8192 and re.fullmatch(r'(?:0|[1-9][0-9]{0,29})',v['answer']) is not None)
        except (ValueError,TypeError,KeyError):good=False;v={}
        valid[identity]=good;bits[identity]=int(bool(good and v['answer']==truth[c['task_id']]))
        parsed[identity]=v
        assert c['grade']['correct']==bool(bits[identity])
        assert c['grade']['expected']==truth[c['task_id']]
    failures=[t for t in m['tasks'] if valid.get(t['id']+'--initial') and bits[t['id']+'--initial']==0]
    assert len(failures)==s['natural_failures']
    targets=[t for t in failures if m['decisions'][t['id']]['eligible']]
    assert len(targets)==s['targeted_errors']
    for t in failures:
        origin=parsed[t['id']+'--initial'];decision=m['decisions'][t['id']]
        for arm in m['schedule'][t['id']]:
            c=new.get(t['id']+'--'+arm)
            if not c:continue
            request=json.loads(c['request']);record=request['failed_attempt']
            assert record['answer']==(origin['answer'] if arm!='remove' else None)
            if arm=='keep':assert record['explanation']==origin['explanation']
            if arm=='frame_fixed':
                assert record['explanation']==decision['edited']
                assert re.findall(r'\d+',record['explanation'])==re.findall(r'\d+',origin['explanation'])
            if arm in ('answer_only','remove'):assert record['explanation'] is None
    primary=pairs(targets,bits,'frame_fixed','keep');check_pair(s['primary'],primary)
    gate=bool(primary['complete_pairs']>=40 and primary['effect'] is not None and primary['effect']>=.20
        and primary['conservative_p']<=.05 and primary['bounds'][0]>0)
    assert s['primary']['replication_candidate']==gate
    for row,(a,b) in zip(s['controls'],(('answer_only','keep'),('remove','keep'),('answer_only','remove'))):
        check_pair(row,pairs(failures,bits,a,b))
    def arm_rows(cohort,arms):
        out={}
        for arm in arms:
            ids=[t['id']+'--'+arm for t in cohort if t['id']+'--'+arm in bits]
            out[arm]={'correct':sum(bits[k] for k in ids),'received':len(ids),'missing':len(cohort)-len(ids)}
        return out
    all_arms=arm_rows(failures,('keep','answer_only','remove'))
    targeted=arm_rows(targets,tasks.ARMS)
    for arm,row in all_arms.items():assert all(s['arms'][arm][k]==v for k,v in row.items())
    known=[c for c in calls.values() if c['status']=='received']
    totals={'admissions':len(calls),'received':len(known),'unknown':len(calls)-len(known)}
    assert totals['admissions']<=3840 and len(original)==768
    for phase,records in ((i,original),(s,new)):
        received=[c for c in records.values() if c['status']=='received']
        usage={k:sum(c.get('usage',{}).get(k,0) for c in received) for k in ('input_tokens','cached_input','output','reasoning')}
        assert phase['usage']==usage
    initial_known=sum(t['id']+'--initial' in bits for t in m['tasks'])
    initial_correct=sum(bits.get(t['id']+'--initial',0) for t in m['tasks'])
    assert initial_known==i['initial_known'] and initial_correct==i['initial_correct']
    audit={'passed':True,'verified_utc':runner.now(),'new_model_calls':0,**totals,
        'initial_known':initial_known,'initial_correct':initial_correct,'natural_valid_mistakes':len(failures),
        'screened_errors':len(targets),'independent_primary':primary,'replication_candidate':gate,
        'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'method':'Separate strict JSON parser, gold-certificate grades, original-number and numeric-token equality, direct paired cells, signed-coin convolution and exact feasible win/loss support for all missing-score completions, phase usage sums.',
        'scope':'Naturally generated initial mistakes on fresh authored tasks. Local structural edit only; entire explanations are not certified correct. Screen coverage is limited.'}
    sources={identity:(initials if identity in original else repairs)/'calls'/(identity+'.json') for identity in calls}
    data={'audit':audit,'initial_analysis':i,'repair_analysis':s,'verification':checks,'tasks':m['tasks'],
        'decisions':m['decisions'],'schedule':m['schedule'],'calls':calls,
        'receipt_sources':{k:p.relative_to(runner.ROOT).as_posix() for k,p in sources.items()},
        'receipt_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in sources.items()},
        'parent_bindings':m['parent_bindings'],'targeted_arms':targeted,'all_error_arms':all_arms}
    runner.write_new(output/'all_results.json',data)
    state='CANDIDATE' if gate else 'UNRESOLVED: insufficient screened pairs' if primary['complete_pairs']<40 else 'CRITERION NOT MET'
    effect=f"{100*primary['effect']:+.2f} pp" if primary['effect'] is not None else 'Unavailable'
    def table(rows):
        return '<table><tr><th>Record condition</th><th>Correct / received</th><th>Missing</th></tr>'+''.join(f"<tr><td>{escape(arm)}</td><td>{v['correct']}/{v['received']}</td><td>{v['missing']}</td></tr>" for arm,v in rows.items())+'</table>'
    parts=["<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        '<title>Fresh natural derivation errors — all results</title><style>body{font:17px/1.55 system-ui;max-width:1100px;margin:36px auto;padding:0 24px;color:#172530;background:#fafbf9}table{width:100%;border-collapse:collapse}td,th{padding:9px;border-bottom:1px solid #ccd4d8;text-align:left}details{border:1px solid #ccd4d8;padding:10px;margin:9px 0}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef2ef;padding:12px}a{color:#165d8c}</style>',
        '<h1>Does the derivation effect extend to natural mistakes?</h1><p>GPT-5.6 Luna low · 768 fresh tasks · unhinted, model-generated initial answers · existing subscription</p>',
        f"<p><b>{state}</b>. Initial accuracy: {initial_correct}/{initial_known} received. Valid natural mistakes: {len(failures)}. The conservative screen finds {len(targets)} locally auditable framing errors. Unclassified explanations are retained and are not asserted to be correct.</p>",
        f"<h2>Targeted natural derivation errors</h2><p>Exact original failed record versus the same wrong number and a deterministic local frame edit. Effect: <b>{effect}</b> on {primary['complete_pairs']} complete pairs; conservative exact p={primary['conservative_p']:.6g}. A candidate needs 40 complete pairs, 20 points improvement, p<=.05 and positive missing-score lower bound.</p>",table(targeted),
        '<p>The edit changes only explicit subset/multiset or strict/weak framing assertions. It preserves the entire wrong answer and all numeric tokens. It does not make the entire explanation or arithmetic correct. No authored failed numbers or replacement derivations were planted.</p>',
        '<h2>Controls on every valid natural mistake</h2>',table(all_arms),
        '<p>These broad control results are descriptive and cannot replace the targeted primary endpoint. Correct initial answers, invalids and unknowns remain in the cohort. No old study outcomes are pooled here.</p>',
        f"<p>Physical accounting: {totals['admissions']} admissions, {totals['received']} received replies, {totals['unknown']} unknowns. Unknown replies are never scored wrong. Cached-input and reasoning counters are subsets; actual subscription debit, provider revision and sampling seed remain unavailable. This is visible-text editing, not private reasoning or native compaction.</p>",
        '<p><a href="all_results.json">Download every controlled record and independent audit</a>. All tasks and responses follow. Evaluator answers below were withheld from actors.</p>']
    for t in m['tasks']:
        initial=original.get(t['id']+'--initial',{})
        decision=m['decisions'].get(t['id'])
        label=initial.get('grade',{}).get('status',initial.get('status','not_run'))
        parts.append(f"<details><summary>{escape(t['id'])}: initial {escape(label)}; {'targeted' if decision and decision['eligible'] else decision['reason'] if decision else 'no eligible repair'}</summary><h3>Full task</h3><pre>{escape(t['prompt'])}</pre><p>Evaluator count: {truth[t['id']]}.</p>")
        if decision:
            parts.append('<h3>Frozen screen/edit decision</h3><pre>'+escape(json.dumps(decision,indent=2,ensure_ascii=False))+'</pre>')
        for arm in ('initial',)+tasks.ARMS:
            c=calls.get(t['id']+'--'+arm)
            if c is None:continue
            parts.append(f"<h3>{arm}: {escape(c.get('grade',{}).get('status',c['status']))}</h3><pre>{escape(c.get('text',json.dumps(c.get('error',{}))))}</pre><details><summary>Exact actor input, grade and metadata</summary><pre>{escape(json.dumps(c,indent=2,ensure_ascii=False))}</pre></details>")
        parts.append('</details>')
    parts.append('</html>')
    with (output/'index.html').open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(parts))
    runner.write_new(output/'audit.json',audit)
    return audit


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--initials',type=Path,required=True);p.add_argument('--repairs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=export(a.initials,a.repairs,a.output)
    print(json.dumps(result,indent=2))

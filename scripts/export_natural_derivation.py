"""Independent raw-response tabulation and complete fresh-study local readout."""
import argparse
from datetime import datetime
from functools import lru_cache
from html import escape
import hashlib
import json
from pathlib import Path
import re

from experiments.dependency_memory.natural_derivation import study,tasks,continuation as continued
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


def export(initials,repairs,output,continuation=None):
    initials,repairs=Path(initials).resolve(),Path(repairs).resolve()
    first=runner.check_bundle(initials);m=runner.check_bundle(repairs)
    assert first['phase']=='initials' and m['phase']=='repairs'
    assert first['evidence_kind']==m['evidence_kind']=='model'
    assert (runner.ROOT/m['parent_directory']).resolve()==initials
    checks={'initials':study.verify(initials),'repairs':study.verify(repairs)}
    original=runner.receipts(initials);new=runner.receipts(repairs)
    repair_sources={identity:repairs/'calls'/(identity+'.json') for identity in new}
    cm=None
    if continuation is not None:
        continuation=Path(continuation).resolve();cm=runner.check_bundle(continuation)
        assert (runner.ROOT/cm['interrupted_directory']).resolve()==repairs
        assert cm['evidence_kind']=='model' and cm['administrative_continuation'] is True
        checks['continuation']=continued.verify(continuation)
        remaining=runner.receipts(continuation)
        assert not set(new)&set(remaining)
        new={**new,**remaining}
        repair_sources.update({identity:continuation/'calls'/(identity+'.json') for identity in remaining})
    assert not set(original)&set(new)
    calls={**original,**new}
    planned_repairs={identity+'--'+arm for identity,arms in m['schedule'].items() for arm in arms}
    assert set(new)<=planned_repairs
    unperformed=sorted(planned_repairs-set(new))
    prior_prompts=set();prior_parameters=set();parameter_keys=('n','k','modulus','residue')
    for relative,expected_hash in first['exclusion_manifests'].items():
        path=runner.ROOT/relative
        assert hashlib.sha256(path.read_bytes()).hexdigest()==expected_hash
        prior_tasks=json.loads(path.read_text(encoding='utf-8'))['tasks']
        prior_prompts.update(t['prompt'] for t in prior_tasks)
        prior_parameters.update(tuple(t['data'][k] for k in parameter_keys) for t in prior_tasks
            if all(k in t.get('data',{}) for k in parameter_keys))
    assert len({t['prompt'] for t in m['tasks']})==768
    assert not prior_prompts & {t['prompt'] for t in m['tasks']}
    current_parameters={tuple(t['data'][k] for k in parameter_keys) for t in m['tasks']}
    assert len(current_parameters)==768 and not current_parameters & prior_parameters
    s=runner.read((continuation or repairs)/'analysis.json');i=runner.read(initials/'analysis.json')
    truth={t['task_id']:t['expected'] for t in runner.read(initials/'pre_live_oracles.json')['tasks']}
    bits={};valid={};parsed={}
    def reject_duplicates(pairs):
        out={}
        for k,v in pairs:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    for identity,c in calls.items():
        assert identity==c['call_id']==c['task_id']+'--'+c['stage']
        if c['status']!='received':continue
        u=c['usage']
        assert all(type(u[k]) is int and u[k]>=0 for k in ('input_tokens','cached_input','output','reasoning'))
        assert u['cached_input']<=u['input_tokens'] and u['reasoning']<=u['output']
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
    review_path=repairs/'pre_repair_screen_review.json'
    review=json.loads(review_path.read_text(encoding='utf-8'))
    assert review['repair_manifest_sha256']==hashlib.sha256((repairs/'manifest.json').read_bytes()).hexdigest()
    assert set(review['records'])=={t['id'] for t in targets}
    assert review['allocation_changed'] is False and review['frozen_primary_changed'] is False
    assert datetime.fromisoformat(review['created_utc'])<datetime.fromisoformat(runner.journal(repairs)[0]['at'])
    genuine=[t for t in targets if review['records'][t['id']]['classification']=='genuine_local_weak_domain_error']
    false_positives=[t for t in targets if review['records'][t['id']]['classification']=='false_positive']
    assert len(genuine)==review['genuine_local_errors'] and len(false_positives)==review['false_positives']
    assert len(genuine)+len(false_positives)==len(targets)==review['screen_matches']
    review_encoding=[]
    for t in targets:
        for field,decision_field in (('original','original'),('frozen_edit','edited')):
            stored=review['records'][t['id']][field];expected=m['decisions'][t['id']][decision_field]
            if stored!=expected:
                # The pre-repair review loader used the Windows cp1252 default
                # on UTF-8 manifest text. Preserve that frozen file; accept only
                # an exact, strict reversal that equals the actual frozen input.
                restored=stored.encode('cp1252').decode('utf-8')
                assert restored==expected
                review_encoding.append({'task_id':t['id'],'field':field,'stored':stored,'restored':restored,
                    'transformation':'stored.encode(cp1252).decode(utf-8), strict; exact equality to the frozen manifest'})
    assert {r['task_id'] for r in review_encoding}<={'natural-L2-101','natural-L3-154','natural-L1-088'}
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
    genuine_arms=arm_rows(genuine,tasks.ARMS)
    sensitivity=pairs(genuine,bits,'frame_fixed','keep')
    false_positive_pairs=pairs(false_positives,bits,'frame_fixed','keep')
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
    def breakdown(cohort):
        errors=[t for t in cohort if t in failures]
        return {'tasks':len(cohort),'initial_received':sum(t['id']+'--initial' in bits for t in cohort),
            'initial_correct':sum(bits.get(t['id']+'--initial',0) for t in cohort),
            'valid_mistakes':len(errors),'controls':arm_rows(errors,('keep','answer_only','remove')),
            'screen_matches':sum(t in targets for t in cohort),'genuine_local_errors':sum(t in genuine for t in cohort)}
    by_parameter={key:{str(value):breakdown([t for t in m['tasks'] if t['data'][key]==value])
        for value in sorted({t['data'][key] for t in m['tasks']})} for key in ('n','k','modulus','residue')}
    by_level={str(level):breakdown([t for t in m['tasks'] if t['level']==level]) for level in (1,2,3)}
    usage={k:sum(c.get('usage',{}).get(k,0) for c in known) for k in ('input_tokens','cached_input','output','reasoning')}
    audit={'passed':True,'verified_utc':runner.now(),'new_model_calls':0,**totals,
        'initial_known':initial_known,'initial_correct':initial_correct,'natural_valid_mistakes':len(failures),
        'unique_parameter_tuples':len(current_parameters),'prior_prompt_overlap':0,'prior_parameter_overlap':0,
        'screen_matches':len(targets),'independent_primary':primary,'replication_candidate':gate,
        'genuine_local_errors':len(genuine),'screen_false_positives':len(false_positives),
        'genuine_error_sensitivity':sensitivity,'false_positive_pairs':false_positive_pairs,
        'administrative_amendment':cm is not None,'not_admitted_repairs':len(unperformed),
        'interrupted_repair_admissions':cm['interrupted_admissions'] if cm else None,
        'continuation_admissions':len(new)-cm['interrupted_admissions'] if cm else None,
        'pre_repair_review_sha256':hashlib.sha256(review_path.read_bytes()).hexdigest(),
        'review_only_encoding_corrections':review_encoding,
        'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'method':'Separate strict JSON parser, gold-certificate grades, original-number and numeric-token equality, direct paired cells, signed-coin convolution and exact feasible win/loss support for all missing-score completions, phase usage sums.',
        'scope':'Naturally generated initial mistakes on fresh authored tasks. The frozen screen has limited coverage and two pre-repair documented false positives; its primary is preserved. Genuine-error sensitivity is non-prespecified and descriptive. Entire explanations are not certified correct.'}
    sources={**{identity:initials/'calls'/(identity+'.json') for identity in original},**repair_sources}
    data={'audit':audit,'initial_analysis':i,'repair_analysis':s,'verification':checks,'tasks':m['tasks'],
        'decisions':m['decisions'],'schedule':m['schedule'],'calls':calls,
        'receipt_sources':{k:p.relative_to(runner.ROOT).as_posix() for k,p in sources.items()},
        'receipt_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in sources.items()},
        'parent_bindings':m['parent_bindings'],'screen_matched_arms':targeted,'all_error_arms':all_arms,
        'pre_repair_screen_review':review,'genuine_error_arms':genuine_arms,
        'review_text_encoding_audit':review_encoding,
        'by_level':by_level,'by_parameter':by_parameter,'total_received_usage':usage,
        'unperformed_requests':unperformed,
        'administrative_continuation':None if cm is None else {
            'manifest_path':(continuation/'manifest.json').relative_to(runner.ROOT).as_posix(),
            'manifest_sha256':hashlib.sha256((continuation/'manifest.json').read_bytes()).hexdigest(),
            'interrupted_bindings':cm['interrupted_bindings'],'protocol':cm['protocol']}}
    runner.write_new(output/'all_results.json',data)
    state='CANDIDATE' if gate else 'UNRESOLVED: insufficient screened pairs' if primary['complete_pairs']<40 else 'CRITERION NOT MET'
    effect=f"{100*primary['effect']:+.2f} pp" if primary['effect'] is not None else 'Unavailable'
    def table(rows):
        return '<table><tr><th>Record condition</th><th>Correct / received</th><th>Missing</th></tr>'+''.join(f"<tr><td>{escape(arm)}</td><td>{v['correct']}/{v['received']}</td><td>{v['missing']}</td></tr>" for arm,v in rows.items())+'</table>'
    def paired_table(rows):
        header='<table><tr><th>Contrast</th><th>Complete pairs</th><th>A-only / B-only</th><th>Difference</th><th>Exact p</th><th>Conservative p</th></tr>'
        rendered=[]
        for row in rows:
            delta=f"{100*row['effect']:+.2f} pp" if row['effect'] is not None else 'Unavailable'
            p=f"{row['exact_p']:.6g}" if row['exact_p'] is not None else 'Unavailable'
            rendered.append(f"<tr><td>{escape(row['a'])} minus {escape(row['b'])}</td><td>{row['complete_pairs']}</td><td>{row['cells']['a_only']} / {row['cells']['b_only']}</td><td>{delta}</td><td>{p}</td><td>{row['conservative_p']:.6g}</td></tr>")
        return header+''.join(rendered)+'</table>'
    sensitivity_effect=f"{100*sensitivity['effect']:+.2f} pp" if sensitivity['effect'] is not None else 'Unavailable'
    parts=["<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        '<title>Fresh natural derivation errors — all results</title><style>body{font:17px/1.55 system-ui;max-width:1100px;margin:36px auto;padding:0 24px;color:#172530;background:#fafbf9}table{width:100%;border-collapse:collapse}td,th{padding:9px;border-bottom:1px solid #ccd4d8;text-align:left}details{border:1px solid #ccd4d8;padding:10px;margin:9px 0}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef2ef;padding:12px}a{color:#165d8c}</style>',
        '<h1>Does the derivation effect extend to natural mistakes?</h1><p>GPT-5.6 Luna low · 768 fresh tasks · unhinted, model-generated initial answers · existing subscription</p>',
        ('<p><b>Post-interruption administrative amendment:</b> the original repair phase stopped after 116 admissions, with 115 replies and one 180-second timeout. A separately frozen continuation admits only the 816 never-admitted identities. It preserves the original unknown, all inputs and the total 932-repair cap; subsequent declared collection gaps remain unknown while unrelated work continues, capped at ten cumulative unknowns. This was an amendment after interruption, not the unchanged original protocol.</p>' if cm else ''),
        f"<p><b>{state}</b>. Initial accuracy: {initial_correct}/{initial_known} received; invalid replies: {i['initial_invalid']}. Valid natural mistakes: {len(failures)}. The frozen lexical screen matches {len(targets)} records. Pre-repair mathematical review finds {len(genuine)} genuine local errors and {len(false_positives)} false positives. Unclassified explanations are retained and are not asserted to be correct.</p>",
        f"<h2>Frozen screen-matched comparison</h2><p>Exact original failed record versus the same wrong number and the deterministic edit. Effect: <b>{effect}</b> on {primary['complete_pairs']} complete pairs; conservative exact p={primary['conservative_p']:.6g}. This preserves all screen matches, including the two false positives. A candidate needs 40 complete pairs, 20 points improvement, p<=.05 and positive missing-score lower bound.</p>",table(targeted),
        '<p>The edits preserve the entire wrong answer and all numeric tokens. They do not make the entire explanation or arithmetic correct. No authored failed numbers or replacement derivations were planted.</p>',
        '<h2>Pre-repair screen review and genuine-error sensitivity</h2><p>The lexical screen failed to bind the weak/multiset phrase to the selected transformed coordinates. Two edits change correct assertions. This defect was documented before repair generation; the allocation, original screen and primary were retained. The following subset is a non-prespecified descriptive sensitivity analysis, with membership fixed before repair outcomes.</p>',
        '<ul>'+''.join('<li>'+escape(t['id']+': '+review['records'][t['id']]['reason'])+'</li>' for t in false_positives)+'</ul>',
        f"<p>Genuine local errors: {len(genuine)}. Edit minus keep: {sensitivity_effect}, {sensitivity['complete_pairs']} complete pairs, exact p={sensitivity['exact_p']}. This subset also falls below the 40-pair criterion.</p>",table(genuine_arms),
        '<h2>Controls on every valid natural mistake</h2>',table(all_arms),
        paired_table(s['controls']),
        '<p>These broad control results are descriptive and cannot replace the targeted primary endpoint. Correct initial answers, invalids and unknowns remain in the cohort. No old study outcomes are pooled here.</p>',
        f"<p>Physical accounting: {totals['admissions']} admissions, {totals['received']} received replies, {totals['unknown']} unknowns; {len(unperformed)} planned repairs never admitted. Unknown replies are never scored wrong. Cached-input and reasoning counters are subsets; actual subscription debit, provider revision and sampling seed remain unavailable. This is visible-text editing, not private reasoning or native compaction.</p>",
        '<h2>Usage and breakdowns</h2><pre>'+escape(json.dumps({'total_received_usage':usage,
            'initial_collection_wall_seconds':i['collection_wall_seconds'],'repair_collection_wall_seconds':s['collection_wall_seconds'],
            'summed_request_seconds':i['summed_call_seconds']+s['summed_call_seconds']},indent=2))+'</pre>',
        '<details><summary>Levels, parameters, arm positions and all paired cells</summary><pre>'+escape(json.dumps({
            'by_level':by_level,'by_parameter':by_parameter,'by_arm_position':s['by_arm_position'],
            'frozen_primary':s['primary'],'controls':s['controls'],'genuine_error_sensitivity':sensitivity,
            'false_positive_pairs':false_positive_pairs,'screen_reasons':s['screen_reasons'],
            'review_only_encoding_corrections':review_encoding},indent=2))+'</pre></details>',
        '<p><a href="all_results.json">Download every controlled record and independent audit</a>. All tasks and responses follow. Evaluator answers below were withheld from actors.</p>']
    for t in m['tasks']:
        initial=original.get(t['id']+'--initial',{})
        decision=m['decisions'].get(t['id'])
        label=initial.get('grade',{}).get('status',initial.get('status','not_run'))
        classification=review['records'].get(t['id'],{}).get('classification','')
        disposition=classification if decision and decision['eligible'] else decision['reason'] if decision else 'no eligible repair'
        parts.append(f"<details id='{escape(t['id'],quote=True)}'><summary>{escape(t['id'])}: initial {escape(label)}; {escape(disposition)}</summary><h3>Full task</h3><pre>{escape(t['prompt'])}</pre><p>Evaluator count: {truth[t['id']]}.</p>")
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
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--initials',type=Path,required=True);p.add_argument('--repairs',type=Path,required=True);p.add_argument('--continuation',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=export(a.initials,a.repairs,a.output,a.continuation)
    print(json.dumps(result,indent=2))

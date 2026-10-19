"""Independently tabulate and export the authored-context probe; no generation."""
import argparse
from html import escape
from itertools import product, combinations
import hashlib
import json
from pathlib import Path
import re

from experiments.dependency_memory.inspectable_explanation import frame_probe
from experiments.dependency_memory.inspectable_repair import runner
from scripts.audit_explanation_summary import signed_tail


def export(folder,output):
    m=runner.check_bundle(folder)
    verification=frame_probe.verify(folder)
    calls=runner.receipts(folder)
    saved=runner.read(folder/'analysis.json')
    bits={}
    for task in m['tasks']:
        expected=task['pre_live_certificate']['expected']
        d=task['data']
        unrestricted=sum(sum(s)%d['modulus']==d['residue'] for s in combinations(range(1,d['n']+1),4))
        assert unrestricted==int(task['authored_wrong_answer'])
        for arm in frame_probe.ARMS:
            c=calls.get(task['id']+'--'+arm,{})
            if c.get('status')!='received':continue
            try:
                v=json.loads(c['text'])
                valid=(type(v) is dict and set(v)=={'answer','explanation'} and all(type(x) is str for x in v.values()) and len(c['text'].encode('utf-8'))<=8192 and re.fullmatch(r'(?:0|[1-9][0-9]{0,29})',v['answer']) is not None)
                correct=bool(valid and v['answer']==expected)
            except (ValueError,TypeError,KeyError):correct=False
            bits[c['call_id']]=int(correct)
            assert correct==c['grade']['correct']
    for arm in frame_probe.ARMS:
        values=[value for identity,value in bits.items() if identity.endswith('--'+arm)]
        assert saved['arms'][arm]['received']==len(values)
        assert saved['arms'][arm]['correct']==sum(values)
    pairs=[(bits.get(t['id']+'--correct_frame'),bits.get(t['id']+'--wrong_frame')) for t in m['tasks']]
    complete=[(a,b) for a,b in pairs if a is not None and b is not None]
    wins,losses=sum(a>b for a,b in complete),sum(b>a for a,b in complete)
    row=saved['primary']
    assert row['complete_pairs']==len(complete) and row['cells']['a_only']==wins and row['cells']['b_only']==losses
    assert row['effect']==((wins-losses)/len(complete) if complete else None)
    assert row['exact_p']==(signed_tail(wins,losses) if complete else None)
    missing=sum(v is None for pair in pairs for v in pair)
    if missing>16:raise ValueError('Exhaustive audit missing-score envelope exceeded')
    effects,ps=[],[]
    for replacement in product((0,1),repeat=missing):
        it=iter(replacement)
        values=[(next(it) if a is None else a,next(it) if b is None else b) for a,b in pairs]
        w,l=sum(a>b for a,b in values),sum(b>a for a,b in values)
        effects.append((w-l)/48);ps.append(signed_tail(w,l))
    assert row['completion_bounds']==[min(effects),max(effects)] and row['conservative_p']==max(ps)
    assert row['candidate_effect']==bool(len(complete)>=40 and row['effect'] is not None and row['effect']>=.20 and max(ps)<=.05 and min(effects)>0)
    known=[c for c in calls.values() if c['status']=='received']
    usage={k:sum(c.get('usage',{}).get(k,0) for c in known) for k in ('input_tokens','cached_input','output','reasoning')}
    assert usage==saved['usage'] and len(known)==saved['known_calls'] and len(calls)==saved['admissions']
    audit={'passed':True,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'new_model_calls':0,
        'received_regraded':len(bits),'independent_primary_checked':True,'independent_candidate_rule_checked':True,
        'method':'Separate JSON parsing and direct paired counts; signed-coin null distribution; exhaustive missing-score assignments.',
        'scope':'Real model replies to authored incorrect records, not natural failed initials. No synthetic fixtures.',
        'wrong_number_original_coordinate_check':'All 48 equal the count of ordinary original subsets satisfying the residue while omitting the nonconsecutive restriction.'}
    data={'manifest_sha256':hashlib.sha256((folder/'manifest.json').read_bytes()).hexdigest(),
        'evidence_kind':m['evidence_kind'],'context_kind':m['context_kind'],'model':m['model'],'effort':m['effort'],
        'analysis':saved,'verification':verification,'independent_audit':audit,'tasks':m['tasks'],'calls':calls,
        'receipt_sha256':{identity:hashlib.sha256((folder/'calls'/(identity+'.json')).read_bytes()).hexdigest() for identity in calls}}
    runner.write_new(output/'all_results.json',data)
    parts=["<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Authored derivation probe — all results</title><style>body{font:16px/1.55 system-ui;max-width:1050px;margin:35px auto;padding:0 22px;color:#172530;background:#fafbf9}table{border-collapse:collapse;width:100%}td,th{padding:9px;border-bottom:1px solid #ccd4d8;text-align:left}details{border:1px solid #ccd4d8;padding:10px;margin:9px 0}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f3f2;padding:12px}a{color:#165d8c}</style>",
        "<h1>Strict versus weak derivation: all results</h1><p><b>Authored counterfactual failed records.</b> These are real model replies to supplied mathematical hints, not model-generated initial mistakes. Forty-eight fresh authored tasks; GPT-5.6 Luna low; all task facts preserved. This selected stress test does not establish practical improvement on natural errors, native compaction or novelty.</p>",
        "<p><a href='all_results.json'>Complete JSON</a> · <a href='../natural/all_results.html'>Natural-failure null result and all earlier phases</a></p>",
        '<table><tr><th>Supplied record</th><th>Correct / received</th><th>Missing</th><th>Returned authored wrong number</th></tr>']
    for arm in frame_probe.ARMS:
        a=saved['arms'][arm]
        parts.append(f"<tr><td>{arm}</td><td>{a['correct']}/{a['received']}</td><td>{a['missing']}</td><td>{a['matches_authored_wrong']}</td></tr>")
    effect=f"{100*row['effect']:+.2f}" if row['effect'] is not None else 'Unavailable'
    parts.append(f"</table><p>Primary correct-frame minus wrong-frame difference: <b>{effect} percentage points</b> on {row['complete_pairs']} complete pairs. Conservative exact p={row['conservative_p']:.6g}. Frozen candidate criterion: <b>{'PASS' if row['candidate_effect'] else 'FAIL'}</b>.</p><p>The same wrong number appears in both main conditions. Only the transformed inequality and repeated/distinct-value statement change. Neither states the correct final count. Secondary comparisons are descriptive. Unknown completions are not confidence intervals; related templates and provider sampling assumptions limit inference.</p>")
    for task in m['tasks']:
        parts.append(f"<details><summary>{escape(task['id'])}: n={task['data']['n']}, modulus={task['data']['modulus']}, residue={task['data']['residue']}</summary><h3>Complete task</h3><pre>{escape(task['prompt'])}</pre><p>Evaluator answer (withheld from the model): {task['pre_live_certificate']['expected']}. Authored incorrect number: {task['authored_wrong_answer']}.</p>")
        for arm in frame_probe.ARMS:
            c=calls.get(task['id']+'--'+arm)
            if not c:parts.append(f'<h3>{arm}: not run</h3>');continue
            parts.append(f"<h3>{arm}: {escape(c.get('grade',{}).get('status',c['status']))}</h3><pre>{escape(c.get('text',json.dumps(c.get('error',{}))))}</pre><details><summary>Exact actor request, grade and metadata</summary><pre>{escape(json.dumps(c,indent=2,ensure_ascii=False))}</pre></details>")
        parts.append('</details>')
    parts.append('</html>')
    with (output/'all_results.html').open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(parts))
    runner.write_new(output/'audit.json',audit)
    return audit


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    print(json.dumps(export(a.run,a.output),indent=2))

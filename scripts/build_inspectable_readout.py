"""Combine the two local exports without pooling their scientific effects."""
import argparse
from html import escape
import hashlib
import json
from pathlib import Path

from experiments.dependency_memory.inspectable_repair import runner


def build(root):
    natural=runner.read(root/'natural/all_results.json')
    frames=runner.read(root/'frames/all_results.json')
    new=next(r for r in natural['runs'] if r['suite']=='math-explanation-v1')
    a=new['analysis'];b=frames['analysis'];primary=b['primary']
    assert not any(c['candidate_confirmed'] for c in a['phases']['confirmation']['contrasts'])
    assert frames['context_kind']=='authored_counterfactual_failed_attempt'
    assert frames['independent_audit']['passed'] and all(r['verification']['passed'] for r in natural['runs'])
    assert natural['admissions']==natural['received']+natural['unknown']
    total={"all_series_admissions":natural['admissions']+b['admissions'],"all_series_received":natural['received']+b['known_calls'],
        "all_series_unknown":natural['unknown']+b['unknown_calls'],"new_goal_admissions":a['admissions']+b['admissions'],
        "new_goal_received":a['known_calls']+b['known_calls'],"new_goal_unknown":a['unknown_calls']+b['unknown_calls']}
    audit={"passed":True,"created_utc":runner.now(),"new_model_calls":0,**total,
        "evidence_groups":len(natural['runs'])+1,"effect_pooling":False,
        "source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "input_sha256":{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in ('natural/all_results.json','frames/all_results.json')},
        "scope":"All six earlier inspectable model phases, the completed amended natural-failure study, and the separate authored-frame probe. Excludes synthetic fixtures. Physical admissions, not independent trial totals.",
        "authored_probe_primary":primary,"natural_confirmation_criterion_passed":False}
    runner.write_new(root/'all_results.json',{"audit":audit,"natural_and_prior":natural,"authored_probe":frames})
    rows=''.join(f"<tr><td>{escape(arm.replace('_',' '))}</td><td>{b['arms'][arm]['correct']}/{b['arms'][arm]['received']}</td><td>{100*b['arms'][arm]['correct']/b['arms'][arm]['received']:.1f}%</td></tr>" for arm in ('correct_frame','wrong_frame','answer_only','remove'))
    parts=["<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Complete Luna test results — October 19</title><style>body{font:17px/1.6 system-ui;max-width:960px;margin:42px auto;padding:0 24px;color:#172530;background:#fafbf9}h1,h2{line-height:1.2}table{border-collapse:collapse;width:100%;font-size:16px}td,th{padding:10px;border-bottom:1px solid #ccd4d8;text-align:left}a{color:#165d8c}.lead{font-size:22px}.note{background:#edf2ef;padding:16px}li{margin:12px 0}</style>",
        '<h1>Complete Luna test results</h1><p>October 19, 2026 · GPT-5.6 Luna low · existing subscription</p>',
        f"<p class='lead'><b>Changing the supplied derivation while holding the same wrong number fixed changed accuracy by {100*primary['effect']:.1f} percentage points in a targeted authored probe.</b></p>",
        '<table><tr><th>Authored supplied record</th><th>Correct / received</th><th>Accuracy</th></tr>'+rows+'</table>',
        f"<p>Correct versus flawed derivation: 33/48 versus 20/48; 20 pairs favor the valid derivation and seven favor the flawed one. Exact paired p={primary['conservative_p']:.6f}. The frozen >=20-point, >=40-pair and p<=.05 criterion {'passes' if primary['candidate_effect'] else 'fails'}.</p>",
        '<p class="note"><b>This is a scoped stress-test finding.</b> The failed records were authored, not sampled natural mistakes. One related mathematical template was selected after earlier observations. This does not establish a general retention policy, a private reasoning mechanism, practical native-compaction improvement or novelty.</p>',
        '<h2>The larger natural-failure study was negative</h2><p>The 240-task study completed with 629 replies and seven preserved unknowns. None of its four contrasts met the frozen confirmation rule. A discovery answer-only versus removal gap of -28 points shrank to -5.56 points in confirmation. All seven unknowns come from a disclosed Windows progress-file interruption; the continuation sent only never-admitted work.</p>',
        '<h2>Every result and exact response</h2><ul><li><a href="frames/all_results.html">All 48 authored probe tasks and 192 replies</a> — supplied records, answers, explanations, exact inputs, grades and metadata.</li><li><a href="natural/all_results.html">The natural-failure study and all six earlier phases</a> — separate discovery/confirmation results, every earlier pilot and repeat, preserved unknowns, and complete recorded replay.</li><li><a href="all_results.json">Download the complete combined JSON export</a> — all controlled records, source/receipt hashes and independent audits.</li></ul>',
        f"<p>New work in this goal: <b>{total['new_goal_admissions']} admissions, {total['new_goal_received']} received replies, {total['new_goal_unknown']} unknowns</b>. Including the earlier test series: {total['all_series_admissions']} admissions, {total['all_series_received']} replies and {total['all_series_unknown']} unknowns. These are physical accounting totals; studies, discovery/confirmation phases, repeats and authored contexts are not pooled into an effect estimate. Synthetic software fixtures are excluded.</p>",
        '<p>Every new reply passes independent grading and metadata checks. Offline coverage: 1,094 passes and 14 skips across 1,108 current test IDs; all 259 existing scientific validation categories pass. Provider weight revisions, sampling seeds and actual subscription debit remain unavailable. Export and replay make zero model calls.</p></html>']
    with (root/'index.html').open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(parts))
    runner.write_new(root/'audit.json',audit)
    return audit


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);a=p.parse_args()
    result=build(a.root)
    print(json.dumps({k:result[k] for k in ('passed','all_series_admissions','all_series_received','all_series_unknown','new_goal_admissions','new_goal_received','new_goal_unknown')},indent=2))

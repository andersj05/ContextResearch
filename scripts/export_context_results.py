"""Portable complete context-study readout; exact controlled records, no calls."""
import argparse
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.inspectable_repair import runner
from experiments.dependency_memory.rollback_pilot.records import digest,wire
from experiments.dependency_memory.dependency_slice import study as calibration
from experiments.dependency_memory.verified_context import probe
from experiments.dependency_memory.repository_context import study as repository
from experiments.dependency_memory.batched_context import study as grouped


def legacy_support_readme():
    return ('# Earlier inspectable phases\n\n'
        'This folder preserves the earlier exact-response export and its audit byte-for-byte. '
        'The current complete review, including later studies, is [one level up](../index.html).\n\n'
        'Open [all_results.html](all_results.html) for the retained phase-by-phase review, '
        '[all_results.json](all_results.json) for its controlled records, and [audit.json](audit.json) for its saved accounting.\n\n'
        'This support note was added to the portable bundle to resolve the legacy README link. '
        'It changes no model request, reply, score or original export file.\n')


class Records(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=True);self.values={};self.key=None;self.terminals={};self.terminal_key=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='pre' and 'data-call' in a:
            self.key=(a['data-call'],a['data-kind'])
            if self.key in self.values:raise ValueError('Duplicate rendered field')
            self.values[self.key]=''
        if tag=='pre' and 'data-terminal' in a:
            self.terminal_key=a['data-terminal']
            if self.terminal_key in self.terminals:raise ValueError('Duplicate rendered terminal')
            self.terminals[self.terminal_key]=''
    def handle_data(self,data):
        if self.key is not None:self.values[self.key]+=data
        if self.terminal_key is not None:self.terminals[self.terminal_key]+=data
    def handle_endtag(self,tag):
        if tag=='pre':self.key=None;self.terminal_key=None


def export(output,include_grouped=False):
    output=Path(output)
    if output.exists():raise ValueError('New readout directory required')
    base=ROOT/'experiments/dependency_memory/results'
    specifications=[('calibration',base/'dependency_slice_v2_2026-10-23','calibration',calibration.verify),
        ('recovery',base/'verified_context_2026-10-23','recovery',probe.verify),
        ('repository',base/'repository_context_2026-10-23','collection',repository.verify)]
    if include_grouped:specifications.append(('grouped',base/'batched_context_2026-10-23','collection',grouped.verify))
    groups={};physical={};sources={}
    for name,folder,phase,verify in specifications:
        manifest=runner.check_bundle(folder)
        verified=verify(folder,phase) if name=='calibration' else verify(folder)
        calls=runner.receipts(folder/phase);analysis=runner.read(folder/phase/'analysis.json')
        refs={identity:{'path':(folder/phase/'calls'/(identity+'.json')).relative_to(ROOT).as_posix(),
            'sha256':digest((folder/phase/'calls'/(identity+'.json')).read_bytes())} for identity in calls}
        audit_name='independent_replay.json' if name=='recovery' else 'independent_audit.json'
        independent=runner.read(folder/phase/audit_name)
        if independent.get('passed') is not True:raise ValueError('Independent replay required')
        groups[name]={'manifest_path':(folder/'manifest.json').relative_to(ROOT).as_posix(),
            'manifest_sha256':digest((folder/'manifest.json').read_bytes()),'model':manifest['model'],'effort':manifest['effort'],
            'analysis':analysis,'verification':verified,'independent_audit':independent,'calls':calls,'receipts':refs}
        if name=='grouped':
            groups[name]['terminals']=grouped.terminals(folder/phase)
            groups[name]['terminal_receipts']={identity:{'path':(folder/phase/'terminals'/(identity+'.json')).relative_to(ROOT).as_posix(),
                'sha256':digest((folder/phase/'terminals'/(identity+'.json')).read_bytes())} for identity in groups[name]['terminals']}
        for identity,c in calls.items():
            if identity in physical:raise ValueError('Physical call counted twice')
            physical[identity]=c;sources[identity]=refs[identity]
    disposition=runner.read(base/'dependency_slice_v2_2026-10-23/confirmation_disposition.json')
    if disposition['admissions']!=0 or groups['calibration']['analysis']['gate_passed'] is not False:raise ValueError('Failed parent disposition changed')
    data={'created_utc':runner.now(),'new_model_calls_by_export':0,'model':'gpt-5.6-luna','effort':'low',
        'physical_admissions_new_goal':len(physical),'received':sum(c['status']=='received' for c in physical.values()),
        'unknown':sum(c['status']=='unknown' for c in physical.values()),'groups':groups,'unperformed_confirmation':disposition,
        'shared_prefix_accounting':'Original32 calls appear once physically; recovery policy costs include that observed prefix. Effects from different studies are not pooled.',
        'limitations':'Authored library defects and controlled mutations in actual repository code, not natural production incidents; token volume is not dollars or actual subscription debit.'}
    profile_path=base/'literal_context_development_2026-10-23/profile.json'
    if include_grouped:
        data['offline_literal_profile']=runner.read(profile_path)
        data['unperformed_literal_only_plan']={'model_calls':0,'allocation_written':False,'protocol_path':'experiments/dependency_memory/literal_context/PROTOCOL.md','proposed_cap':192,
            'disposition':'Not launched after the byte-only audit; grouping/context tested separately. No planned request identity was admitted.'}
    output.mkdir(parents=True)
    runner.write_new(output/'all_results.json',data)
    for name,folder,_,_ in specifications:
        shutil.copyfile(folder/'manifest.json',output/(name+'_frozen_manifest.json'))
        if digest((output/(name+'_frozen_manifest.json')).read_bytes())!=groups[name]['manifest_sha256']:raise ValueError('Frozen manifest copy differs')
    if include_grouped:
        shutil.copyfile(profile_path,output/'offline_literal_profile.json')
        shutil.copyfile(ROOT/'experiments/dependency_memory/literal_context/PROTOCOL.md',output/'unperformed_literal_protocol.md')
    prior_hashes={};support_hashes={}
    for name in ('natural-derivation-2026-10-19','inspectable-results-2026-10-19','inspectable-prior-review-2026-10-19'):
        source=ROOT/'build'/name
        if not source.is_dir():raise ValueError('Prior complete readout missing: '+name)
        shutil.copytree(source,output/name)
        for path in (output/name).rglob('*'):
            if path.is_file():
                relative=path.relative_to(output/name);expected=source/relative
                if path.read_bytes()!=expected.read_bytes():raise ValueError('Prior export copy differs')
                prior_hashes[path.relative_to(output).as_posix()]=digest(path.read_bytes())
        note=output/name/'README.md'
        if name=='inspectable-prior-review-2026-10-19' and not note.exists():
            with note.open('x',encoding='utf-8',newline='\n') as f:f.write(legacy_support_readme())
            support_hashes[note.relative_to(output).as_posix()]=digest(note.read_bytes())
    r=groups['repository']['analysis'];p=groups['recovery']['analysis'];c=groups['calibration']['analysis']
    pct=lambda ratio:'unavailable' if ratio is None else f'{100*(1-ratio):.2f}%'
    headline=f'<p class="note"><b>Fresh repository test: full-first {r["correct"]["full"]}/32, sliced-first {r["correct"]["slice"]}/32.</b> Starting with selected source used {pct(r["aggregate_total_token_ratio"])} fewer total tokens, including all verification-driven repair calls. Frozen finite-cohort gate: <b>{"PASS" if r["candidate_gate_passed"] else "FAIL"}</b>.</p>'
    policy_table=''
    if include_grouped:
        b=groups['grouped']['analysis'];contrasts=b['contrasts'];main=contrasts['combined_vs_serial']
        call_counts={arm:sum(x['arm']==arm for x in groups['grouped']['calls'].values()) for arm in ('serial_full','batch_full','batch_slice')}
        headline=f'<p class="note"><b>Grouping independent repairs with selected source uses {pct(main["aggregate_total_token_ratio"])} fewer total tokens and {pct(main["aggregate_uncached_input_plus_output_ratio"])} fewer uncached-input-plus-output tokens than serial full-source repair.</b> All three policies pass 32/32 member suites and 20/20 whole jobs. Frozen engineering gate: <b>{"PASS" if b["candidate_gate_passed"] else "FAIL"}</b>.</p>'
        policy_table='<h2>The three-policy result</h2><p>Deliberate development reuse of the same 32 real-function controlled benchmark. Twelve pairs and eight singleton jobs; all contracts known up front. Every follow-up repair is included. No new-task confirmation or production-performance guarantee.</p><div class="table-scroll"><table><tr><th>Policy</th><th>Calls</th><th>Member suites</th><th>Whole jobs</th><th>Total tokens</th><th>Uncached input + output</th></tr>'
        for arm,label in (('serial_full','Serial, full source'),('batch_full','Grouped, full source'),('batch_slice','Grouped, selected source')):
            policy_table+=f'<tr><td>{label}</td><td>{call_counts[arm]}</td><td>{b["correct_members"][arm]}/32</td><td>{b["correct_whole_jobs"][arm]}/20</td><td>{b["total_tokens"][arm]:,}</td><td>{b["uncached_input_plus_output"][arm]:,}</td></tr>'
        policy_table+='</table></div>'
        policy_table+=f'<p>Grouping with full source alone saves {pct(contrasts["batching_with_full_source"]["aggregate_total_token_ratio"])} versus serial full source. Selecting source within grouped repair adds {pct(contrasts["context_with_batching"]["aggregate_total_token_ratio"])} relative to grouped full source. The combined effect is not attributed entirely to context removal.</p><h2>Earlier results and failed gates</h2>'
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>All Luna context-test results</title><style>body{font:17px/1.55 system-ui;max-width:1100px;margin:36px auto;padding:0 22px;background:#fbfcfa;color:#17252c}h1,h2,h3{line-height:1.25}table{width:100%;border-collapse:collapse;font-size:15px}td,th{text-align:left;padding:10px;border-bottom:1px solid #cbd5d7;overflow-wrap:anywhere}.table-scroll{overflow-x:auto}.note{background:#edf2ef;padding:16px;border-radius:8px}details{border:1px solid #cbd5d7;padding:12px;margin:10px 0;border-radius:7px}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef2f3;padding:14px;font:13px/1.5 ui-monospace,monospace;max-height:520px;overflow:auto}a{color:#155a84}input{padding:9px;width:min(90%,450px);margin:10px 0}.small{font-size:14px;color:#43535e}</style>',
        '<h1>All Luna context-test results</h1><p>October 23, 2026 · GPT-5.6 Luna · low · existing subscription</p>',
        headline,
        '<p>The 32 functions come from seven real repository modules, with explicitly authored small bugs. This tests a reusable source-context prototype on controlled repairs. It does not establish natural production-bug performance, novelty, native compaction, general equivalence or monetary savings.</p>',
        policy_table,
        '<table><tr><th>Study</th><th>Full / slice correct</th><th>Total tokens full / slice</th><th>Saving</th><th>Disposition</th></tr>',
        f'<tr><td>Original one-attempt calibration</td><td>12/16 · 12/16</td><td>{c["paired_known_total_tokens"]["full"]:,} / {c["paired_known_total_tokens"]["slice"]:,}</td><td>{pct(c["aggregate_total_token_ratio"])}</td><td>FAIL: three full-only outcomes exceed two; 256 requests never admitted</td></tr>',
        f'<tr><td>Posthoc recovery, including shared prefix</td><td>16/16 · 16/16</td><td>{p["known_total_tokens_including_prefix"]["full"]:,} / {p["known_total_tokens_including_prefix"]["slice"]:,}</td><td>{pct(p["aggregate_total_token_ratio"])}</td><td>Exploratory; nine new calls, not a new confirmation</td></tr>',
        f'<tr><td>Fresh real-function controlled repair</td><td>{r["correct"]["full"]}/32 · {r["correct"]["slice"]}/32</td><td>{r["total_tokens"]["full"]:,} / {r["total_tokens"]["slice"]:,}</td><td>{pct(r["aggregate_total_token_ratio"])}</td><td>{"PASS" if r["candidate_gate_passed"] else "FAIL"} finite-cohort candidate</td></tr></table>',
        f'<p>Fresh repository uncached input plus output: {r["uncached_input_plus_output"]["full"]:,} full / {r["uncached_input_plus_output"]["slice"]:,} slice ({pct(r["aggregate_uncached_input_plus_output_ratio"])} lower). Median paired total-token ratio: {r["median_paired_total_token_ratio"]}. Cached input and reasoning are subsets and are never added twice.</p>',
        f'<p>Physical calls in this goal: <b>{data["physical_admissions_new_goal"]} admissions, {data["received"]} replies, {data["unknown"]} unknowns</b>. Shared prefix counted once. Studies are not pooled into a quality effect.</p>',
        '<p><a href="all_results.json">Complete new results JSON</a> · <a href="natural-derivation-2026-10-19/index.html">All 1,700 natural-derivation admissions</a> · <a href="inspectable-results-2026-10-19/index.html">Every earlier pilot, repeated math test, natural-failure result and authored-frame probe</a> · <a href="inspectable-prior-review-2026-10-19/all_results.html">Earlier exact-response review</a></p>',
        '<p>Frozen protocols, all cases and reference source: <a href="calibration_frozen_manifest.json">calibration and all unperformed tasks</a> · <a href="recovery_frozen_manifest.json">recovery allocation</a> · <a href="repository_frozen_manifest.json">32-function repository allocation</a>. Large optional JSON downloads.</p>',
        '<h2>Reusable context tool</h2><p>From the repository, extract a named function and its local dependencies with the tested prototype:</p><pre>python scripts/source_context.py experiments/dependency_memory/rate_curve/polynomials.py evaluate</pre><p>It emits context text, source hash, byte counts and explicit fallback metadata. It keeps imports and module initialization, reads the full file to check revision, and does not retrieve imported implementations. Public verification and full-context escalation remain essential to the tested policy.</p>',
        '<h2>Fresh repository task results</h2><table><tr><th>Function task</th><th>Full score / attempts</th><th>Slice score / attempts</th><th>Full / slice tokens</th></tr>']
    for row in r['rows']:
        f,s=[row['conditions'][a] for a in ('full','slice')]
        parts.append(f'<tr><td>{escape(row["task_id"])}</td><td>{f["private_score"]} / {f["admissions"]}</td><td>{s["private_score"]} / {s["admissions"]}</td><td>{f["tokens"]:,} / {s["tokens"]:,}</td></tr>')
    parts+=['</table>']
    if include_grouped:
        parts+=['<h2>Grouping tool and all 20 grouped jobs</h2><pre>python scripts/batched_source_context.py experiments/dependency_memory/rate_curve/polynomials.py multiply primitive</pre>',
            '<p>The tool emits conservative groups, closure/context text and fallback metadata. It does not prove arbitrary Python independence or automatically verify an external project. The tested policy uses public verification and full-source escalation.</p>',
            '<p><a href="grouped_frozen_manifest.json">Frozen 20-job/216-admission allocation</a> · <a href="offline_literal_profile.json">Zero-model-call literal byte audit</a> · <a href="unperformed_literal_protocol.md">Unperformed literal-only model plan</a>. The byte audit removes 7,906 extra selected-source bytes; no separate literal-only model benefit is claimed.</p>']
        for row in b['rows']:
            parts.append('<details><summary>'+escape(row['job_id']+' · '+', '.join(row['roots']))+'</summary>')
            for arm in ('serial_full','batch_full','batch_slice'):
                condition=row['conditions'][arm];key=row['job_id']+'--'+arm
                parts.append(f'<h3>{arm}: {condition["admissions"]} calls, {condition["tokens"]:,} tokens, whole-job score {condition["whole_job_score"]}</h3><pre data-terminal="{key}">'+escape(json.dumps(groups['grouped']['terminals'][key],ensure_ascii=False,indent=2))+'</pre>')
            parts.append('</details>')
    parts+=['<h2>Every controlled task input and model output</h2><p>Open any record. Controlled task inputs, output strings, grades/public feedback and safe metadata are preserved. Fixed client instructions/configuration are bound by the protocols and source hashes; this is not an authentication-header or inaccessible-server transcript. The brief explanation is model output, not private reasoning.</p><input id="filter" type="search" aria-label="Filter call records" placeholder="Filter by function, condition or study">']
    readable={}
    for name,group in groups.items():
        parts.append('<h3>'+escape(name)+'</h3>')
        for identity,call in sorted(group['calls'].items()):
            label=name+' · '+identity+' · '+call['status']+' · '+('public-stage score '+str((call.get('public') or {}).get('score')) if name=='grouped' else 'suite score '+str((call.get('grade') or {}).get('score')))
            if name=='grouped':label+=' · '+', '.join(call['allowed_names'])
            parts.append('<details class="record"><summary>'+escape(label)+'</summary>')
            if call['status']=='received':
                try:value=json.loads(call['text'])
                except (ValueError,TypeError):value={}
                for key,title in (('answer','Readable model answer'),('explanation','Model brief explanation')):
                    if isinstance(value,dict) and isinstance(value.get(key),str):
                        kind='parsed-'+key;readable[identity,kind]=value[key]
                        parts.append(f'<h4>{title}</h4><pre data-call="{escape(identity,quote=True)}" data-kind="{kind}">{escape(value[key])}</pre>')
            for kind,value in (('request',call['request']),('response',call.get('text','UNKNOWN — no received response')),
                ('receipt',json.dumps({k:v for k,v in call.items() if k not in ('request','text')},ensure_ascii=False,indent=2))):
                parts.append(f'<h4>{escape(kind)}</h4><pre data-call="{escape(identity,quote=True)}" data-kind="{kind}">{escape(value)}</pre>')
            parts.append('</details>')
    parts+=['<h2>All unperformed confirmation tasks</h2><p>The original failed gate remains closed. Each of these 128 tasks has two never-admitted requests.</p><details><summary>Show all 128 planned dispositions</summary><pre>'+escape(json.dumps(disposition['planned_dispositions'],indent=2))+'</pre></details>',
        '<p class="small">Token counters cover experimental policy calls, including all follow-up repairs; development/design conversation cost and host compute are separate, and actual subscription debit is unavailable. Hand-selected/reused related functions, authored mutations and differential reference grading limit the result. Full source is still stored and read by the controller. Selection is file-local and has no general Python soundness guarantee.</p>',
        '<script>document.getElementById("filter").addEventListener("input",function(){let q=this.value.toLowerCase();document.querySelectorAll("details.record").forEach(d=>d.hidden=!d.querySelector("summary").textContent.toLowerCase().includes(q));});</script></html>']
    html='\n'.join(parts)
    with (output/'index.html').open('x',encoding='utf-8',newline='\n') as f:f.write(html)
    parsed=Records();parsed.feed(html)
    for identity,call in physical.items():
        if parsed.values.get((identity,'request'))!=call['request'] or parsed.values.get((identity,'response'))!=call.get('text','UNKNOWN — no received response'):raise ValueError('Rendered request/reply differs')
        receipt=json.loads(parsed.values[identity,'receipt'])
        if receipt!={k:v for k,v in call.items() if k not in ('request','text')}:raise ValueError('Rendered metadata differs')
    for key,value in readable.items():
        if parsed.values.get(key)!=value:raise ValueError('Readable answer/explanation differs')
    if len(parsed.values)!=3*len(physical)+len(readable):raise ValueError('Rendered record count differs')
    if include_grouped:
        if len(parsed.terminals)!=60:raise ValueError('Rendered terminal count differs')
        for key,value in groups['grouped']['terminals'].items():
            if json.loads(parsed.terminals[key])!=value:raise ValueError('Rendered terminal metadata differs')
    for name,group in groups.items():
        if len(group['calls'])!=len(group['receipts']):raise ValueError('Export omits a receipt')
    exported_files=['index.html','all_results.json']+[name+'_frozen_manifest.json' for name,_,_,_ in specifications]
    if include_grouped:exported_files+=['offline_literal_profile.json','unperformed_literal_protocol.md']
    audit={'passed':True,'created_utc':runner.now(),'new_model_calls':0,'physical_admissions':len(physical),
        'exact_requests_verified':len(physical),'exact_responses_verified':sum(c['status']=='received' for c in physical.values()),
        'exact_safe_metadata_verified':len(physical),'unperformed_requests':256,
        'readable_answers_verified':sum(kind=='parsed-answer' for _,kind in readable),
        'readable_explanations_verified':sum(kind=='parsed-explanation' for _,kind in readable),
        'terminal_artifacts_exactly_rendered':len(parsed.terminals),
        'source_sha256':digest(Path(__file__).read_bytes()),'files':{n:digest((output/n).read_bytes()) for n in exported_files},
        'receipts':sources,'unchanged_prior_export_files':prior_hashes,'generated_support_files':support_hashes}
    runner.write_new(output/'audit.json',audit)
    return {k:v for k,v in audit.items() if k not in ('receipts','unchanged_prior_export_files')}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--include-grouped',action='store_true');a=p.parse_args()
    print(json.dumps(export(a.output,a.include_grouped),indent=2))

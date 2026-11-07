"""Build a portable patch/quality/time/token report from saved Codex episodes."""
import argparse
import hashlib
import html
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'experiments/dependency_memory/results/codex_workflow_dev_2026-11-05'
LABELS = {'native': 'Normal Codex', 'context': 'Codex + context tool', 'context_group': 'Context tool + grouping advice'}


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def helper_observations(commands):
    observations = []
    for command in commands:
        observation = {'id':command['id'], 'exit_code':command['exit_code']}
        try:
            value = json.JSONDecoder().raw_decode(command['aggregated_output'].lstrip())[0]
            if isinstance(value,dict):
                observation.update({k:value[k] for k in ('roots','source_bytes','selected_bytes','fallback_reason') if k in value})
        except (ValueError,TypeError):
            pass
        observations.append(observation)
    return observations


def collect():
    manifest = read(RUN / 'manifest.json')
    continuation = read(RUN / 'continuation_manifest.json') if (RUN / 'continuation_manifest.json').exists() else {}
    blocked = set(continuation.get('retained_infrastructure_failures', []))
    rows = []
    for planned in manifest['schedule']:
        folder = RUN / 'episodes' / planned['id']
        if not (folder / 'result.json').exists():
            continue
        row = read(folder / 'result.json')
        patch = (folder / 'patch.diff').read_bytes()
        if hashlib.sha256(patch).hexdigest() != row['patch_sha256']:
            raise ValueError('Patch hash mismatch')
        row['patch'] = patch.decode('utf-8')
        row['grading'] = read(folder / 'grading.json')
        row['changes'] = read(folder / 'changes.json')
        row['infrastructure_failure'] = row['id'] in blocked
        row['helper_observations'] = helper_observations(row['helper_commands'])
        rows.append(row)
    totals = {}
    for arm in LABELS:
        selected = [r for r in rows if r['arm'] == arm]
        complete_usage = all(r.get('usage') is not None for r in selected)
        totals[arm] = {'episodes': len(selected), 'correct': sum(r['correctness'] for r in selected),
                       'known': sum(r['known_completion'] for r in selected),
                       'wall_seconds': sum(r['wall_seconds'] for r in selected) if all(r['wall_seconds'] is not None for r in selected) else None,
                       'recorded_wall_seconds': sum(r['wall_seconds'] for r in selected if r['wall_seconds'] is not None),
                       'missing_wall_times': sum(r['wall_seconds'] is None for r in selected),
                       'grading_seconds': sum(r['grading_seconds'] for r in selected),
                       'helper_commands': sum(len(r['helper_commands']) for r in selected),
                       'total_tokens': sum(r['usage']['total_tokens'] for r in selected) if complete_usage else None,
                       'uncached_input_plus_output': sum(r['usage']['uncached_input_plus_output'] for r in selected) if complete_usage else None}
    comparisons = {}
    eligible_tasks = [t['id'] for t in manifest['tasks'] if all(any(r['task_id'] == t['id'] and r['arm'] == arm and not r['infrastructure_failure'] for r in rows) for arm in LABELS)]
    for arm in ('context', 'context_group'):
        paired = []
        for task in manifest['tasks']:
            a = next((r for r in rows if r['task_id'] == task['id'] and r['arm'] == 'native'), None)
            b = next((r for r in rows if r['task_id'] == task['id'] and r['arm'] == arm), None)
            if a and b and task['id'] in eligible_tasks:
                paired.append((a, b))
        token_pairs = [(a, b) for a, b in paired if a.get('usage') and b.get('usage') and a['usage']['total_tokens']]
        comparisons[arm] = {'paired_tasks': len(paired),
                            'success_discordances': {'native_only': sum(a['correctness'] and not b['correctness'] for a,b in paired),
                                                    'treatment_only': sum(b['correctness'] and not a['correctness'] for a,b in paired)},
                            'median_paired_time_ratio': median(b['wall_seconds']/a['wall_seconds'] for a,b in paired if a['wall_seconds'] and b['wall_seconds'] is not None) if paired else None,
                            'median_paired_token_ratio': median(b['usage']['total_tokens']/a['usage']['total_tokens'] for a,b in token_pairs) if token_pairs else None}
    coding_totals = {}
    for arm in LABELS:
        selected = [r for r in rows if r['task_id'] in eligible_tasks and r['arm'] == arm]
        coding_totals[arm] = {'tasks':len(selected), 'correct':sum(r['correctness'] for r in selected),
                              'wall_seconds':sum(r['wall_seconds'] for r in selected) if all(r['wall_seconds'] is not None for r in selected) else None,
                              'total_tokens':sum(r['usage']['total_tokens'] for r in selected) if all(r['usage'] is not None for r in selected) else None,
                              'uncached_input_plus_output':sum(r['usage']['uncached_input_plus_output'] for r in selected) if all(r['usage'] is not None for r in selected) else None}
    calibration = [read(p) for p in sorted((RUN / 'calibration').glob('*/execution.json'))]
    return {'manifest': manifest, 'rows': rows, 'totals': totals, 'comparisons': comparisons,
            'coding_comparison_task_ids':eligible_tasks, 'coding_totals':coding_totals,
            'infrastructure_failure_ids':sorted(blocked),
            'calibration': calibration, 'complete': len(rows) == 15,
            'audit': read(RUN / 'independent_audit.json') if (RUN / 'independent_audit.json').exists() else None}


def number(value):
    return 'Unknown' if value is None else f'{value:,.0f}'


def seconds(value):
    if value is None:
        return 'Unknown'
    return f'{value/60:.1f} min' if value >= 60 else f'{value:.1f} s'


def patch_html(patch):
    return ''.join('<span class="' + ('add' if line.startswith('+') else 'del' if line.startswith('-') else 'loc' if line.startswith('@@') else '') + '">' + html.escape(line) + '</span>' for line in patch.splitlines())


def export(output):
    output = Path(output).resolve()
    if not output.is_relative_to((ROOT / 'build').resolve()):
        raise ValueError('Generated previews must stay under build/')
    data = collect()
    output.parent.mkdir(parents=True, exist_ok=True)
    (output.parent / 'patches').mkdir(exist_ok=True)
    (output.parent / 'prompts').mkdir(exist_ok=True)
    summary_rows = ''
    for arm, total in data['totals'].items():
        summary_rows += '<tr><th>' + LABELS[arm] + '</th><td>' + f"{total['correct']}/{total['episodes']}" + '</td><td>' + seconds(total['wall_seconds']) + '</td><td>' + number(total['total_tokens']) + '</td><td>' + number(total['uncached_input_plus_output']) + '</td><td>' + str(total['helper_commands']) + '</td></tr>'
    sections = []
    for task in data['manifest']['tasks']:
        cards = []
        for arm in LABELS:
            row = next((r for r in data['rows'] if r['task_id'] == task['id'] and r['arm'] == arm), None)
            if not row:
                cards.append('<article><h3>' + LABELS[arm] + '</h3><p>Not completed.</p></article>')
                continue
            filename = row['id'] + '.diff'
            (output.parent / 'patches' / filename).write_text(row['patch'], encoding='utf-8', newline='')
            (output.parent / 'prompts' / (row['id'] + '.txt')).write_bytes((RUN / 'episodes' / row['id'] / 'prompt.txt').read_bytes())
            usage = row.get('usage') or {}
            counts = row.get('test_counts') or {}
            state = 'Infrastructure blocked' if row['infrastructure_failure'] else 'Pass' if row['correctness'] else 'Fail / incomplete'
            failure_list = [c['name'] for c in row['grading'].get('cases', []) if c['status'] in ('failure','error')]
            failure_text = '<p class="failure">' + html.escape('\n'.join(failure_list)) + '</p>' if failure_list else ''
            helper_note = 'Helper not used.' if not row['helper_commands'] else f"{len(row['helper_commands'])} recorded helper command(s); {sum(h['exit_code']==0 for h in row['helper_commands'])} returned success."
            fallbacks = [h for h in row['helper_observations'] if h.get('fallback_reason')]
            if fallbacks:
                helper_note += ' Full-source fallback observed: ' + ', '.join(h['fallback_reason'].replace('_',' ') for h in fallbacks) + '.'
            cards.append(f'''<article><h3>{LABELS[arm]}</h3><div class="badge {'pass' if row['correctness'] else 'fail'}">{state}</div>
<dl><dt>Agent time</dt><dd>{seconds(row['wall_seconds'])}</dd><dt>Reported tokens</dt><dd>{number(usage.get('total_tokens'))}</dd>
<dt>Input / cached input</dt><dd>{number(usage.get('input_tokens'))} / {number(usage.get('cached_input_tokens'))}</dd>
<dt>Output / reasoning subset</dt><dd>{number(usage.get('output_tokens'))} / {number(usage.get('reasoning_output_tokens'))}</dd>
<dt>Independent tests</dt><dd>{counts.get('passed','?')} passed; {counts.get('failure',0)} failed; {counts.get('error',0)} errors; {counts.get('skipped',0)} skipped</dd>
<dt>Shell / helper commands</dt><dd>{row['command_count']} / {len(row['helper_commands'])}</dd></dl><p class="helper-note">{html.escape(helper_note)}</p>{failure_text}
<p><a href="patches/{filename}" download>Download actual patch</a> · <a href="prompts/{row['id']}.txt">Exact prompt</a></p>
<details open><summary>Patch · {len(row['changed_paths'])} files</summary><pre class="diff">{patch_html(row['patch']) or 'No file changes.'}</pre></details>
<details><summary>Agent's final answer</summary><pre>{html.escape(row['final_message'])}</pre></details>
<details><summary>Independent test output</summary><pre>{html.escape(row['grading']['stdout'])}</pre></details>
<details><summary>Helper commands and observed output</summary><pre>{html.escape(json.dumps(row['helper_commands'],indent=2))}</pre></details></article>''')
        sections.append(f'''<section class="task" id="{task['id']}"><div class="task-title"><span>{task['id'].upper()} · {html.escape(task['repo'])}</span><h2>{html.escape(task['title'])}</h2><a href="{html.escape(task['url'])}">Upstream issue / change</a></div>
<details><summary>Issue description shared by all agents</summary><p>{html.escape(task['prompt'])}</p><p>Starting commit: <code>{task['base']}</code></p></details><div class="cards">{''.join(cards)}</div></section>''')
    audit = 'Saved patch grades independently reproduced.' if data['audit'] and data['audit'].get('passed') else 'Independent replay not yet complete.'
    calibration_tokens = sum((r.get('usage') or {}).get('total_tokens', 0) for r in data['calibration'])
    navigation = ''.join(f'<a href="#{t["id"]}">{t["id"].upper()}</a>' for t in data['manifest']['tasks'])
    document = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Codex workflow development comparison</title>
<style>:root{color-scheme:light;--ink:#172a3a;--muted:#526573;--line:#d4e0e5;--paper:#fff;--accent:#0b766b}*{box-sizing:border-box}body{margin:0;background:#edf3f5;color:var(--ink);font:15px/1.55 system-ui,sans-serif}main{max-width:1600px;margin:auto;padding:40px 28px}header{max-width:1000px}h1{font-size:clamp(28px,4vw,48px);line-height:1.12;letter-spacing:-1px;margin:14px 0}h2{font-size:25px;margin:7px 0}h3{font-size:19px;margin:0 0 12px}p{max-width:100ch}a{color:#096e79}nav{display:flex;gap:12px;margin:20px 0}nav a{padding:7px 14px;border:1px solid var(--line);border-radius:8px;text-decoration:none;background:white}.eyebrow,.task-title>span{font-size:12px;letter-spacing:1.3px;font-weight:750;text-transform:uppercase;color:var(--accent)}.notice{border-left:4px solid #d18b29;padding:15px 20px;background:#fff7e7;border-radius:5px}.table-wrap{overflow:auto;background:white;border:1px solid var(--line);border-radius:12px;margin:24px 0}table{width:100%;border-collapse:collapse;white-space:nowrap}th,td{text-align:right;padding:14px 18px;border-bottom:1px solid var(--line)}th:first-child{text-align:left}thead{background:#e3eeee;font-size:12px}.task{padding-top:25px;margin:28px 0;border-top:2px solid #bbcfd6;scroll-margin-top:10px}.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:18px 0}article{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:18px;min-width:0}.badge{display:inline-block;padding:4px 11px;border-radius:30px;font-weight:700;font-size:12px}.pass{background:#dcefe3;color:#145336}.fail{background:#fde2df;color:#8e2d26}dl{display:grid;grid-template-columns:1fr 1fr;gap:7px;font-size:12px}dt{color:var(--muted)}dd{margin:0;text-align:right;font-variant-numeric:tabular-nums}pre{font:12px/1.55 ui-monospace,Consolas,monospace;overflow:auto;max-height:620px;background:#f4f7f8;padding:12px;border-radius:6px;tab-size:4}.diff{white-space:pre;min-height:180px}.diff span{display:block;min-height:1.55em;white-space:pre}.diff .add{background:#e0f1e4;color:#15542e}.diff .del{background:#fde6e3;color:#8b302a}.diff .loc{background:#e3ecf6;color:#2b567b}details{margin-top:12px}summary{cursor:pointer;font-weight:650;font-size:13px}.failure{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px;color:#8e2d26}.foot{font-size:12px;color:var(--muted);margin-top:30px}@media(max-width:1000px){.cards{grid-template-columns:1fr}main{padding:24px 16px}}</style><main>'''
    coding_rows = ''.join('<tr><th>'+LABELS[arm]+'</th><td>'+str(t['correct'])+'/'+str(t['tasks'])+'</td><td>'+seconds(t['wall_seconds'])+'</td><td>'+number(t['total_tokens'])+'</td><td>'+number(t['uncached_input_plus_output'])+'</td></tr>' for arm,t in data['coding_totals'].items())
    ratios = '<ul>' + ''.join('<li>'+LABELS[arm]+': median task-paired time '+f"{r['median_paired_time_ratio']:.2f}×"+'; reported tokens '+f"{r['median_paired_token_ratio']:.2f}×"+' normal Codex.</li>' for arm,r in data['comparisons'].items() if r['median_paired_time_ratio'] is not None and r['median_paired_token_ratio'] is not None) + '</ul>'
    incident = '<p><strong>Two attempts were blocked by checkout permissions.</strong> Both treatment runs on DEV5 made no changes. They remain below and were never retried. Only the other four tasks can supply a three-way coding comparison. One blocked run has missing client wall time after the admission controller was stopped. The remaining runs used fresh copies and an offline access check before admission.</p>' if data['infrastructure_failure_ids'] else ''
    interpretation = '<p class="notice"><strong>The helper\'s practical benefit remains unproven.</strong> The context-only arm never used a reduced source view: three working runs skipped the helper, and one received the full module. No run invoked the grouping command. The lower totals describe these configurations; they do not demonstrate that selection or grouping caused the savings.</p>' if data['complete'] else ''
    document += f'''<header><div class="eyebrow">ContextResearch · November 5, 2026</div><h1>Does the context helper improve an actual coding workflow?</h1><p>Five historical bug fixes. Three configurations of the installed Codex CLI. Inspect the actual patches and independent test results below.</p><p><strong>{len(data['rows'])}/15 episodes recorded.</strong> {html.escape(audit)} Model: {data['manifest']['model']}, {data['manifest']['effort']} effort.</p></header>
<div class="notice">This is a five-task development pilot, not a general performance guarantee. All methods may read full files and edit multiple functions together. Tokens are reported usage, not measured subscription charges. Reference and evaluator directories were denied to coding agents; the preview-access caveat below limits the isolation claim.</div>
{incident}{interpretation}<h2>Completed tasks with working checkout access</h2><p>Paired comparison across {len(data['coding_comparison_task_ids'])} tasks completed by all three configurations. Test failures, if any, still count.</p>
<div class="table-wrap"><table><thead><tr><th>Configuration</th><th>Correct tasks</th><th>Total agent time</th><th>Reported tokens</th><th>Uncached input + output</th></tr></thead><tbody>{coding_rows}</tbody></table></div>{ratios}
<h2>All allocated attempts</h2><div class="table-wrap"><table><thead><tr><th>Configuration</th><th>Correct tasks</th><th>Total agent time</th><th>Reported tokens</th><th>Uncached input + output</th><th>Helper commands</th></tr></thead><tbody>{summary_rows}</tbody></table></div><nav>{navigation}</nav>{''.join(sections)}
<div class="foot"><p>All attempts count, including failures. Time includes agent search, tool use and its own tests; independent grading and development/setup work are separate. Correctness uses the declared trusted test roots; it is not a proof of every repository behavior. Cached-input and reasoning-output counts are subsets. Three infrastructure calibration episodes used {number(calibration_tokens)} reported tokens and are excluded from the paired comparison. Calibration failures remain in the saved evidence.</p><p>Access caveat: a partial DEV5 report was briefly outside the denied paths during DEV4/native and DEV4/grouping. It was moved inside the evaluator boundary before the next admission. This is an access-contract gap even if no read appears in the recorded actions. The audit checks those actions and does not prove inaccessible provider behavior.</p><p>Raw result directory: experiments/dependency_memory/results/codex_workflow_dev_2026-11-05. <a href="summary.json">Download comparison data</a>.</p></div></main></html>'''
    output.write_text(document, encoding='utf-8')
    summary = {k:v for k,v in data.items() if k not in ('rows','manifest')}
    summary['rows'] = [{k:r[k] for k in ('id','task_id','arm','correctness','wall_seconds','usage','test_counts','changed_paths','helper_observations','infrastructure_failure')} for r in data['rows']]
    (output.parent / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    return {'path': str(output), 'episodes': len(data['rows']), 'complete': data['complete']}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, default=ROOT / 'build/codex-workflow/grading/review-report/index.html')
    p.add_argument('--serve', action='store_true')
    p.add_argument('--port', type=int, default=8768)
    args = p.parse_args()
    print(json.dumps(export(args.output), indent=2))
    if args.serve:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), partial(SimpleHTTPRequestHandler, directory=str(args.output.resolve().parent)))
        print(f'Open http://127.0.0.1:{args.port}/', flush=True)
        server.serve_forever()

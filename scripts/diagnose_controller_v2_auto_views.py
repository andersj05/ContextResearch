"""Post hoc forced-auto source selection diagnostic; never a coding outcome.

Uses reconstructed initial requests and changes only the detail request to auto.
Run with the recorded actor Python to preserve source indexing behavior.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from experiments.dependency_memory.context_controller_v2.config import RUN,WORK
from experiments.dependency_memory.context_controller_v2.controller import select
from experiments.dependency_memory.context_controller_v2.grading import runtime_metadata
from experiments.dependency_memory.code_navigation.nav import Index,encode
from experiments.dependency_memory.codex_workflow.acquire import extract
from replay_controller_v2_choices import ranges,source_is_exact


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    manifest=read(RUN/'manifest.json');actual=read(RUN/'choice_replay.json')
    if not actual['all_eligible_actual_choices_reproduced'] or not actual['all_eligible_source_exact']:
        raise ValueError('Actual-request replay and source fidelity must pass first')
    if not all((RUN/'episodes'/r['id']/'result.json').exists() for r in manifest['schedule']):
        raise ValueError('Complete primary collection required')
    tasks={t['id']:t for t in manifest['tasks']}
    schedule={r['id']:r for r in manifest['schedule']}
    indices={};records=[]
    for original in actual['records']:
        if not original['eligible']:
            records.append(dict(id=original['id'],eligible=False,reason=original['reason']))
            continue
        request=original['request']
        if request['start_line'] is not None:
            records.append(dict(id=original['id'],eligible=False,reason='Continuation is outside the auto diagnostic'))
            continue
        task_id=schedule[original['id']]['task_id']
        if task_id not in indices:
            folder=WORK/'auto-view-diagnostic'/'source-only'/task_id
            if not folder.exists():
                extract(RUN/'source_archives'/(task_id+'.tar.gz'),folder)
                runtime_metadata(tasks[task_id],folder)
            indices[task_id]=Index(folder)
        index=indices[task_id]
        saved=request['receipt']
        if index.snapshot!=saved['snapshot_sha256']:
            raise ValueError('Base snapshot changed: '+original['id'])
        if request.get('index') is not None:
            index.enumeration=request['index']['enumeration']
            index.index_seconds=request['index']['seconds']
            if index.envelope('context')['index']!=request['index']:
                raise ValueError('Index envelope changed: '+original['id'])
        outputs={};faithful=True;within_budget=True
        for mode in ('reader','quality','cost'):
            packet,receipt=select(index,saved['roots'],request['question'],mode,
                                  request['max_bytes'],saved['state_before'],None,'auto')
            source=[item for item in packet['items'] if 'text' in item]
            exact=all(source_is_exact(index.root,item) for item in source)
            faithful=faithful and exact
            bounded=len(encode(packet))<=request['max_bytes']
            within_budget=within_budget and bounded
            outputs[mode]=dict(view=receipt['view'],response_bytes=len(encode(packet)),
                source_bytes=sum(len(item['text'].encode()) for item in source),
                source_ranges=ranges(packet),selected_views=receipt.get('selected_views',[]),
                omitted_evidence_score=receipt.get('uncovered_evidence_score'),
                optimizer_states=receipt['optimizer_states'],exact_source_fidelity=exact,
                within_budget=bounded)
        records.append(dict(id=original['id'],task_id=task_id,eligible=True,
            original_detail=request['detail'],max_bytes=request['max_bytes'],
            question=request['question'],roots=saved['roots'],views=outputs,
            exact_source_fidelity=faithful,within_budget=within_budget,
            quality_changes_source_vs_cost=outputs['quality']['source_ranges']!=outputs['cost']['source_ranges'],
            quality_changes_source_vs_reader=outputs['quality']['source_ranges']!=outputs['reader']['source_ranges']))
    eligible=[r for r in records if r['eligible']]
    report=dict(kind='Post hoc forced-auto source diagnostic; no model calls or repair outcomes',
        motivation='Initial live reads used explicit full source, bypassing the automatic selector. This asks what auto would return for the reconstructed roots, questions and budgets.',
        changed_input='detail=auto, with original roots, question, max_bytes and recorded prior helper state; exclude continuations',
        python=sys.version,manifest_sha256=digest(RUN/'manifest.json'),
        plan_sha256=digest(RUN/'AUTO_VIEW_DIAGNOSTIC_PLAN.md'),
        actual_choice_replay_sha256=digest(RUN/'choice_replay.json'),
        script_sha256=digest(Path(__file__)),
        eligible=len(eligible),records=records,
        quality_modes=dict(Counter(r['views']['quality']['view'] for r in eligible)),
        quality_view_types=dict(Counter(v['view'] for r in eligible for v in r['views']['quality']['selected_views'] if v['view']!='deferred')),
        quality_deferred_candidates=sum(v['view']=='deferred' for r in eligible for v in r['views']['quality']['selected_views']),
        quality_changes_source_vs_cost=sum(r['quality_changes_source_vs_cost'] for r in eligible),
        quality_changes_source_vs_reader=sum(r['quality_changes_source_vs_reader'] for r in eligible),
        all_exact_source=all(r['exact_source_fidelity'] for r in eligible),
        all_within_budget=all(r['within_budget'] for r in eligible),
        limits=['Requests come from inspected development trajectories; no fresh task or model evidence.',
                'Forced-auto outputs were not shown to the coding actors.',
                'Source differences and byte counts do not identify correctness, tokens, time or dollars saved.'])
    (RUN/'auto_view_diagnostic.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('eligible','quality_modes','quality_view_types','quality_changes_source_vs_cost','quality_changes_source_vs_reader','all_exact_source','all_within_budget')},indent=2))
    if not eligible or not report['all_exact_source'] or not report['all_within_budget']:
        raise SystemExit(1)


if __name__=='__main__':run()

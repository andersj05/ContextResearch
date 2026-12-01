"""Fail-closed assembly of the final execution manifest from completed receipts."""
import json
from pathlib import Path
from .environment import ROOT,RUN,STAGING,save
from .runner import digest
from .tasks import COHORT,OLD


def assemble_controls():
    # Explicitly named compatibility continuations; never search for a favorable run.
    chosen={}
    for t in COHORT:
        for condition in ('public','base','reference'):
            key=t['identity']+'-'+condition
            if t['identity'].startswith('markdown'):attempt='restored'
            else:attempt='scopefix'
            if key=='markdown-1678-base':attempt='basewatchdog'
            if key=='humanize-471-public':attempt='owncontainer'
            if key.startswith('cachetools'):attempt='cacheonly'
            path=RUN/('task-controls-'+attempt)/key/'record.json'
            record=json.loads(path.read_text())
            if record['passed'] is not True or record.get('execution_scope','actor_profile')!='actor_profile':
                raise ValueError('Actor control not qualified: '+str(path))
            chosen[key]=str(path)
    return chosen


def main():
    smoke=json.loads((RUN/'smoke-rebuild-02/analysis.json').read_text())
    if not smoke['connection_observed'] or not smoke['grade']['quality_passed'] or not smoke['grade']['all_case_outcomes_match']:
        raise ValueError('Separate smoke did not pass')
    controls=assemble_controls()
    boundary=json.loads((RUN/'boundary-summary.json').read_text())
    if not boundary['passed'] or boundary['identities']!=64 or boundary['roles_checked']!=112:
        raise ValueError('Boundary qualification incomplete')
    validation=json.loads((RUN/'validation.json').read_text())
    if validation.get('passed') is not True:raise ValueError('Integration validation incomplete')
    prompts=json.loads((RUN/'prompt-review.json').read_text())
    if not prompts.get('passed') or len(prompts['tasks'])!=8:raise ValueError('Prompt review incomplete')
    prepared=json.loads((RUN/'qualified-episodes.json').read_text())
    bindings=dict(prepared['bindings_sha256'])
    paths=[Path(__file__).parent,*[ROOT/'experiments/dependency_memory'/p for p in
        ('navigation_mcp','navigation_mcp_smoke','code_navigation','context_controller_v2','decision_tools','codex_workflow','shared_state','native_tool_transfer','rollback_pilot','mcp_policy_transfer')]]
    for folder in paths:
        for p in folder.rglob('*.py'):bindings[str(p.resolve())]=digest(p)
    for folder in (STAGING/'task-runtime-v2',STAGING/'model-smoke-01/runtime'):
        for p in folder.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':bindings[str(p.resolve())]=digest(p)
    for p in [RUN/'client-metadata.json',RUN/'qualified-episodes.json',RUN/'boundary-summary.json',RUN/'validation.json',RUN/'prompt-review.json',
              RUN/'smoke-rebuild-02/analysis.json',Path(__file__).parent/'AMENDMENT.md',
              ROOT/'experiments/dependency_memory/results/mcp_policy_transfer_design_2026-11-16/design_manifest.json',
              *map(Path,controls.values())]:bindings[str(p.resolve())]=digest(p)
    design=json.loads((ROOT/'experiments/dependency_memory/results/mcp_policy_transfer_design_2026-11-16/design_manifest.json').read_text())
    for p,h in design['bindings_sha256'].items():
        if digest(ROOT/p)!=h:raise ValueError('Original design binding drift: '+p)
        bindings[str((ROOT/p).resolve())]=h
    client=json.loads((RUN/'client-metadata.json').read_text());bindings[client['executable']]=client['sha256']
    # Trusted saved test controls and their drivers are evaluator inputs too.
    for t in COHORT:
        for condition in ('public','base','reference'):
            saved=OLD/'qualification'/(t['control_prefix']+'-'+condition)
            record=json.loads((saved/'grade.json').read_text())
            for p in (saved/'grade.json',saved/'cases.json'):bindings[str(p.resolve())]=digest(p)
            for p in (Path(record['cwd'])/'tests').rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':bindings[str(p.resolve())]=digest(p)
    manifest={'ready':True,'gates':{k:True for k in ('smoke','actor_boundaries','all_task_controls','prompts_reviewed','analysis_tests','runner_tests','repository_checks','model_available')},
        'authorization':'User explicitly authorized remaining preparation and all model runs on November 16, 2026.',
        'episodes':prepared['episodes'],'bindings_sha256':bindings,'control_receipts':controls,'model_revision':None,'sampling_seed':None,'subscription_debit':None}
    save(RUN/'launch-manifest.json',manifest)
    print(json.dumps({'ready':True,'identities':64,'bindings':len(bindings)}))


if __name__=='__main__':main()

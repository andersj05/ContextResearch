"""Freeze the approved exact allocation after all compatibility gates pass."""
import hashlib,json
from pathlib import Path
from .adopt import OUT,NOTICE,EXPRESSION,excluded
from ..launch_2026_11_16.environment import ROOT,RUN,STAGING,save
from ..launch_2026_11_16.runner import digest,snapshot,verify
from ..launch_2026_11_16.tasks import COHORT,OLD,prompt
from ...navigation_mcp_smoke import workflow


def controls():
    paths=[]
    for task in COHORT:
        identity=task['identity']
        for condition in ('public','base','reference'):
            if identity.startswith('boltons'):attempt='boltonevaluator'
            elif identity.startswith('markdown'):attempt='basewatchdog' if identity=='markdown-1678' and condition=='base' else 'restored'
            elif identity.startswith('cachetools'):attempt='cacheonly'
            else:attempt='owncontainer' if identity=='humanize-471' and condition=='public' else 'scopefix'
            path=RUN/('task-controls-'+attempt)/(identity+'-'+condition)/'record.json';record=json.loads(path.read_text())
            scope=record.get('execution_scope','actor_profile')
            if not record['passed'] or scope!=('trusted_evaluator_only' if identity.startswith('boltons') else 'actor_profile'):
                raise ValueError('Full fixed control failed: '+str(path))
            paths.append(path)
        if identity.startswith('boltons'):
            path=OUT/'public-controls'/(identity+'.json');r=json.loads(path.read_text())
            saved=json.loads((OLD/'qualification'/(task['control_prefix']+'-public')/'cases.json').read_text())
            expected=[x['name'] for x in saved['cases'] if excluded(x['name'])]
            if not r['passed'] or r['execution_scope']!='approved_actor_public_subset' or r['excluded_cases']!=expected or len(expected)!=12:
                raise ValueError('Approved public subset differs')
            paths.append(path)
    return paths


def main():
    smoke_root=RUN/'compatibility-smoke-02';smoke=json.loads((smoke_root/'analysis.json').read_text())
    auth=json.loads((smoke_root/'execution-authorization.json').read_text())
    if not auth['authorized'] or auth['boltons_answer']!='Adopt the checked amendment and run (Recommended)':raise ValueError('Amendment approval absent')
    if not (smoke['connection_observed'] and smoke['complete_native_accounting'] and smoke['grade']['quality_passed'] and smoke['grade']['all_case_outcomes_match']):raise ValueError('Smoke did not pass')
    for name in ('manifest.json','adapter-bindings.json','execution-authorization.json'):
        if workflow.unchanged(json.loads((smoke_root/name).read_text())['bindings_sha256']):raise ValueError('Smoke binding drift')
    qualification=json.loads((OUT/'qualification.json').read_text())
    if not qualification['passed'] or qualification['boundary_checks']!=112:raise ValueError('Qualification incomplete')
    validation=json.loads((OUT/'validation.json').read_text())
    if not validation['passed']:raise ValueError('New adapter checks incomplete')
    prepared=json.loads((OUT/'qualified.json').read_text());episodes=prepared['episodes'];bindings=dict(prepared['bindings_sha256'])
    scheduled=json.loads((ROOT/'experiments/dependency_memory/mcp_policy_transfer/design_2026-11-16/SCHEDULE.json').read_text())['identities']
    if len(episodes)!=64 or [{k:s[k] for k in scheduled[0]} for s in episodes]!=scheduled:raise ValueError('Schedule drift')
    for spec in episodes:
        expected=prompt(spec['task'],spec['arm'],STAGING/'task-runtime-v2/Scripts/python.exe')
        if spec['task'].startswith('boltons'):expected=expected.replace('The trusted evaluation',NOTICE+'\nThe trusted evaluation')
        if Path(spec['prompt_path']).read_text(encoding='utf-8')!=expected:raise ValueError('Prompt drift')
        cfg=json.loads((Path(spec['source'])/'.pilot/test-config.json').read_text())
        if spec['task'].startswith('boltons') and cfg['arguments'][-2:]!=['-k',EXPRESSION]:raise ValueError('Public subset not installed')
        if hashlib.sha256(json.dumps(snapshot(spec['source']),sort_keys=True).encode()).hexdigest()!=spec['source_snapshot_sha256']:raise ValueError('Actor source drift')
    control_paths=controls()
    for name in ('navigation_mcp','navigation_mcp_smoke','code_navigation','context_controller_v2','decision_tools','codex_workflow','shared_state','native_tool_transfer','rollback_pilot','mcp_policy_transfer'):
        for path in (ROOT/'experiments/dependency_memory'/name).rglob('*.py'):bindings[str(path.resolve())]=digest(path)
    for folder in (STAGING/'task-runtime-v2',STAGING/'model-smoke-01/runtime',STAGING/'model-smoke-02/runtime'):
        for path in folder.rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix!='.pyc':bindings[str(path.resolve())]=digest(path)
    for task in COHORT:
        for condition in ('public','base','reference'):
            saved=OLD/'qualification'/(task['control_prefix']+'-'+condition);grade=json.loads((saved/'grade.json').read_text())
            for path in [saved/'grade.json',saved/'cases.json',*[p for p in (Path(grade['cwd'])/'tests').rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc']]:
                bindings[str(path.resolve())]=digest(path)
    design_path=ROOT/'experiments/dependency_memory/results/mcp_policy_transfer_design_2026-11-16/design_manifest.json'
    for p,h in json.loads(design_path.read_text())['bindings_sha256'].items():
        if digest(ROOT/p)!=h:raise ValueError('Original design drift: '+p)
        bindings[str((ROOT/p).resolve())]=h
    paths=[*control_paths,design_path,RUN/'client-metadata.json',RUN/'validation.json',RUN/'source-inventory.json',
        OUT/'qualified.json',OUT/'qualification.json',OUT/'validation.json',smoke_root/'analysis.json',smoke_root/'execution-authorization.json',
        Path(__file__).parent/'ADOPTION.md',Path(__file__).parent/'EXECUTION_NOTES.md']
    for path in paths:bindings[str(path.resolve())]=digest(path)
    client=json.loads((RUN/'client-metadata.json').read_text());bindings[client['executable']]=client['sha256']
    manifest={'ready':True,'gates':{k:True for k in ('smoke','actor_boundaries','all_task_controls','prompts_reviewed','analysis_tests','runner_tests','repository_checks','model_available')},
        'authorization':'User explicitly adopted both compatibility amendments and authorized the 64 runs on November 16, 2026.',
        'episodes':episodes,'bindings_sha256':bindings,'control_receipts':[str(p) for p in control_paths],
        'model_revision':None,'sampling_seed':None,'subscription_debit':None,'combined_maximum_native_minutes':650}
    verify(manifest);save(RUN/'launch-manifest.json',manifest)
    print(json.dumps({'ready':True,'identities':64,'bindings':len(bindings),'full_controls':24,'approved_public_controls':2}))


if __name__=='__main__':main()

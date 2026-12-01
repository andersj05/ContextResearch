import base64,csv,hashlib,json,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.environment import ROOT,RUN,save
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.tasks import COHORT
from experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.runner import snapshot,digest

design=ROOT/'experiments/dependency_memory/results/mcp_policy_transfer_design_2026-11-16/design_manifest.json'
design_bindings=json.loads(design.read_text())['bindings_sha256']
assert all(digest(ROOT/p)==h for p,h in design_bindings.items())
checked={}
for label,path in [('original_smoke',RUN/'smoke-rebuild-02/manifest.json'),('proposed_smoke',RUN/'compatibility-smoke-02/manifest.json'),
                   ('original_adapter',RUN/'adapter-bindings.json'),('proposed_adapter',RUN/'compatibility-smoke-02/adapter-bindings.json')]:
    bindings=json.loads(path.read_text())['bindings_sha256']
    bad=[p for p,h in bindings.items() if not Path(p).is_file() or digest(p)!=h]
    assert not bad,(label,bad);checked[label]={'bindings':len(bindings),'unchanged':True}
prepared=json.loads((RUN/'configured-episodes.json').read_text());inventories=[]
for task in COHORT:
    spec=next(s for s in prepared['episodes'] if s['task']==task['identity']);files=snapshot(spec['source'])
    files={p:base64.b64decode(v) for p,v in files.items() if not p.startswith(('.pilot/','.qualification/'))}
    python={p:v for p,v in files.items() if p.endswith('.py')}
    production={p:v for p,v in files.items() if Path(p).parts[0]==task['source_root']}
    inventories.append({'task':task['identity'],'materialized_files':len(files),'materialized_bytes':sum(map(len,files.values())),
        'python_files':len(python),'python_bytes':sum(map(len,python.values())),
        'production_files':len(production),'production_bytes':sum(map(len,production.values()))})
save(RUN/'source-inventory.json',{'scope':'Before efficacy admission; actor-visible materialization excluding .pilot/.qualification, Git and scratch/cache files. Bytes are not tokens. Descriptive only; eight selected tasks do not identify repository-size scaling.','tasks':inventories})
save(RUN/'final-readiness.json',{'efficacy_admissions':0,'scheduled_efficacy_identities':64,'launch_ready':False,
    'smoke_admissions':1,'smoke_completed_model_turns':0,'smoke_usage':None,'original_design_bindings_unchanged':len(design_bindings),
    'manifest_checks':checked,'actor_boundary_checks':112,'matching_actor_controls':18,'additional_full_evaluator_controls':6,
    'focused_tests_passed':30,'corrected_configuration_checks':64,'proposed_smoke_qualified':True,'proposed_smoke_authorized':False,
    'pending_decisions':['Adopt the checked Boltons 12-case actor-public-test exclusion while retaining full trusted grading.','Authorize one additional separately identified 300-second smoke; preserve the first failed admission.']})
sources=RUN/'preparation_sources';sources.mkdir()
for name in ('pilot-compatibility-rechecks.py','pilot-public-subset-proposal.py','pilot-public-subset-proposal-v2.py','pilot-config-diagnostic.py','pilot-corrected-episode-configs.py','pilot-finalize-preparation.py'):
    shutil.copyfile(ROOT/'tmp'/name,sources/name)

path=ROOT/'experiments/registry.csv'
with path.open(encoding='utf-8',newline='') as f:r=csv.DictReader(f);fields=r.fieldnames;rows=list(r)
for row in rows:
    if row['study_id']=='mcp-policy-transfer':
        row['as_of']='2026-11-16'
        row['summary']='All 64 efficacy identities remain unadmitted. User authorized execution; pinned runtimes, 64 prompts/workspaces, 112 boundary checks, runner, independent grading/replay and analysis are prepared. Thirty focused tests pass. Eighteen actor controls and six additional full evaluator controls reproduce saved outcomes. All 64 corrected command configurations pass no-generation checks.'
        row['limitations']='Launch blocked by Boltons public socket tests and a separately admitted smoke CLI configuration failure before any model turn. Checked 12-case actor-public-test exclusion and an additional 300-second smoke are proposed, not adopted; all trusted grading cases and success criteria remain unchanged. No efficacy or draft-0.4 validation result.'
        row['entry_points']+=';experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/README.md'
        row['protocol_paths']+=';experiments/dependency_memory/mcp_policy_transfer/compatibility_2026_11_16/PROPOSAL.md'
    if row['study_id']=='navigation-mcp-smoke':
        row['status']='closed-with-gaps';row['as_of']='2026-11-16'
        row['summary']='Original authored smoke admitted once after user authorization and rebuilt qualification. CLI exited in 0.101 seconds with invalid disabled-MCP transport configuration, zero native events and unknown usage. Unchanged patch fails, with both 19-case grades agreeing. Original identity is closed without retry. A separately identified corrected payload is qualified and frozen offline, not authorized or admitted.'
        row['limitations']='No completed model turn, voluntary adoption or tool-benefit observation. Initial preparation failure, old approval rejection and all frozen evidence are retained. Additional 300-second identity would need an explicit prospective amendment; all provider revision/seed/debit fields remain unknown.'
        row['entry_points']+=';experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/README.md'
        row['protocol_paths']+=';experiments/dependency_memory/mcp_policy_transfer/launch_2026_11_16/AMENDMENT.md;experiments/dependency_memory/mcp_policy_transfer/compatibility_2026_11_16/PROPOSAL.md'
        row['result_paths']+=';experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/smoke-rebuild-02;experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/compatibility-smoke-02'
with path.open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
path=ROOT/'docs/agent_tools.json';catalog=json.loads(path.read_text());catalog['updated']='2026-11-16'
for tool in catalog['tools']:
    if tool['id'] in ('map','read'):
        tool['evidence']+=' The November 16 authored MCP smoke failed in client configuration before a model turn; native MCP model use remains unvalidated.'
path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'ready':False,'efficacy_admissions':0,'original_smoke_admissions':1,'bindings_unchanged':checked,'source_inventories':len(inventories)}))

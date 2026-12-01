"""Rebuild and qualify the existing smoke using a separately recorded client."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from ...navigation_mcp import isolation, native_probe
from ...navigation_mcp_smoke import workflow
from ...rollback_pilot.subscription.process import AppServer

ROOT = Path(__file__).resolve().parents[4]
RUN = ROOT / 'experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16'
STAGING = Path.home() / 'AppData/Local/ContextResearch/pilot-20261116'


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2); f.write('\n')


def metadata():
    exe = Path(shutil.which('codex'))
    record = {'executable': str(exe), 'sha256': native_probe.sha(exe),
              'model_calls': 0, 'success': False}
    client = None
    try:
        record['version'] = subprocess.check_output([str(exe), '--version'], text=True).strip()
        client = AppServer(exe, ROOT, ['features.apps=false', 'features.plugins=false'], timeout=30)
        client.initialize()
        catalog = client.rpc('model/list', {'includeHidden': True})
        account = client.rpc('account/read', {'refreshToken': False})
        record['requested_model'] = 'gpt-5.6-luna'
        record['entries'] = [m for m in catalog.get('data', []) if m.get('model') == record['requested_model']]
        record['account_type'] = (account.get('account') or {}).get('type')
        record['success'] = (len(record['entries']) == 1 and
            record['account_type'] in ('chatgpt', 'chatgptAuthTokens') and
            any(e.get('reasoningEffort') == 'low' for e in record['entries'][0].get('supportedReasoningEfforts', [])))
    except Exception as exc:
        record['failure'] = {'type': type(exc).__name__, 'message': str(exc)}
    finally:
        if client: client.close()
        save(RUN / 'client-metadata.json', record)
    print(json.dumps({k: record.get(k) for k in ('success', 'version', 'account_type', 'failure')}))
    return 0 if record['success'] else 1


def configure():
    record = json.loads((RUN / 'client-metadata.json').read_text())
    if not record['success'] or native_probe.sha(Path(shutil.which('codex'))) != record['sha256']:
        raise ValueError('Current client/model gate has not passed')
    # Explicit compatibility overrides of paths/client pin only; never source policy.
    native_probe.EXE_SHA256 = record['sha256']
    isolation.WORK = STAGING
    workflow.RUN = RUN / 'smoke-rebuild-02'
    STAGING.mkdir(parents=True, exist_ok=True)


def main():
    p = argparse.ArgumentParser(); p.add_argument('action', choices=['metadata', 'smoke-prepare', 'smoke-freeze', 'smoke-run', 'smoke-grade', 'smoke-analyze'])
    args = p.parse_args()
    if args.action == 'metadata': return metadata()
    configure()
    if args.action == 'smoke-analyze':
        from ...navigation_mcp_smoke import analysis
        result=analysis.analyze()
        return 0 if result['connection_observed'] and result['grade']['quality_passed'] and result['grade']['all_case_outcomes_match'] else 1
    if args.action == 'smoke-freeze':
        # Supplementary adapter binding is itself bound through validation.json;
        # the reused workflow's immutable manifest logic remains unchanged.
        receipt = RUN/'adapter-bindings.json'
        if not receipt.exists(): save(receipt, {'bindings_sha256': workflow.bind_paths(p for p in Path(__file__).parent.glob('*') if p.is_file())})
        return workflow.freeze()
    if args.action == 'smoke-run':
        adapter=json.loads((RUN/'adapter-bindings.json').read_text())
        if workflow.unchanged(adapter['bindings_sha256']):raise ValueError('Adapter drift before smoke')
    return getattr(workflow, args.action.split('-')[1])()


if __name__ == '__main__':
    raise SystemExit(main())

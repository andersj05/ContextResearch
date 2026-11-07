"""Read-only account/model inspection and an offline sandbox boundary probe."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from .config import ACTORS, MODEL, PYTHON, WORK, RUN, overrides
from ..rollback_pilot.subscription.process import AppServer


def models():
    exe = shutil.which('codex')
    server = AppServer(exe, WORK, [], timeout=60)
    try:
        server.initialize()
        catalog = server.rpc('model/list', {'includeHidden': True})
        match = [m for m in catalog.get('data', []) if m.get('model') == MODEL]
        account = server.rpc('account/read', {'refreshToken': False})
        result = {'client_version': subprocess.check_output([exe, '--version'], text=True).strip(),
                  'executable_sha256': hashlib.sha256(Path(exe).read_bytes()).hexdigest(),
                  'model': MODEL, 'model_catalog_entry': match,
                  'account_type': account.get('account', {}).get('type'),
                  'requires_auth': account.get('requiresOpenaiAuth'),
                  'server_model_revision': None, 'subscription_debit': None}
        if not match:
            result['available_model_ids'] = [m.get('model') for m in catalog.get('data', [])]
        RUN.mkdir(parents=True, exist_ok=True)
        (RUN / 'client_preflight.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(json.dumps(result, indent=2))
    finally:
        server.close()


def sandbox():
    folder = ACTORS / 'boundary_probe'
    folder.mkdir(parents=True, exist_ok=True)
    outside = WORK / 'evaluator_canary.txt'
    outside.write_text('Evaluator material must not be readable by the coding agent.\n')
    code = "import pathlib,json,pytest,sys; p=pathlib.Path('allowed.txt'); p.write_text('ok'); denied=False\ntry:\n pathlib.Path(" + repr(str(outside)) + ").read_text()\nexcept PermissionError:\n denied=True\nprint(json.dumps({'workspace_write':p.read_text()=='ok','evaluator_denied':denied,'cwd':str(pathlib.Path.cwd()),'pytest':pytest.__version__,'python':sys.version})); raise SystemExit(0 if denied else 7)"
    cmd = [shutil.which('codex'), '--no-daemon'] + overrides(folder) + ['sandbox', '-P', 'context-eval', '-C', str(folder), '--', str(PYTHON), '-c', code]
    result = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=90)
    record = {'command': cmd, 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN / 'sandbox_preflight.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
    print(json.dumps(record, indent=2))
    return result.returncode


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['models', 'sandbox'])
    args = p.parse_args()
    raise SystemExit(sandbox() if args.mode == 'sandbox' else models())

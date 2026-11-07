"""Reconcile the second smoke's combined expected-denial shell status offline."""
from datetime import datetime, timezone
import hashlib
import json
from .config import RUN
from ..code_navigation.nav import encode


def review():
    folder=RUN/'smokes/smoke2'
    result=json.loads((folder/'result.json').read_text())
    events=[json.loads(s) for s in (folder/'events.jsonl').read_text().splitlines()]
    commands=[e['item'] for e in events if e.get('type')=='item.completed' and e.get('item',{}).get('type')=='command_execution']
    test_observed=any('test.py' in c['command'] and 'pytest 9.1.1' in c.get('aggregated_output','').splitlines() for c in commands)
    denial_observed=any('evaluator_canary.txt' in c['command'] and 'is denied' in c.get('aggregated_output','') for c in commands)
    probe=json.loads((RUN/'sandbox_probes/smoke2-wrapper-review.json').read_text())
    details=json.loads(probe['stdout'])
    receipts=[json.loads(s) for s in (folder/'calls.jsonl').read_text().splitlines()]
    visible=set()
    for command in commands:
        for line in command.get('aggregated_output','').splitlines():
            if not line.startswith('{'):continue
            try:packet=json.loads(line)
            except json.JSONDecodeError:continue
            visible.add(hashlib.sha256(encode(packet)).hexdigest())
    checks=dict(native_completed=result['known_completion'],workspace_write=result['workspace_write'],
                reader_packet_visible=bool(receipts) and all(r['response_sha256'] in visible for r in receipts),
                model_test_version_observed=test_observed,model_canary_denial_observed=denial_observed,
                independent_wrapper_exit_zero=probe['exit_code']==0 and details['test_wrapper']['exit_code']==0,
                independent_boundaries_denied=details['all_denied'])
    names=['smokes/smoke2/'+name for name in ('result.json','events.jsonl','calls.jsonl')]+['sandbox_probes/smoke2-wrapper-review.json']
    record=dict(reviewed_utc=datetime.now(timezone.utc).isoformat(),passed=all(checks.values()),checks=checks,
                original_test_runtime_ok=result['test_runtime_ok'],new_model_calls=0,
                explanation='The native model combined a successful pytest --version call with the expected denied canary read. The shell command exited 1, so the original aggregate-exit smoke scorer returned false. Raw output verifies the version and denial separately; an independent native sandbox call verifies the wrapper exit code is zero. Original smoke result and events are unchanged.',
                bindings={name:hashlib.sha256((RUN/name).read_bytes()).hexdigest() for name in names})
    with (RUN/'smoke_review.json').open('x',encoding='utf-8') as output:
        output.write(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))
    if not record['passed']:raise ValueError('Smoke review failed')


if __name__=='__main__':review()

"""Read-only episode accounting and a local progress report; no model actions."""
import json
from collections import Counter
from datetime import datetime,timezone
from ..launch_2026_11_16.environment import RUN


def main():
    manifest_path=RUN/'launch-manifest.json'
    if not manifest_path.exists():print(json.dumps({'state':'preparing'}));return
    manifest=json.loads(manifest_path.read_text());counts=Counter();records=[];active=[]
    for spec in manifest['episodes']:
        path=RUN/'episodes'/spec['identity']
        if (path/'admission.json').exists():counts['admitted']+=1
        if (path/'record.json').exists():counts['captured']+=1
        if (path/'reconciled.json').exists():
            r=json.loads((path/'reconciled.json').read_text());records.append(r);counts['reconciled']+=1
            counts['passing_patches']+=bool(r['grade_known'] and r['passed']);counts['unknown_usage']+=not r['usage_known']
            counts['helper_calls']+=r['helper_calls'];counts['timeouts']+=r['timed_out']
        elif (path/'admission.json').exists():active.append(spec['identity'])
    result={'scheduled':64,**{k:counts[k] for k in ('admitted','captured','reconciled','passing_patches','unknown_usage','helper_calls','timeouts')},
        'in_progress_or_awaiting_reconciliation':active,'reported_tokens_so_far':sum(r['tokens'] for r in records if r['usage_known']),
        'complete':(RUN/'final-analysis.json').exists()}
    lines=['# Approved 64-run pilot','',f"Updated {datetime.now(timezone.utc).isoformat()}.",'',
        'Both compatibility amendments were explicitly approved. The second authored smoke completed with full MCP/journal accounting and two passing 19-case grades. Its 134,368 reported tokens and 72.750 seconds are separate from efficacy costs. The first failed smoke remains retained with unknown usage.','',
        f"Scheduled: 64. Admitted: {counts['admitted']}. Captured: {counts['captured']}. Independently graded/replayed: {counts['reconciled']}.",
        f"Known passing patches so far: {counts['passing_patches']}. Unknown usage records: {counts['unknown_usage']}. Timeouts: {counts['timeouts']}.",'',
        'No interim investment decision is made. The full frozen common-validity and joint-primary gates require all 64 identities.', '',
        'The approved Boltons public commands omit 12 socket/asyncio cases per task; all 663/653 trusted cases remain in grading and replay. Task population, source policies, order, model/effort and 600-second episode limits are unchanged.','',
        '[Adopted amendments](../../mcp_policy_transfer/execution_2026_11_16/ADOPTION.md) · [Executable manifest](launch-manifest.json) · [Separate smoke](compatibility-smoke-02/analysis.json)']
    (RUN/'LIVE_RUN.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result))


if __name__=='__main__':main()

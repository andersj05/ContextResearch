"""Run only the separately approved, already frozen second smoke identity."""
import argparse,json
from datetime import datetime,timezone
from pathlib import Path
from ..launch_2026_11_16.environment import RUN as PARENT,save
from ..compatibility_2026_11_16.prepare import setup,RUN
from ...navigation_mcp_smoke import workflow


def check():
    execution=json.loads((RUN/'execution-authorization.json').read_text())
    if execution['identity']!='authored-required-mcp-02' or not execution['authorized']:
        raise ValueError('Wrong authorization')
    for path in (RUN/'manifest.json',RUN/'adapter-bindings.json'):
        if workflow.unchanged(json.loads(path.read_text())['bindings_sha256']):raise ValueError('Frozen payload drift')
    if workflow.unchanged(execution['bindings_sha256']):raise ValueError('Execution adapter drift')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=('authorize','run','grade','analyze'));args=parser.parse_args()
    setup()
    if args.action=='authorize':
        bindings=workflow.bind_paths([RUN/'manifest.json',RUN/'adapter-bindings.json',
            Path(__file__),Path(__file__).parent/'ADOPTION.md',
            PARENT/'PUBLIC_TEST_AMENDMENT_PROPOSAL.md',Path(__file__).parent.parent/'compatibility_2026_11_16/PROPOSAL.md'])
        save(RUN/'execution-authorization.json',{'identity':'authored-required-mcp-02','authorized':True,
            'recorded_utc':datetime.now(timezone.utc).isoformat(),'user_answer':'Authorize the additional smoke (Recommended)',
            'boltons_answer':'Adopt the checked amendment and run (Recommended)',
            'admissions':1,'limit_seconds':300,'combined_maximum_minutes':650,'bindings_sha256':bindings})
        check();print('Approved frozen second-smoke payload verified; no model admission yet.');return
    check()
    if args.action=='analyze':
        from ...navigation_mcp_smoke.analysis import analyze
        result=analyze()
        return 0 if result['connection_observed'] and result['grade']['quality_passed'] and result['grade']['all_case_outcomes_match'] else 1
    return getattr(workflow,args.action)()


if __name__=='__main__':raise SystemExit(main() or 0)

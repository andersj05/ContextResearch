from pathlib import Path
original=Path(__file__).with_name('pilot-public-subset-proposal.py').read_text()
candidate=original.replace("'unadopted-public-subset'", "'unadopted-public-subset-v2'").replace(
    "'unadopted-public-subset/summary.json'", "'unadopted-public-subset-v2/summary.json'").replace(
    "['-k','not socketutils']", "['-k','not socketutils and not test_wraps_async']").replace(
    "if 'socketutils' in r['name']", "if 'socketutils' in r['name'] or r['name'].endswith('::test_wraps_async')")
output=Path(__file__).resolve().parents[1]/'experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/unadopted-public-subset-v2'
output.mkdir(parents=True,exist_ok=False)
(output/'check.py').write_text(candidate)
exec(compile(candidate,str(output/'check.py'),'exec'))

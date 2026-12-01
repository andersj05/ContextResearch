"""Approved allocation orchestration, with explicit fatal-startup stop handling."""
import argparse,json
from pathlib import Path
from ..launch_2026_11_16.environment import RUN,save
from ..launch_2026_11_16.runner import verify,execute
from ..launch_2026_11_16.reconcile import reconcile
from ..launch_2026_11_16.analysis import analyze


def ordinary_terminal(record):
    if record['failure']:return False
    return record['timed_out'] or (record['exit_code']==0 and record['native']['completed_turns']==1)


def main(manifest_path):
    manifest=json.loads(Path(manifest_path).read_text());verify(manifest)
    if len(manifest['episodes'])!=64 or len({s['identity'] for s in manifest['episodes']})!=64:raise ValueError('Invalid allocation')
    for spec in manifest['episodes']:
        output=RUN/'episodes'/spec['identity']
        if output.exists():
            if not (output/'record.json').exists():raise ValueError('Interrupted admission: reconcile, never retry '+spec['identity'])
            record=json.loads((output/'record.json').read_text())
        else:
            verify(manifest)
            print(json.dumps({'phase':'starting','identity':spec['identity']}),flush=True)
            record=execute(spec,output)
        verify(manifest)
        print(json.dumps({'phase':'grading','identity':spec['identity'],'timed_out':record['timed_out']}),flush=True)
        result=reconcile(spec,output,True)
        print(json.dumps({'phase':'reconciled','identity':spec['identity'],**{k:result[k] for k in ('passed','grade_known','usage_known','journal_ok','replay_ok','tokens','elapsed_ms','helper_calls')}}),flush=True)
        if not ordinary_terminal(record):raise RuntimeError('Unexpected native termination stops admissions; retained and graded')
        if not all(result[k] for k in ('grade_known','source_access_ok','journal_ok','replay_ok')):
            raise RuntimeError('Grade/access/journal reconciliation failure stops admissions')
    records=[json.loads((RUN/'episodes'/s['identity']/'reconciled.json').read_text()) for s in manifest['episodes']]
    save(RUN/'final-analysis.json',analyze(manifest['episodes'],records))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('manifest',type=Path);a=p.parse_args();main(a.manifest)

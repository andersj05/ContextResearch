"""Save the reviewed symptom-to-case mapping without exposing evaluator inputs."""
import hashlib
import json
from pathlib import Path
from .environment import RUN, STAGING, save
from .tasks import COHORT, OLD, BEHAVIORS, prompt


def main():
    prepared=json.loads((RUN/'qualified-episodes.json').read_text())
    rows=[]
    for task in COHORT:
        identity=task['identity'];prefix=task['control_prefix']
        controls={c:json.loads((OLD/'qualification'/(prefix+'-'+c)/'cases.json').read_text(encoding='utf-8'))
                  for c in ('public','base','reference')}
        outcomes={c:{r['name']:r['status'] for r in record['cases']} for c,record in controls.items()}
        failures=[n for n,s in outcomes['base'].items() if s in ('failure','error')]
        assert failures and all(outcomes['reference'][n]=='passed' for n in failures)
        assert set(outcomes['base'])==set(outcomes['reference'])
        hashes={}
        for spec in prepared['episodes']:
            if spec['task']!=identity:continue
            data=Path(spec['prompt_path']).read_bytes()
            expected=prompt(identity,spec['arm'],STAGING/'task-runtime-v2/Scripts/python.exe').encode('utf-8')
            assert data==expected and hashlib.sha256(data).hexdigest()==spec['prompt_sha256']
            hashes[spec['identity']]=spec['prompt_sha256']
        assert len(hashes)==8
        rows.append({'task':identity,'reviewed_symptoms':BEHAVIORS[identity],
            'base_failing_reference_passing_cases':failures,
            'augmented_cases':sorted(set(outcomes['base'])-set(outcomes['public'])),
            'public_cases':len(outcomes['public']),'trusted_cases':len(outcomes['base']),
            'prompt_hashes':hashes})
    save(RUN/'prompt-review.json',{'passed':True,'model_calls':0,
        'review':'Symptom prose manually compared with saved accepted regressions; exact rendered prompts checked across all arms and repetitions. No reference paths or edit sites in actor text.',
        'tasks':rows})
    print(json.dumps({'tasks':len(rows),'prompts':sum(len(r['prompt_hashes']) for r in rows),'passed':True}))


if __name__=='__main__':main()

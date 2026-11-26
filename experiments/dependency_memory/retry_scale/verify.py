"""Verify the saved study offline. No new model admission, CI request or source execution."""
from collections import Counter
from fractions import Fraction
import json
from .common import OUT, ROOT, read, sha
from .accounting import passed, timing
from .ci_analysis import valid_pair
from .track_analysis import evaluate, flatten, audit


def verify():
    threads=set()
    receipts=[]
    edits=read(OUT/'actor-freeze.json')
    repairs=read(OUT/'repair-freeze.json')
    witness=read(OUT/'witness-freeze.json')
    for freeze,folder,pkts,adds in [(edits,'actors','actor-packets',1),(repairs,'repairs','repair-packets',0),
                                    (witness,'witness','witness-packets',1)]:
        for key,digest in freeze.get('sha256',freeze.get('hashes')).items():
            assert sha((ROOT/key).read_bytes())==digest,key
        assigned=[r for r in freeze['schedule'] if r.get('route',True)]
        paths={p.stem:p for p in (OUT/folder/'episodes').glob('*.json')}
        expected={r['id'] for r in assigned}|({'calibration'} if adds else set())
        assert expected==set(paths)
        for row in assigned:
            packet=row['slug'] if folder=='actors' else row['id']
            raw=(OUT/pkts/(packet+'.txt')).read_bytes()
            assert sha(raw)==freeze['packets'][packet]['sha256']==read(paths[row['id']])['prompt_sha256']
        for path in paths.values():
            r=read(path);m=r['model']
            assert r['thread'] not in threads and r['status']=='answered' and r['usage']['totalTokens']>0
            assert json.loads(r['final_text'])['answer']==r['answer']
            assert r['usage']['totalTokens']==r['usage']['inputTokens']+r['usage']['outputTokens']
            assert m['prior_turns']==m['active_mcp']==m['project_instructions']==0 and m['model']=='gpt-5.6-luna'
            assert r['client']['version']=='codex-cli 0.169.1' and r['effort']=='low'
            threads.add(r['thread']);receipts.append(r)
    a=read(OUT/'accounting.json');grades=read(OUT/'editors-grades.json.gz')
    assert sum(passed(g) is True for g in grades.values())==a['first']['grades']['all_pass']
    for gate,group in a['repair'].items():
        assert sum(r['route'] for r in repairs['schedule'] if r['gate']==gate)==group['calls']
        assert sum(t['gate']==gate and t['final_all_pass'] is True for t in a['transitions'])==group['final']['all_pass']
    rows=flatten();track=read(OUT/'track-analysis.json')
    assert track['operations']==len(rows)
    assert track['heldout_methods']==evaluate(rows,'method') and track['heldout_calls']==evaluate(rows,'call')
    assert read(OUT/'contract-audit.json')==audit(rows)
    next_check=read(OUT/'next-check.json.gz')['all']
    for r in next_check['rows']:
        source=read(OUT/'actors/episodes'/(r['id']+'.json'))['answer']
        assert sha(source.strip().encode())==r['source_sha']
    assert sum(bool(r['bad']) for r in next_check['rows'])==next_check['summary']['defects']
    for k,v in next_check['summary']['budget'].items():
        cells=[r['budget'][k] for r in next_check['rows']]
        assert sum(c['history_catch'] for c in cells)==v['history']
        assert float(sum(Fraction(c['uniform_catch']) for c in cells))==v['uniform_expected']
    review=read(OUT/'review-replay.json')
    for k,h in review['inputs'].items():assert sha((ROOT/k).read_bytes())==h
    for study in review['results'].values():
        for sample in study.values():
            for b in sample['budgets'].values():
                assert sum(r['history'] for r in b['paired'])==b['history_caught']
    ci=read(OUT/'ci-analysis.json');recent=read(OUT/'ci-recent.json.gz')
    assert sum(map(valid_pair,recent))==ci['recent']['paired']
    trace=read(OUT/'trace-events.json.gz');ts=read(OUT/'trace-summary.json.gz')['overall']
    assert len({r['id'] for r in trace})==ts['episodes']
    assert Counter(t['verdict'] for r in trace for t in r['tests'])==ts['verdicts']
    w=read(OUT/'witness-results.json')
    for arm,v in w['summary'].items():
        assert sum(w['grades'][r['id']].get('full') is True for r in witness['schedule'] if r['arm']==arm)==v['full']
    differences=read(OUT/'witness-changes.json')
    assert all(r['after']==r['before']-r['repaired']+r['introduced'] for r in differences)
    assert all(r['nearest_flags']<=bool(r['new_failures']) for r in read(OUT/'passing-guard.json')['rows'])
    return dict(native_sessions=len(threads),reported_tokens=timing(receipts)['tokens'],
                trajectories=ts['episodes'],paired_ci_attempts=ci['recent']['paired'])


if __name__=='__main__':
    print(verify())

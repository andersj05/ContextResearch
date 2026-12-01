"""Exact integer comparisons for the November 16 frozen investment criteria."""
from collections import Counter
from itertools import combinations
from statistics import median

ARMS = ('native', 'reader', 'cost', 'bundle')
REQUIRED = ('grade_known', 'usage_known', 'source_access_ok', 'journal_ok', 'replay_ok')


def analyze(schedule, records):
    expected = {r['identity']: r for r in schedule}
    if len(expected) != 64:
        raise ValueError('Expected 64 distinct scheduled identities')
    actual = {r['identity']: r for r in records}
    if len(actual) != len(records) or set(actual) - set(expected):
        raise ValueError('Duplicate or unscheduled results')
    for r in records:
        for key in REQUIRED:
            if type(r.get(key)) is not bool:
                raise ValueError('Missing explicit validity field: ' + key)
        if r['grade_known'] and type(r.get('passed')) is not bool:
            raise ValueError('A known grade must be boolean')
        if r['usage_known'] and (type(r.get('tokens')) is not int or r['tokens'] < 0):
            raise ValueError('Known usage needs a nonnegative integer')
        if type(r.get('elapsed_ms')) is not int or r['elapsed_ms'] < 0:
            raise ValueError('Elapsed milliseconds must be nonnegative integer')
    valid = (len(actual) == 64 and all(all(r[k] for k in REQUIRED) for r in records))
    arms = {}
    for arm in ARMS:
        rows = [(s, actual.get(i)) for i, s in expected.items() if s['arm'] == arm]
        if len(rows) != 16: raise ValueError('Arm allocation differs')
        counts = Counter(s['task'] for s, r in rows)
        if len(counts) != 8 or any(n != 2 for n in counts.values()):
            raise ValueError('Task repetition allocation differs')
        known = [(s, r) for s, r in rows if r and r['grade_known']]
        passed = sum(r['passed'] for s, r in known)
        unknown = 16 - len(known)
        arms[arm] = {'scheduled': 16, 'terminal': sum(r is not None for s, r in rows),
            'known_grades': len(known), 'passes': passed, 'unknown_grades': unknown,
            'pass_bounds': [passed, passed + unknown],
            'tokens': sum(r['tokens'] for s, r in rows) if all(r and r['usage_known'] for s, r in rows) else None,
            'elapsed_ms': sum(r['elapsed_ms'] for s, r in rows) if all(r for s, r in rows) else None,
            'task_passes': {t: sum(r['passed'] for s, r in known if s['task'] == t) for t in counts},
            'support_selection_identities': sum(bool(r and r.get('support_selected')) for s, r in rows)}
        arms[arm]['tasks']={t:{
            'known_grades':sum(bool(r and r['grade_known']) for s,r in rows if s['task']==t),
            'passes':arms[arm]['task_passes'][t],
            'tokens':sum(r['tokens'] for s,r in rows if s['task']==t) if all(r and r['usage_known'] for s,r in rows if s['task']==t) else None,
            'elapsed_ms':sum(r['elapsed_ms'] for s,r in rows if s['task']==t) if all(r for s,r in rows if s['task']==t) else None
            } for t in counts}
        arms[arm]['native_completions']=sum(bool(r and r.get('native_completed')) for s,r in rows)
        arms[arm]['timeouts']=sum(bool(r and r.get('timed_out')) for s,r in rows)

    def compare(treatment, comparator):
        if not valid: return {'quality': None, 'efficiency': None, 'assessable': False}
        a, b = arms[treatment], arms[comparator]
        differences = {t: a['task_passes'][t] - b['task_passes'][t] for t in a['task_passes']}
        repo = {}
        for task, delta in differences.items():
            name = next(s['repository'] for s in schedule if s['task'] == task)
            repo[name] = repo.get(name, 0) + delta
        spread = sum(v > 0 for v in repo.values())
        reversal = any(b['task_passes'][t] == 2 and a['task_passes'][t] == 0 for t in differences)
        time_ok = 10 * a['elapsed_ms'] <= 11 * b['elapsed_ms']
        quality = (a['passes'] - b['passes'] >= 2 and 10*a['tokens'] <= 11*b['tokens']
                   and time_ok and not reversal and spread >= 2)
        efficiency = 100*a['tokens'] <= 85*b['tokens'] and min(differences.values()) >= 0 and time_ok
        def ratio(n,d):return n/d if d else None
        task_ratios={metric:{t:ratio(a['tasks'][t][metric],b['tasks'][t][metric]) for t in differences}
                     for metric in ('tokens','elapsed_ms')}
        return {'assessable': True, 'quality': quality, 'efficiency': efficiency,
                'pass_difference': a['passes'] - b['passes'], 'repository_net_gains': repo,
                'positive_repositories': spread, 'task_reversal': reversal,
                'pooled_ratios':{m:ratio(a[m],b[m]) for m in task_ratios},
                'task_ratios':task_ratios,
                'median_task_ratios':{m:median(v.values()) if all(x is not None for x in v.values()) else None for m,v in task_ratios.items()}}

    comparisons = {a+'_vs_'+b: compare(a, b) for a in ARMS for b in ARMS if a != b}
    primary = [comparisons['bundle_vs_'+c] for c in ('native', 'reader')]
    package = (all(c['quality'] for c in primary) or all(c['efficiency'] for c in primary)) if valid else None
    mechanism = arms['bundle']['support_selection_identities'] >= 8
    return {'assessable': valid, 'arms': arms, 'comparisons': comparisons,'episodes':records,
            'unadmitted_identities':[i for i in expected if i not in actual],
            'joint_primary_gate': package, 'selector_use_gate': mechanism,
            'continue_selector_replication': (package and mechanism) if valid else None,
            'scope': 'Selected pilot investment threshold; not significance or equivalence.'}

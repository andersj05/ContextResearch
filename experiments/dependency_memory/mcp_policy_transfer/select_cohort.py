"""Apply the prospectively fixed intake ordering to qualified local controls."""
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations
import json
from .acquire import ROOT, RUN
from .audit_intake import read, sha, audit_pool


# Classification records precede selection and every model admission.
CANDIDATES = [
    ('markdown', 'Python-Markdown/markdown', [1678, 1677, 1671, 1669], [True, False, True, True],
     '01-markdown-fix.json', 'MARKDOWN_DECISIONS.md', 'markdown'),
    ('humanize', 'python-humanize/humanize', [471, 465, 461], [False, True, False],
     '02-humanize-fix.json', 'HUMANIZE_DECISIONS.md', 'src'),
    ('boltons', 'mahmoud/boltons', [475, 474, 462, 458], [True, False, False, True],
     '03-boltons-fix.json', 'BOLTONS_DECISIONS.md', 'boltons'),
    ('cachetools', 'tkem/cachetools', [445, 441], [True, True],
     '04-cachetools-fix.json', 'CACHETOOLS_DECISIONS.md', 'src'),
]


def main():
    excluded = read(RUN / 'prior-cohort-exclusions.json')
    old_pairs = {(x['repo'].lower(), x['pr']) for x in excluded['excluded_tasks']}
    old_repos = {x.lower() for x in excluded['prior_repositories']}
    freeze = read(RUN / 'intake-freeze.json')
    for path, expected in freeze['bindings_sha256'].items():
        assert sha(ROOT / path) == expected, path
    pool, bindings = [], {}
    for slug, repo, prs, dependencies, query_name, note, source_root in CANDIDATES:
        query = RUN / 'intake/queries' / query_name
        ordered = [x['issue_number'] for x in read(query)['result']['structuredContent']['issues']]
        assert [ordered.index(pr) for pr in prs] == sorted(ordered.index(pr) for pr in prs)
        for p in (query, RUN / 'intake' / note):
            bindings[p.relative_to(RUN).as_posix()] = sha(p)
        for pr, dependency in zip(prs, dependencies, strict=True):
            identity = f'{slug}-{pr}'
            assert (repo.lower(), pr) not in old_pairs, identity
            info_path = RUN / 'intake/candidates' / (identity + '-info.json')
            git_path = RUN / 'intake/candidates' / (identity + '-git-commit.json')
            info = read(info_path)['result']['structuredContent']
            git = json.loads(read(git_path)['result']['structuredContent']['content'])
            assert info['merged'] and info['number'] == pr
            assert git['sha'] == info['merge_commit_sha']
            assert len(git['parents']) in (1, 2)
            pair = {'base': git['parents'][0]['sha'], 'reference': git['sha']}
            archives = {}
            for condition, commit in pair.items():
                name = identity + '-' + condition
                receipts = [read(p) for p in sorted((RUN / 'intake').glob(name + '-archive*.json'))]
                passed = [r for r in receipts if r['success']]
                assert len(passed) == 1 and passed[0]['commit'] == commit, identity
                assert passed[0]['repo'] == repo
                path = RUN / passed[0]['destination']
                assert sha(path) == passed[0]['sha256']
                archives[condition] = {'path': path.relative_to(RUN).as_posix(), 'sha256': sha(path)}
            for p in (info_path, git_path):
                bindings[p.relative_to(RUN).as_posix()] = sha(p)
            pool.append({'identity': identity, 'repo': repo, 'pr': pr, 'url': info['url'],
                         'query_position': ordered.index(pr) + 1, 'pool_position': len(pool),
                         'base_commit': pair['base'], 'reference_commit': pair['reference'],
                         'source_root': source_root, 'dependency_bearing': dependency,
                         'new_repository': repo.lower() not in old_repos,
                         'control_prefix': identity + ('-windows-eol-02' if slug == 'boltons' else ''),
                         'decision_note': 'intake/' + note, 'archives': archives})
    audit_pool(pool)
    selected, inspected = None, 0
    for candidate in combinations(pool, 8):
        inspected += 1
        counts = Counter(t['repo'] for t in candidate)
        if (len(counts) >= 4 and max(counts.values()) <= 2
                and len({t['repo'] for t in candidate if t['new_repository']}) >= 2
                and sum(t['dependency_bearing'] for t in candidate) >= 4):
            selected = list(candidate)
            break
    assert selected is not None, 'No feasible cohort; no model admission'
    report = {'created_utc': datetime.now(timezone.utc).isoformat(), 'driver_sha256': sha(__file__),
              'selection': 'first feasible combination in preserved repository/candidate order',
              'ordered_combinations_inspected': inspected, 'pool_size': len(pool),
              'selected': selected, 'repositories': dict(Counter(t['repo'] for t in selected)),
              'new_repository_count': len({t['repo'] for t in selected if t['new_repository']}),
              'dependency_bearing_count': sum(t['dependency_bearing'] for t in selected),
              'inputs_sha256': bindings, 'source_policy_bindings_verified': len(freeze['bindings_sha256']),
              'model_calls': 0, 'source_selector_screening_calls': 0,
              'later_repository_searches': 0, 'final_model_admission_freeze_complete': False}
    for name, value in [('qualified-pool.json', pool), ('cohort-selection.json', report)]:
        with (RUN / 'intake' / name).open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(value, stream, indent=2)
            stream.write('\n')
    print(json.dumps({'selected': [t['identity'] for t in selected],
                      'dependency_bearing': report['dependency_bearing_count'],
                      'combinations_inspected': inspected}))


if __name__ == '__main__':
    main()

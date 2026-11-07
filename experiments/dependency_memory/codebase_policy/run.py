"""Generate, execute, solve and independently verify the frozen finite experiment.

python -m experiments.dependency_memory.codebase_policy.run
python -m experiments.dependency_memory.codebase_policy.run --check
"""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from math import log2
from pathlib import Path
import subprocess
import sys
import time

from ..code_navigation import nav
from .fixtures import FAMILIES
from .observations import adapt, digest, encode, read_packet
from .solver import Problem, Optimum, best_fixed_order, forced_first, myopic, replay, policy_tree
from .verify import verify

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent
DEFAULT_RUN = ROOT / 'experiments/dependency_memory/results/codebase_policy_2026-11-06'


def file_hash(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def write_once(path, value):
    path = Path(path)
    data = encode(value)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f'Refusing to overwrite different evidence: {path}')
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def source_bindings():
    files = sorted(PACKAGE.glob('*.py')) + [PACKAGE / 'PROTOCOL.md', Path(nav.__file__)]
    return {p.relative_to(ROOT).as_posix(): file_hash(p) for p in files}


def check_freeze(folder):
    freeze = json.loads((folder / 'design_freeze.json').read_text())
    assert freeze['protocol_sha256'] == file_hash(PACKAGE / 'PROTOCOL.md')
    assert freeze['reader_sha256'] == file_hash(Path(nav.__file__))


def prepare(folder, check=False):
    populations, grades, timings = {}, {}, []
    for family in FAMILIES:
        worlds, actions, rows, graded = list(family.worlds()), family.actions(), [], []
        for world in worlds:
            relative = Path('codebases') / family.name / world['id']
            checkout = folder / relative
            if check:
                assert {p.name: p.read_text(encoding='utf-8') for p in checkout.glob('*.py')} == family.sources(world)
            else:
                family.materialize(checkout, world)
            index = nav.Index(checkout)
            timings.append(index.index_seconds)
            packets = {}
            for name, action in actions.items():
                raw, observation = read_packet(index, action)
                observation_id = digest(observation)
                raw_path = Path('packets') / family.name / world['id'] / f'{name}.json'
                observable_path = Path('observations') / f'{observation_id}.json'
                for path, value in [(folder / raw_path, raw), (folder / observable_path, observation)]:
                    if check:
                        assert path.read_bytes() == encode(value), path
                    else:
                        write_once(path, value)
                packets[name] = {'observation': observation_id, 'response_bytes': len(encode(observation)),
                    'source_bytes': sum(len(x['text'].encode('utf-8')) for x in observation['items']),
                    'canonical_reader_bytes': len(nav.encode(raw)), 'audit_packet': raw_path.as_posix(),
                    'snapshot_sha256': raw['snapshot_sha256']}
            process = subprocess.run([sys.executable, '-B', '-I', str(PACKAGE / 'grade.py'),
                                      str(checkout), family.name], capture_output=True, check=True, timeout=30)
            grade = json.loads(process.stdout)
            assert grade['candidates'][str(world['label'])]['passed']
            graded.append(grade)
            rows.append({**world, 'checkout': relative.as_posix(),
                         'source_sha256': {p.name: file_hash(p) for p in sorted(checkout.glob('*.py'))},
                         'packets': packets})
        populations[family.name] = {'description': family.description, 'actions': actions, 'worlds': rows}
        grades[family.name] = graded
        print(f'Prepared {family.name}: {len(rows)} executable versions', flush=True)
    return populations, grades, timings


def cli_checks(folder, populations):
    results = []
    for family in FAMILIES:
        world = populations[family.name]['worlds'][0]
        checkout = folder / world['checkout']
        args = [sys.executable, '-B', str(ROOT / 'scripts/code_nav.py'), '--root', str(checkout),
                'context', family.entry]
        process = subprocess.run(args, capture_output=True, check=True, timeout=30)
        packet = adapt(json.loads(process.stdout))
        assert digest(packet) == world['packets']['entry_d1']['observation']
        results.append({'family': family.name, 'exit_code': process.returncode,
                        'observation': digest(packet), 'comparison': 'identical after shared adapter'})
    return results


def entropy(weights):
    return -sum(float(p) * log2(float(p)) for p in weights if p)


def information(problem, action):
    label_weights = [sum((w for w, label in zip(problem.weights, problem.labels) if label == k), F()) for k in (0, 1)]
    after, world_after = 0.0, 0.0
    for child in problem.partition(problem.root, action).values():
        mass = problem.mass(child)
        after += float(mass) * entropy([sum((problem.weights[w] for w in child if problem.labels[w] == k), F()) / mass for k in (0, 1)])
        world_after += float(mass) * entropy([problem.weights[w] / mass for w in child])
    return {'repair_information_bits': round(entropy(label_weights) - after, 12),
            'version_information_bits': round(entropy(problem.weights) - world_after, 12)}


def analyze(populations, grades):
    records, traces, trees, information_rows, leaks = [], {}, {}, {}, {}
    fixed_cache = {}
    for family in FAMILIES:
        data = populations[family.name]
        worlds = data['worlds']
        leaks[family.name] = {'versions': len(worlds),
            'entry_d0_snapshot_classes': len({w['packets']['entry_d0']['snapshot_sha256'] for w in worlds}),
            'entry_d0_observable_classes': len({w['packets']['entry_d0']['observation'] for w in worlds})}
        for prior in ('uniform', 'skewed'):
            weights = tuple(family.weight(w, prior) for w in worlds)
            assert sum(weights) == 1
            for overhead in (0, 1, 4):
                for penalty in (None, 4, 16, 64):
                    for menu in ('full', 'atomic'):
                        actions = sorted(a for a in data['actions'] if menu == 'full' or a.startswith('leaf_'))
                        p = Problem({a: tuple(w['packets'][a]['observation'] for w in worlds) for a in actions},
                                    {a: tuple(w['packets'][a]['response_bytes'] for w in worlds) for a in actions},
                                    tuple(w['label'] for w in worlds), weights, F(overhead),
                                    None if penalty is None else F(penalty))
                        optimum = Optimum(p)
                        optimal_value = optimum.value(p.root)
                        certificate = verify(p, optimum.values, optimum.actions)
                        key = f'{family.name}/{prior}/h{overhead}/L{penalty}/{menu}'
                        is_primary = prior == 'uniform' and overhead == 1 and penalty is None and menu == 'full'
                        keep = is_primary or (family.name == 'parity' and prior == 'uniform' and
                                               overhead == 1 and penalty == 16 and menu == 'atomic')
                        decisions = {'optimal': optimum.decide}
                        if menu == 'full':
                            for name, action in [('default_reader_first', 'entry_d1'), ('depth0_first', 'entry_d0'),
                                                 ('depth2_first', 'entry_d2'), ('bundle_first', 'bundle')]:
                                decisions[name] = forced_first(optimum, action)
                        cache_key = family.name, prior, overhead, penalty
                        if cache_key not in fixed_cache:
                            fixed_cache[cache_key] = best_fixed_order(p)
                        fixed = fixed_cache[cache_key]
                        decisions['best_fixed_leaf_order'] = fixed.decide
                        if penalty is not None:
                            decisions['myopic'] = myopic(p)
                        policies = {}
                        for name, decide in decisions.items():
                            totals, episodes = replay(p, decide, grades[family.name], keep)
                            assert totals['objective'] >= optimal_value
                            if name == 'optimal':
                                assert totals['objective'] == optimal_value
                            if name == 'best_fixed_leaf_order':
                                assert totals['objective'] == fixed.value(p.root)
                            policies[name] = {k: str(v) for k, v in totals.items()}
                            policies[name]['first_decision'] = list(decide(p.root, 0))
                            if name == 'best_fixed_leaf_order':
                                policies[name]['order'] = list(fixed.order)
                            if keep:
                                traces[key + '/' + name] = episodes
                                trees[key + '/' + name] = policy_tree(p, decide)
                        records.append({'id': key, 'family': family.name, 'prior': prior,
                            'overhead': overhead, 'penalty': penalty, 'menu': menu,
                            'primary': is_primary, 'certificate': certificate, 'policies': policies})
                        if is_primary:
                            information_rows[family.name] = {a: information(p, a) for a in actions}
        print(f'Solved {family.name}: all priors, prices, losses and menus', flush=True)
    report = {'status': 'PASS', 'kind': 'exhaustive constructed codebase experiment',
        'new_model_calls': 0, 'families': len(FAMILIES),
        'versions': sum(len(v['worlds']) for v in populations.values()),
        'configurations': len(records), 'policy_comparisons': sum(len(r['policies']) for r in records),
        'records': records, 'information_at_uniform_prior': information_rows,
        'metadata_leakage_diagnostic': leaks}
    return report, traces, trees


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--output', type=Path, default=DEFAULT_RUN)
    args = parser.parse_args()
    folder = args.output.resolve()
    if not folder.is_relative_to(ROOT):
        raise ValueError('Evidence output must stay inside this workspace')
    check_freeze(folder)
    if args.check:
        old = json.loads((folder / 'manifest.json').read_text())
        assert old['source_sha256'] == source_bindings(), 'Experiment source bindings changed'
    elif (folder / 'report.json').exists():
        raise ValueError('Completed evidence exists; use --check instead of overwriting')
    started = time.perf_counter()
    populations, grades, timings = prepare(folder, args.check)
    checks = cli_checks(folder, populations)
    report, traces, trees = analyze(populations, grades)
    for name, data in [('population.json', populations), ('grades.json', grades), ('report.json', report),
                       ('primary_traces.json', traces), ('primary_trees.json', trees), ('cli_checks.json', checks)]:
        if args.check:
            assert (folder / name).read_bytes() == encode(data), f'Stale evidence: {name}'
        else:
            write_once(folder / name, data)
    if not args.check:
        write_once(folder / 'manifest.json', {'source_sha256': source_bindings(),
            'protocol_sha256': file_hash(PACKAGE / 'PROTOCOL.md'),
            'artifact_sha256': {p.relative_to(folder).as_posix(): file_hash(p) for p in sorted(folder.rglob('*'))
                               if p.is_file() and p.name != 'manifest.json'}})
        write_once(folder / 'preparation_timing.json', {'elapsed_seconds': time.perf_counter() - started,
            'index_seconds': timings, 'scope': 'Single local preparation run; not actor episode latency or a benchmark.'})
    else:
        for relative, expected in old['artifact_sha256'].items():
            assert file_hash(folder / relative) == expected, relative
    print(json.dumps({'status': 'PASS', 'mode': 'replay' if args.check else 'generate',
        'versions': report['versions'], 'configurations': report['configurations'],
        'policy_comparisons': report['policy_comparisons'],
        'primary': [{k: r[k] for k in ('family', 'policies')} for r in report['records'] if r['primary']]}, indent=2))


if __name__ == '__main__':
    main()

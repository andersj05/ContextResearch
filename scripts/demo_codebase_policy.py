"""Run a saved finite policy against fresh reader calls on an actual checkout.

python scripts/demo_codebase_policy.py --family route --overhead 0
python scripts/demo_codebase_policy.py --family route --overhead 1
python scripts/demo_codebase_policy.py --family parity --menu atomic --penalty 16

The known hypothesis table is public. The selected checkout is private to the
environment, and never supplied to the policy's decision function.
"""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.codebase_policy.fixtures import FAMILIES
from experiments.dependency_memory.codebase_policy.observations import read_packet, digest
from experiments.dependency_memory.codebase_policy.solver import Problem, Optimum, forced_first, myopic
from experiments.dependency_memory.code_navigation.nav import Index

RUN = ROOT / 'experiments/dependency_memory/results/codebase_policy_2026-11-06'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--family', choices=[f.name for f in FAMILIES], default='route')
    parser.add_argument('--checkout', type=Path)
    parser.add_argument('--menu', choices=['full', 'atomic'], default='full')
    parser.add_argument('--policy', choices=['optimal', 'default', 'myopic'], default='optimal')
    parser.add_argument('--prior', choices=['uniform', 'skewed'], default='uniform')
    parser.add_argument('--overhead', type=F, default=F(1))
    parser.add_argument('--penalty', type=F, help='Omit for the zero-error constraint')
    args = parser.parse_args()
    assert args.overhead >= 0 and (args.penalty is None or args.penalty > 0)
    manifest = json.loads((RUN / 'manifest.json').read_text())
    for path, expected in manifest['source_sha256'].items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    family = next(f for f in FAMILIES if f.name == args.family)
    population = json.loads((RUN / 'population.json').read_text())[family.name]
    worlds = population['worlds']
    actions = {k: v for k, v in population['actions'].items()
               if args.menu == 'full' or k.startswith('leaf_')}
    p = Problem({a: tuple(w['packets'][a]['observation'] for w in worlds) for a in actions},
                {a: tuple(w['packets'][a]['response_bytes'] for w in worlds) for a in actions},
                tuple(w['label'] for w in worlds),
                tuple(family.weight(w, args.prior) for w in worlds), args.overhead, args.penalty)
    optimum = Optimum(p)
    decide = optimum.decide
    if args.policy == 'default':
        if args.menu != 'full':
            raise ValueError('Default entry request is outside the atomic menu')
        decide = forced_first(optimum, 'entry_d1')
    elif args.policy == 'myopic':
        decide = myopic(p)
    # The path selects an environment, not an actor hypothesis.
    checkout = (args.checkout or RUN / worlds[-1]['checkout']).resolve(strict=True)
    actual_sources = {p.name: sha256(p.read_bytes()).hexdigest() for p in checkout.glob('*.py')}
    if not any(w['source_sha256'] == actual_sources for w in worlds):
        raise ValueError('Checkout is outside the frozen finite population')
    # Membership is an evaluator gate; no matching identity enters decide().
    support, step, transcript, total = p.root, 0, [], F()
    while True:
        kind, action = decide(support, step)
        if kind == 'stop':
            break
        raw, observation = read_packet(Index(checkout), actions[action])
        observed = digest(observation)
        child = tuple(w for w in support if p.observations[action][w] == observed)
        if not child:
            raise ValueError('Observation lies outside the frozen finite model; refusing a repair')
        price = args.overhead + F(observation['response_bytes'], 1000)
        transcript.append({'action': action, 'selectors': actions[action]['selectors'],
            'versions_before': len(support), 'versions_after': len(child),
            'response_bytes': observation['response_bytes'], 'cost': str(price),
            'source': [{'path': i['path'], 'start_line': i['start_line'], 'text': i['text']}
                       for i in observation['items']]})
        total += price
        support, step = child, step + 1
    grade = subprocess.run([sys.executable, '-B', '-I',
        str(ROOT / 'experiments/dependency_memory/codebase_policy/grade.py'), str(checkout), family.name],
        capture_output=True, check=True, timeout=30)
    selected = json.loads(grade.stdout)['candidates'][str(action)]
    print(json.dumps({'family': family.name, 'menu': args.menu, 'policy': args.policy,
        'prior': args.prior, 'overhead': str(args.overhead),
        'penalty': None if args.penalty is None else str(args.penalty),
        'queries': transcript, 'selected_patch': selected['replacement'],
        'repair_passed': selected['passed'], 'synthetic_read_cost': str(total),
        'note': 'Fresh source reads and in-memory patch execution; checkout files were not edited.'}, indent=2))


if __name__ == '__main__':
    main()

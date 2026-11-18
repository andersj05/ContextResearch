"""Finite checks using mask execution and full-world decision trees."""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import platform

from .model import (Problem, bellman_optimum, execute, individual_recovery_optimum,
                    optimal_order, optimum, order_cost)

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]
RESULT = PACKAGE.parent / 'results' / 'codebase_recovery_model_2026-11-14'
BINDINGS = ('__init__.py', 'PROTOCOL.md', 'model.py', 'checks.py', 'test_model.py')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def mask_distribution(probabilities):
    result = {}
    for mask in itertools.product((0, 1), repeat=len(probabilities)):
        weight = Q(1)
        for bit, p in zip(mask, probabilities):
            weight *= p if bit else 1-p
        if weight:
            result[mask] = weight
    return result


def enumerated_cost(problem, order, masks=None):
    """Run a fixed order on each complete mask; no prefix-product formula."""
    if masks is None:
        masks = mask_distribution(problem.probabilities)
    total = Q(0)
    for mask, weight in masks.items():
        cost = problem.setup
        for i in order:
            cost += problem.costs[i]
            if mask[i] == 0:
                cost += problem.recovery
                break
        total += weight * cost
    return total


def full_world_optimum(problem, masks=None):
    """Independent information-state DP over payloads and observations.

    It can choose recovery at any node or any untried probe, including after
    an erasure. A free terminal answer is allowed only when all compatible
    worlds have the same parity. Values are initially uniform with full support.
    """
    n = len(problem.costs)
    if masks is None:
        masks = mask_distribution(problem.probabilities)
    require(sum(masks.values()) == 1, 'Availability weights must sum to one')
    worlds = []
    for payload in itertools.product((0, 1), repeat=n):
        for mask, weight in masks.items():
            if weight:
                worlds.append((payload, mask, weight / 2**n, sum(payload) % 2))

    @lru_cache(None)
    def value(identities, untried):
        if len({worlds[i][3] for i in identities}) == 1:
            return Q(0)
        best = problem.recovery
        mass = sum(worlds[i][2] for i in identities)
        for probe in untried:
            groups = {}
            for i in identities:
                payload, mask, _, _ = worlds[i]
                observation = payload[probe] if mask[probe] else None
                groups.setdefault(observation, []).append(i)
            candidate = problem.costs[probe]
            remaining = tuple(j for j in untried if j != probe)
            for group in groups.values():
                branch_mass = sum(worlds[i][2] for i in group)
                candidate += branch_mass / mass * value(tuple(group), remaining)
            best = min(best, candidate)
        return best
    return min(problem.recovery, problem.setup + value(tuple(range(len(worlds))), tuple(range(n))))


def check_grid():
    profiles = comparisons = orders = 0
    item_parameters = tuple(itertools.product((Q(0), Q(1, 2), Q(1)), (Q(1), Q(2))))
    for n in range(1, 5):
        permutations = tuple(itertools.permutations(range(n)))
        for items in itertools.product(item_parameters, repeat=n):
            probabilities, costs = tuple(zip(*items))
            masks = mask_distribution(probabilities)
            profiles += 1
            for recovery in (1, 3, 8):
                base = Problem(probabilities, costs, recovery)
                all_costs = [enumerated_cost(base, order, masks) for order in permutations]
                best_order_cost = min(all_costs)
                require(order_cost(base, optimal_order(base)) == best_order_cost,
                        'Classical sorted order disagrees with complete mask/permutation search')
                orders += len(permutations)
                for setup in (0, 1):
                    problem = Problem(probabilities, costs, recovery, setup)
                    expected = min(Q(recovery), setup + best_order_cost)
                    require(optimum(problem) == expected == bellman_optimum(problem),
                            'Theorem, execution and Bellman costs differ')
                    comparisons += 1
    return {'parameter_vectors': profiles, 'recovery_setup_configurations': comparisons,
            'permutation_costs_checked': orders}


def check_world_decisions():
    count = 0
    items = tuple(itertools.product((Q(1, 4), Q(3, 4)), (Q(1), Q(2))))
    for n in range(1, 4):
        for settings in itertools.product(items, repeat=n):
            probabilities, costs = tuple(zip(*settings))
            for recovery in (2, 8):
                for setup in (0, 1):
                    problem = Problem(probabilities, costs, recovery, setup)
                    require(optimum(problem) == full_world_optimum(problem),
                            'Full-world information-state optimum differs')
                    count += 1
    return count


def examples():
    probabilities, costs = (Q(9, 10), Q(1, 2), Q(4, 5)), (1, 2, 1)
    favorable = Problem(probabilities, costs, 12, Q(1, 2))
    cheap = Problem(probabilities, costs, 6, Q(1, 2))
    threshold = Problem(probabilities, costs, Q(85, 9), Q(1, 2))
    executions = 0
    for payload in itertools.product((0, 1), repeat=3):
        expectation = Q(0)
        for mask, weight in mask_distribution(probabilities).items():
            answer, cost, _ = execute(favorable, payload, mask)
            require(answer == sum(payload) % 2, 'Incorrect terminal task answer')
            expectation += weight*cost
            executions += 1
        require(expectation == optimum(favorable), 'Executed cost differs across payloads')
    independent = Problem((Q(1, 2), Q(1, 2)), (1, 1), 4)
    correlated = {(0, 0): Q(1, 2), (1, 1): Q(1, 2)}
    anticorrelated = {(0, 1): Q(1, 2), (1, 0): Q(1, 2)}
    return {
        'order': list(optimal_order(favorable)),
        'all_present_probability': str(Q(9, 25)),
        'expected_probe_cost': str(order_cost(favorable, optimal_order(favorable))
                                   - favorable.setup - Q(16, 25)*favorable.recovery),
        'break_even_recovery': str(threshold.recovery),
        'favorable_optimum': str(optimum(favorable)),
        'cheap_recovery_optimum': str(optimum(cheap)),
        'break_even_optimum': str(optimum(threshold)),
        'payload_mask_executions': executions,
        'individual_recovery_variant': str(individual_recovery_optimum(favorable, (3, 3, 3))),
        'equal_marginal_independent_optimum': str(full_world_optimum(independent)),
        'equal_marginal_correlated_optimum': str(full_world_optimum(independent, correlated)),
        'equal_marginal_anticorrelated_optimum': str(full_world_optimum(independent, anticorrelated)),
    }


def run_checks():
    return {'counts': {**check_grid(), 'full_world_configurations': check_world_decisions()},
            'examples': examples()}


def source_bindings():
    return {str((PACKAGE / name).relative_to(ROOT).as_posix()):
            hashlib.sha256((PACKAGE / name).read_bytes()).hexdigest() for name in BINDINGS}


def verify_saved():
    saved = json.loads((RESULT / 'verification.json').read_text(encoding='utf-8'))
    require(saved['status'] == 'pass' and saved['model_calls'] == 0, 'Unexpected evidence kind')
    require(saved['bindings'] == source_bindings(), 'Source bindings changed')
    checked = run_checks()
    require(saved['mathematics'] == checked, 'Saved mathematical result differs')
    return checked['counts']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Read-only saved evidence verification')
    args = parser.parse_args()
    if args.check:
        print(json.dumps({'status': 'pass', 'counts': verify_saved()}, indent=2))
        return
    mathematics = run_checks()
    report = {'status': 'pass', 'kind': 'authored finite erasure/recovery mathematics',
              'model_calls': 0, 'python': platform.python_version(),
              'mathematics': mathematics, 'bindings': source_bindings(),
              'limits': ['Known all-required checklist; independent detectable erasures',
                         'Fixed-price exact complete recovery; ideal zero-error decoder',
                         'Synthetic costs and supplied probabilities; no extracted-code or agent result',
                         'Classical testing order and elementary recovery specialization; no novelty claim']}
    RESULT.mkdir(parents=True, exist_ok=True)
    (RESULT / 'verification.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()

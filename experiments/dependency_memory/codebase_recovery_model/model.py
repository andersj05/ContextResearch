"""Exact rational cost of a known all-required evidence task with erasures.

The classical c/(1-p) order minimizes sequential series testing cost.
The recovery theorem additionally permits immediate complete recovery.
This module neither extracts evidence nor estimates success probabilities.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache


def rational(value):
    if type(value) is int or isinstance(value, Fraction):
        return Fraction(value)
    raise ValueError('Use exact integers or Fractions, not floats or booleans')


@dataclass(frozen=True)
class Problem:
    probabilities: tuple[Fraction, ...]
    costs: tuple[Fraction, ...]
    recovery: Fraction
    setup: Fraction = Fraction(0)

    def __post_init__(self):
        for name in ('probabilities', 'costs'):
            object.__setattr__(self, name, tuple(map(rational, getattr(self, name))))
        for name in ('recovery', 'setup'):
            object.__setattr__(self, name, rational(getattr(self, name)))
        if not self.costs or len(self.costs) != len(self.probabilities):
            raise ValueError('One probability and cost per required item')
        if any(not 0 <= p <= 1 for p in self.probabilities):
            raise ValueError('Probability outside [0,1]')
        if any(c <= 0 for c in self.costs) or self.recovery <= 0 or self.setup < 0:
            raise ValueError('Positive probe/recovery costs and nonnegative setup required')


def optimal_order(problem):
    # p=1 has infinite cost/failure ratio; exact ties use the public item ID.
    return tuple(sorted(range(len(problem.costs)), key=lambda i:
        (problem.probabilities[i] == 1,
         problem.costs[i] / (1-problem.probabilities[i])
         if problem.probabilities[i] < 1 else Fraction(0), i)))


def order_cost(problem, order):
    if tuple(sorted(order)) != tuple(range(len(problem.costs))):
        raise ValueError('Order must be a permutation of all required items')
    reach = Fraction(1)
    probes = Fraction(0)
    for i in order:
        probes += reach * problem.costs[i]
        reach *= problem.probabilities[i]
    return problem.setup + probes + (1-reach)*problem.recovery


def optimum(problem):
    return min(problem.recovery, order_cost(problem, optimal_order(problem)))


def bellman_optimum(problem):
    """Subset formulation, including voluntary recovery after any success."""
    @lru_cache(None)
    def continuation(remaining):
        if not remaining:
            return Fraction(0)
        return min([problem.recovery] + [
            problem.costs[i] + (1-problem.probabilities[i])*problem.recovery
            + problem.probabilities[i]*continuation(tuple(j for j in remaining if j != i))
            for i in remaining])
    return min(problem.recovery, problem.setup + continuation(tuple(range(len(problem.costs)))))


def execute(problem, payload, available):
    """Execute the exhibited optimum; no payload is read before its operation."""
    n = len(problem.costs)
    if len(payload) != n or len(available) != n:
        raise ValueError('Payload and availability must match the public domain')
    if any(type(v) is not int or v not in (0, 1) for v in (*payload, *available)):
        raise ValueError('Payload and availability must be binary')
    order = optimal_order(problem)
    if problem.recovery <= order_cost(problem, order):
        return sum(payload) % 2, problem.recovery, ('recover',)
    cost, observed, actions = problem.setup, [], []
    for i in order:
        cost += problem.costs[i]
        actions.append(i)
        if not available[i]:
            return sum(payload) % 2, cost + problem.recovery, tuple(actions) + ('recover',)
        observed.append(payload[i])
    return sum(observed) % 2, cost, tuple(actions)


def individual_recovery_optimum(problem, recovery_costs):
    """Boundary control: replace full recovery with independently priced reads.

    Each missing item can be recovered separately, and a cheap miss cannot
    help recover another item. There is no full-recovery action in this variant.
    """
    direct = tuple(map(rational, recovery_costs))
    if len(direct) != len(problem.costs) or any(r <= 0 for r in direct):
        raise ValueError('Positive individual recovery price per item required')
    local = sum(min(r, c+(1-p)*r) for r, c, p in
                zip(direct, problem.costs, problem.probabilities))
    return min(sum(direct), problem.setup + local)

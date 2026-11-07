"""Exact finite Bayesian inspection; policy decisions never receive world IDs."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import permutations


@dataclass
class Problem:
    observations: dict[str, tuple[str, ...]]
    response_bytes: dict[str, tuple[int, ...]]
    labels: tuple[int, ...]
    weights: tuple[F, ...]
    overhead: F
    penalty: F | None

    @property
    def root(self):
        return tuple(range(len(self.labels)))

    def mass(self, support):
        return sum((self.weights[w] for w in support), F())

    def partition(self, support, action):
        groups = {}
        for w in support:
            groups.setdefault(self.observations[action][w], []).append(w)
        return {key: tuple(value) for key, value in sorted(groups.items())}

    def cost(self, support, action):
        return self.overhead + sum((self.weights[w] * self.response_bytes[action][w]
                                  for w in support), F()) / self.mass(support) / 1000

    def stop(self, support):
        masses = [sum((self.weights[w] for w in support if self.labels[w] == label), F())
                  for label in (0, 1)]
        label = 0 if masses[0] >= masses[1] else 1
        error = min(masses) / sum(masses)
        return (None if error and self.penalty is None else error * (self.penalty or 0)), label


class Optimum:
    def __init__(self, problem):
        self.p = problem
        self.values, self.actions = {}, {}

    def value(self, support):
        if support in self.values:
            return self.values[support]
        best, label = self.p.stop(support)
        choice = ('stop', label) if best is not None else None
        for action in sorted(self.p.observations):
            groups = self.p.partition(support, action)
            if len(groups) == 1:
                continue
            continuation = [(self.p.mass(child), self.value(child)) for child in groups.values()]
            if any(v is None for _, v in continuation):
                continue
            value = self.p.cost(support, action) + sum((m * v for m, v in continuation), F()) / self.p.mass(support)
            if best is None or value < best:
                best, choice = value, ('query', action)
        self.values[support], self.actions[support] = best, choice
        return best

    def decide(self, support, step=0):
        self.value(support)
        if self.actions[support] is None:
            raise ValueError('No finite feasible policy')
        return self.actions[support]


class FixedOrder:
    def __init__(self, problem, order):
        self.p, self.order = problem, tuple(order)
        self.values, self.actions = {}, {}

    def value(self, support, position=0):
        key = support, position
        if key in self.values:
            return self.values[key]
        best, label = self.p.stop(support)
        choice = ('stop', label) if best is not None else None
        if position < len(self.order):
            action = self.order[position]
            groups = self.p.partition(support, action)
            continuation = [(self.p.mass(child), self.value(child, position + 1)) for child in groups.values()]
            if all(v is not None for _, v in continuation):
                value = self.p.cost(support, action) + sum((m * v for m, v in continuation), F()) / self.p.mass(support)
                if best is None or value < best:
                    best, choice = value, ('query', action)
        self.values[key], self.actions[key] = best, choice
        return best

    def decide(self, support, step=0):
        self.value(support, step)
        return self.actions[support, step]


def best_fixed_order(problem):
    leaves = sorted(a for a in problem.observations if a.startswith('leaf_'))
    best, value = None, None
    for order in permutations(leaves):
        candidate = FixedOrder(problem, order)
        score = candidate.value(problem.root)
        if score is not None and (value is None or score < value):
            best, value = candidate, score
    if best is None:
        raise ValueError('No feasible fixed leaf order')
    return best


def myopic(problem):
    if problem.penalty is None:
        raise ValueError('One-step decision loss requires a finite penalty')
    def decide(support, step=0):
        best, label = problem.stop(support)
        choice = ('stop', label)
        for action in sorted(problem.observations):
            groups = problem.partition(support, action)
            if len(groups) == 1:
                continue
            value = problem.cost(support, action) + sum((problem.mass(child) * problem.stop(child)[0]
                        for child in groups.values()), F()) / problem.mass(support)
            if value < best:
                best, choice = value, ('query', action)
        return choice
    return decide


def forced_first(optimum, action):
    def decide(support, step=0):
        return ('query', action) if step == 0 else optimum.decide(support, step)
    return decide


def replay(problem, decide, grades=None, keep_traces=False):
    totals = {name: F() for name in ('calls', 'bytes', 'cost', 'error')}
    episodes = []
    for world in problem.root:
        support, step, cost, byte_count = problem.root, 0, F(), 0
        trace = []
        while True:
            # Only posterior support and the number of past queries enter policy.
            kind, action = decide(support, step)
            if kind == 'stop':
                error = int(action != problem.labels[world])
                if grades is not None:
                    assert error == int(not grades[world]['candidates'][str(action)]['passed'])
                break
            if step > len(problem.observations) + 1:
                raise ValueError('Policy did not terminate')
            observation = problem.observations[action][world]
            size = problem.response_bytes[action][world]
            child = tuple(w for w in support if problem.observations[action][w] == observation)
            price = problem.overhead + F(size, 1000)
            trace.append({'action': action, 'observation': observation,
                          'versions_before': len(support), 'versions_after': len(child),
                          'response_bytes': size, 'cost': str(price)})
            cost += price
            byte_count += size
            step += 1
            support = child
        for name, value in [('calls', step), ('bytes', byte_count), ('cost', cost), ('error', error)]:
            totals[name] += problem.weights[world] * value
        if keep_traces:
            episodes.append({'world_index': world, 'weight': str(problem.weights[world]),
                'queries': trace, 'patch': action, 'passed': not error,
                'total_cost': str(cost), 'response_bytes': byte_count})
    totals['objective'] = totals['cost'] + (problem.penalty or 0) * totals['error']
    if problem.penalty is None:
        assert totals['error'] == 0
    return totals, episodes


def policy_tree(problem, decide, support=None, step=0):
    support = problem.root if support is None else support
    kind, action = decide(support, step)
    if kind == 'stop':
        return {'patch': action, 'versions': len(support)}
    return {'query': action, 'versions': len(support),
            'branches': {obs: policy_tree(problem, decide, child, step + 1)
                         for obs, child in problem.partition(support, action).items()}}

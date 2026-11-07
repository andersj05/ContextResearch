"""Independent bottom-up Bellman verifier; does not call optimizer methods."""
from collections import deque
from fractions import Fraction as F


def verify(problem, claimed_values, claimed_actions):
    root = frozenset(range(len(problem.labels)))
    queue, seen = deque([root]), {root}
    transitions = {}
    for_support = {}
    while queue:
        support = queue.popleft()
        for_support[support] = []
        for action, observations in sorted(problem.observations.items()):
            buckets = {}
            for w in sorted(support):
                buckets.setdefault(observations[w], set()).add(w)
            children = tuple(frozenset(v) for v in buckets.values())
            if len(children) <= 1:
                continue
            transitions[support, action] = children
            for_support[support].append(action)
            for child in children:
                if child not in seen:
                    seen.add(child)
                    queue.append(child)
    values, inequalities = {}, 0
    def mass(s):
        return sum((problem.weights[w] for w in s), F())
    for support in sorted(seen, key=lambda s: (len(s), sorted(s))):
        total = mass(support)
        label_mass = {label: sum((problem.weights[w] for w in support
                                   if problem.labels[w] == label), F()) for label in (0, 1)}
        options = {}
        for label in (0, 1):
            error = 1 - label_mass[label] / total
            if not error or problem.penalty is not None:
                options['stop', label] = error * (problem.penalty or 0)
        for action in for_support[support]:
            children = transitions[support, action]
            if any(values[child] is None for child in children):
                continue
            reading = sum((problem.weights[w] * (problem.overhead +
                F(problem.response_bytes[action][w], 1000)) for w in support), F()) / total
            options['query', action] = reading + sum((mass(child) * values[child]
                                               for child in children), F()) / total
        value = min(options.values()) if options else None
        values[support] = value
        key = tuple(sorted(support))
        assert claimed_values[key] == value, ('value mismatch', key)
        if value is not None:
            assert claimed_actions[key] in options, ('invalid action', key)
            assert options[claimed_actions[key]] == value, ('nonoptimal action', key)
            assert all(other >= value for other in options.values())
        inequalities += len(options)
    assert set(claimed_values) == {tuple(sorted(s)) for s in seen}
    return {'status': 'PASS', 'reachable_posteriors': len(seen),
            'checked_action_values': inequalities, 'root_value': str(values[root])}

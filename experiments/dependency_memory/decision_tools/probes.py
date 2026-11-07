"""Choose diagnostic observations under an explicitly supplied finite loss model.

Hypotheses, prior masses, outcome predictions, repair losses and observation
costs are inputs, not quantities inferred or calibrated by this tool. This
module never executes a test, reads evaluator answers or calls a model.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from functools import lru_cache
import json
import math
from pathlib import Path
import time

VERSION = 'decision-probes-v1'


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f'{name} must be a nonnegative rational number')
    if len(str(value)) > 80:
        raise ValueError(f'{name} is too large')
    try:
        result = Fraction(str(value))
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        raise ValueError(f'{name} must be a finite rational number') from exc
    if result < 0 or max(result.numerator.bit_length(), result.denominator.bit_length()) > 128:
        raise ValueError(f'{name} must be nonnegative and bounded')
    return result


def identifiers(rows, name, maximum):
    if not isinstance(rows, list) or not 1 <= len(rows) <= maximum:
        raise ValueError(f'{name} requires one through {maximum} entries')
    ids = []
    for row in rows:
        identifier = row.get('id') if isinstance(row, dict) else None
        if not isinstance(identifier, str) or not 1 <= len(identifier) <= 120 or identifier in ids:
            raise ValueError(f'{name} needs unique nonempty string IDs')
        ids.append(identifier)
    return ids


def plan(spec, *, observations=None, depth=3, max_states=50000):
    started = time.perf_counter()
    if type(depth) is not int or not 0 <= depth <= 8:
        raise ValueError('Depth must be an integer from zero through eight')
    if type(max_states) is not int or not 1 <= max_states <= 100000:
        raise ValueError('State limit must be an integer from one through 100000')
    if not isinstance(spec, dict):
        raise ValueError('Expected a model object')
    assumptions = spec.get('assumptions')
    units = spec.get('loss_units')
    if not isinstance(assumptions, str) or not assumptions.strip() or len(assumptions) > 4000:
        raise ValueError('Declare the assumptions and provenance of the supplied model')
    if not isinstance(units, str) or not units.strip() or len(units) > 160:
        raise ValueError('Declare a common loss unit for repair errors and probe costs')
    hypotheses = identifiers(spec.get('hypotheses'), 'hypotheses', 32)
    decisions = identifiers(spec.get('decisions'), 'decisions', 16)
    probes = identifiers(spec.get('probes'), 'probes', 10)
    weights = tuple(number(row.get('prior'), 'prior') for row in spec['hypotheses'])
    if not sum(weights):
        raise ValueError('Prior mass must be positive')
    losses, predictions, costs = [], [], []
    for row in spec['decisions']:
        values = row.get('loss')
        if not isinstance(values, dict) or set(values) != set(hypotheses):
            raise ValueError('Every decision needs a loss for exactly every hypothesis')
        losses.append(tuple(number(values[h], 'repair loss') for h in hypotheses))
    for row in spec['probes']:
        values = row.get('outcomes')
        if not isinstance(values, dict) or set(values) != set(hypotheses):
            raise ValueError('Every probe needs an outcome prediction for exactly every hypothesis')
        if any(not isinstance(v, str) or not 1 <= len(v) <= 160 for v in values.values()):
            raise ValueError('Outcome labels must be nonempty bounded strings')
        predictions.append(tuple(values[h] for h in hypotheses))
        costs.append(number(row.get('cost'), 'probe cost'))
    observations = {} if observations is None else observations
    if not isinstance(observations, dict) or not set(observations) <= set(probes):
        raise ValueError('Observations must map known probe IDs to outcome labels')
    if any(not isinstance(label, str) for label in observations.values()):
        raise ValueError('Observed outcomes must be strings')
    active = tuple(i for i, weight in enumerate(weights) if weight and all(
        predictions[probes.index(q)][i] == outcome for q, outcome in observations.items()))
    if not active:
        raise ValueError('Observed outcome has zero prior support; revise the model instead of claiming certainty')
    remaining = tuple(i for i, q in enumerate(probes) if q not in observations)
    depth = min(depth, len(remaining))
    calls = 0

    def mass(state):
        return sum(weights[i] for i in state)

    def terminal(state):
        total = mass(state)
        candidates = [(sum(weights[h] * row[h] for h in state) / total, decisions[i])
                      for i, row in enumerate(losses)]
        return min(candidates)

    def partition(state, q):
        branches = {}
        for h in state:
            branches.setdefault(predictions[q][h], []).append(h)
        return {label: tuple(group) for label, group in sorted(branches.items())}

    @lru_cache(maxsize=None)
    def solve(state, available, steps):
        nonlocal calls
        calls += 1
        if calls > max_states:
            raise ValueError('Planning state limit exceeded; use fewer probes or a smaller depth')
        risk, decision = terminal(state)
        best = (risk, ('stop', decision))
        if not steps:
            return best
        total = mass(state)
        for q in available:
            branches = partition(state, q)
            # A deterministic constant observation cannot improve the decision
            # and consumes nonnegative cost and a step.
            if len(branches) < 2:
                continue
            later = tuple(p for p in available if p != q)
            value = costs[q] + sum(mass(child) / total * solve(child, later, steps-1)[0]
                                   for child in branches.values())
            # Prefer stopping on exact ties; among probes retain stable input order.
            if value < best[0]:
                best = (value, ('probe', q))
        return best

    def entropy(state):
        total = mass(state)
        return -sum(float(weights[h]/total) * math.log2(float(weights[h]/total)) for h in state)

    def policy(state, available, steps):
        value, action = solve(state, available, steps)
        if action[0] == 'stop':
            return {'action': 'stop', 'decision': action[1], 'expected_loss': str(value)}
        q = action[1]
        later = tuple(p for p in available if p != q)
        return {'action': 'probe', 'probe': probes[q], 'expected_total_loss': str(value),
                'cost': str(costs[q]), 'branches': {
                    label: {'probability': str(mass(child)/mass(state)),
                            'next': policy(child, later, steps-1)}
                    for label, child in partition(state, q).items()}}

    baseline_risk, baseline_decision = terminal(active)
    value, _ = solve(active, remaining, depth)
    ranks = []
    for q in remaining:
        branches = partition(active, q)
        posterior_risk = sum(mass(child)/mass(active)*terminal(child)[0] for child in branches.values())
        later = tuple(p for p in remaining if p != q)
        lookahead = None if depth == 0 else costs[q] + sum(
            mass(child)/mass(active)*solve(child, later, depth-1)[0] for child in branches.values())
        info = entropy(active) - sum(float(mass(child)/mass(active))*entropy(child) for child in branches.values())
        ranks.append({'probe': probes[q], 'cost': str(costs[q]),
                      'expected_terminal_loss_after_probe': str(posterior_risk),
                      'myopic_net_value': str(baseline_risk-posterior_risk-costs[q]),
                      'lookahead_total_loss': None if lookahead is None else str(lookahead),
                      'lookahead_net_value': None if lookahead is None else str(baseline_risk-lookahead),
                      'information_gain_bits': round(max(0., info), 9)})
    ranks.sort(key=lambda r: (Fraction(r['lookahead_total_loss']) if r['lookahead_total_loss'] is not None
                             else baseline_risk, r['probe']))
    result = {'version': VERSION, 'loss_units': units, 'model_assumptions': assumptions,
              'scope': 'Exact finite deterministic-observation planning under the supplied prior, losses, costs and depth; no calibrated agent-success claim.',
              'observations': observations,
              'posterior': {hypotheses[h]: str(weights[h]/mass(active)) for h in active},
              'baseline_decision': baseline_decision, 'baseline_expected_loss': str(baseline_risk),
              'expected_total_loss': str(value), 'net_value': str(baseline_risk-value),
              'depth': depth, 'state_limit': max_states, 'policy': policy(active, remaining, depth),
              'ranked_probes': ranks, 'executed_probes': 0,
              'limits': ['Inputs may be subjective or wrong; the tool does not validate them.',
                         'Outcome predictions are deterministic conditional on a hypothesis; all dependence is through that hypothesis.',
                         'Costs are constant per probe and share declared loss units, not automatically tokens, seconds or dollars.',
                         'Model construction and planning overhead must be charged in any agent comparison.',
                         'Stopping is optimal only in this supplied model and horizon; it is not permission to skip required validation.']}
    result.update(states_visited=calls, planning_seconds=time.perf_counter()-started)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('--observations', type=Path)
    parser.add_argument('--depth', type=int, default=3)
    parser.add_argument('--max-states', type=int, default=50000)
    args = parser.parse_args(argv)
    try:
        for path in (args.model, args.observations):
            if path is not None and path.stat().st_size > 200000:
                raise ValueError('Input is larger than the 200000-byte planning limit')
        spec = json.loads(args.model.read_text(encoding='utf-8'))
        observed = json.loads(args.observations.read_text(encoding='utf-8')) if args.observations else None
        print(json.dumps(plan(spec, observations=observed, depth=args.depth, max_states=args.max_states), indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({'error': str(exc)}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())

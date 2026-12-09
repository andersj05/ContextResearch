"""Exact, finite checks for the interval and repair examples in measurement.tex."""

import json
from fractions import Fraction as F
from itertools import product


def check_case(weights, baseline, candidate, bounds, overhead):
    coefficients = [w * (b - h) for w, b, h in zip(weights, baseline, candidate)]
    intervals = []
    contributions = []
    for v, (keep, retry) in zip(coefficients, bounds):
        low, high = retry[0] - keep[1], retry[1] - keep[0]
        intervals.append(sorted((v * low, v * high)))
        contributions.extend(abs(v) * (hi - lo) for lo, hi in (keep, retry))
    predicted = tuple(sum(pair[i] for pair in intervals) - overhead for i in (0, 1))

    # Enumerate each branch-mean corner and price both complete policies directly.
    savings = []
    for corner in product(*(pair for cells in bounds for pair in cells)):
        losses = []
        for policy, fee in ((baseline, 0), (candidate, overhead)):
            total = fee
            for i, (weight, p) in enumerate(zip(weights, policy)):
                keep, retry = corner[2 * i : 2 * i + 2]
                total += weight * ((1 - p) * keep + p * retry)
            losses.append(total)
        savings.append(losses[0] - losses[1])
    assert predicted == (min(savings), max(savings))
    assert predicted[1] - predicted[0] == sum(contributions)
    return predicted


def main():
    weights = (F(4, 5), F(1, 5))
    keep = (F(1, 10), F(1, 10))
    hard = ((F(0), F(1)), (F(0), F(1)))
    cases = [
        ((F(0), F(3, 10)), (F(-9, 100), F(15, 100))),
        ((F(1, 5), F(1, 5)), (F(7, 100), F(7, 100))),
        ((F(15, 100), F(3, 10)), (F(3, 100), F(15, 100))),
    ]
    for retry, expected in cases:
        assert check_case(weights, (1, 1), (0, 1), ((keep, retry), hard), F(1, 100)) == expected

    # Include ties, fractional routing, and coefficients with opposite signs.
    prob = (F(0), F(1, 3), F(1))
    branch_bounds = (((F(1, 8), F(3, 8)), (F(1, 4), F(1, 2))), hard)
    policy_pairs = list(product(product(prob, repeat=2), repeat=2))
    for baseline, candidate in policy_pairs:
        check_case(weights, baseline, candidate, branch_bounds, F(1, 100))
    blind_loss, keep_loss = F(3, 10), F(1, 5)
    worlds = [(blind_loss, informed) for informed in (F(1, 10), F(3, 10))]
    assert {blind for blind, informed in worlds} == {blind_loss}
    assert [keep_loss - informed for blind, informed in worlds] == [F(1, 10), -F(1, 10)]
    print(json.dumps({
        "enumerated_routing_pairs": len(policy_pairs),
        "worked_saving_intervals": [[str(lo), str(hi)] for _, (lo, hi) in cases],
        "informed_retry_savings_under_identical_blind_data": [
            str(keep_loss - informed) for _, informed in worlds
        ],
    }, indent=2))


if __name__ == "__main__":
    main()

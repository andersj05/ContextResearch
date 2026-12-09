"""Reproduce the paper's finite binary-menu and investigator examples.

Run with Python 3.11+ from any directory. Output fractions are exact.
"""

import json
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product


LOSSES = {"guess_0": (0, 1), "guess_1": (1, 0), "verify": (F(1, 4), F(1, 4))}
TARGET_MASS = (F(4, 10), F(3, 10), F(2, 10), F(1, 10))


def menu_risk(menu, p):
    return min((1 - p) * LOSSES[a][0] + p * LOSSES[a][1] for a in menu)


def loss_vertices():
    """The minimum of any menu is affine between consecutive crossings."""
    vertices = {F(0), F(1)}
    for (a0, a1), (b0, b1) in combinations(LOSSES.values(), 2):
        slope_difference = (a1 - a0) - (b1 - b0)
        if slope_difference:
            crossing = F(b0 - a0) / slope_difference
            if 0 < crossing < 1:
                vertices.add(crossing)
    return sorted(vertices)


def envelope_certificate(points, p):
    """Match a feasible posterior mixture to an affine lower bound."""
    mixes = []
    minorants = []
    for (left, low), (right, high) in combinations(points, 2):
        if left <= p <= right:
            weight = (p - left) / (right - left)
            mixes.append(((1 - weight) * low + weight * high, left, right, weight))
        slope = (high - low) / (right - left)
        intercept = low - slope * left
        if all(intercept + slope * vertex <= gap for vertex, gap in points):
            minorants.append((intercept + slope * p, intercept, slope))

    value, left, right, weight = min(mixes)
    lower, intercept, slope = max(minorants)
    assert value == lower
    assert (1 - weight) * left + weight * right == p
    return {"value": value, "points": [left, right], "right_weight": weight,
            "intercept": intercept, "slope": slope}


def posterior_laws():
    # Four equally likely worlds. The last signal keeps the intermediate
    # tag and also reveals the state, so each signal refines its predecessor.
    worlds = [(0, "clear"), (0, "clear"), (0, "ambiguous"), (1, "ambiguous")]
    laws = {}
    for stage, signal in (("initial", lambda x, tag: 0),
                          ("intermediate", lambda x, tag: tag),
                          ("full", lambda x, tag: (tag, x))):
        groups = defaultdict(list)
        for state, tag in worlds:
            groups[signal(state, tag)].append(state)
        masses = defaultdict(F)
        for states in groups.values():
            masses[F(sum(states), len(states))] += F(len(states), len(worlds))
        assert sum(masses.values()) == 1
        assert sum(p * weight for p, weight in masses.items()) == F(1, 4)
        laws[stage] = masses
    assert laws["intermediate"] == {F(0): F(1, 2), F(1, 2): F(1, 2)}
    return laws


def menu_example(prescribed, expected_margins):
    overhead = F(1, 16)
    laws = posterior_laws()
    points = [(p, menu_risk(prescribed, p) - menu_risk(LOSSES, p))
              for p in loss_vertices()]
    posteriors = sorted(set().union(*(law.keys() for law in laws.values())))
    certificates = {p: envelope_certificate(points, p) for p in posteriors}
    records = {}
    for stage, law in laws.items():
        mean_gap = sum(weight * (menu_risk(prescribed, p) - menu_risk(LOSSES, p))
                       for p, weight in law.items())
        worst_gap = sum(weight * certificates[p]["value"] for p, weight in law.items())
        records[stage] = {"net_margin": mean_gap - overhead,
                          "worst_refined_margin": worst_gap - overhead}
    assert [row["net_margin"] for row in records.values()] == expected_margins
    expected_lower = expected_margins if len(prescribed) == 1 else [-overhead] * 3
    assert [row["worst_refined_margin"] for row in records.values()] == expected_lower
    return {"stages": records, "certificates": {str(p): v for p, v in certificates.items()}}


def assignment_risk(assignment, targets, completion, repeated):
    """Unconditional error mass on these targets, under the best final guesses."""
    if repeated:
        worlds = [(0,) * 4, (1,) * 4]
    else:
        worlds = list(product((0, 1), repeat=4))
    observations = defaultdict(lambda: [F(0), F(0)])
    for bits in worlds:
        report = tuple((j, bits[j]) for j in assignment)
        for target in targets:
            mass = TARGET_MASS[target] / len(worlds)
            # The writer sees the target and either the reports or an explicit
            # failure receipt. On failure the fair source is still unknown.
            observations[(target, report)][bits[target]] += mass * completion
            observations[(target, "fallback")][bits[target]] += mass * (1 - completion)
    return sum(min(answer_masses) for answer_masses in observations.values())


def investigator_risks(workers, completion=F(1), repeated=False):
    pairs = [(0, 1), (2, 3)]
    # A duplicate inspection gives no new report. Distinct choices attain
    # the minimum for both independent sources and the repeated-bit control.
    choices = list(combinations(range(4), workers))
    risks = [[assignment_risk(choice, pair, completion, repeated) for choice in choices]
             for pair in pairs]
    # Late advice forces one assignment for both groups. Early advice permits
    # a separate minimizer for each group. The entries already include group mass.
    late = min(sum(by_choice) for by_choice in zip(*risks))
    early = sum(min(by_group) for by_group in risks)
    return {"late": late, "early": early, "gain": late - early}


def investigator_examples():
    single = investigator_risks(1)
    double = investigator_risks(2)
    assert (single["late"], single["early"]) == (F(3, 10), F(1, 5))
    assert (double["late"], double["early"]) == (F(3, 20), F(0))
    repeated = investigator_risks(1, repeated=True)
    assert repeated == {"late": 0, "early": 0, "gain": 0}

    surcharge = F(3, 25)
    threshold = surcharge / double["gain"]
    assert single["gain"] < surcharge < double["gain"] and threshold == F(4, 5)
    reliability = {}
    for u in (F(0), F(1, 2), threshold, F(9, 10), F(1)):
        risks = investigator_risks(2, completion=u)
        assert risks["gain"] == u * double["gain"]
        assert risks["late"] == u * double["late"] + (1 - u) / 2
        assert risks["early"] == u * double["early"] + (1 - u) / 2
        reliability[str(u)] = dict(risks, net_gain=risks["gain"] - surcharge)
    return {"one": single, "two": double, "repeated_bit": repeated,
            "completion_break_even": threshold, "with_fallback": reliability}


def main():
    unit = F(1, 16)
    results = {
        "mandatory_verification": menu_example(("verify",), [-unit, unit, 3 * unit]),
        "verification_unavailable": menu_example(("guess_0", "guess_1"), [-unit, unit, -unit]),
        "investigators": investigator_examples(),
    }
    print(json.dumps(results, indent=2, default=str))


if __name__ == "__main__":
    main()

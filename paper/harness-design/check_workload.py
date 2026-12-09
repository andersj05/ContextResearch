"""Check the single-call workload formulas against enumerated policies, using exact fractions."""

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
import json


@dataclass(frozen=True)
class Fixture:
    # Each row gives the report probabilities conditional on one defect type.
    reports: tuple
    call_fee: F
    test_fee: F
    mistake_loss: F


def loss_line(case, prior, plan, use_test):
    """Enumerate the full tree for a fixed policy; return intercept and slope in model loss m."""
    values = []
    for accurate in (False, True):
        loss = case.test_fee if use_test else F(0)
        for state, state_prob in enumerate((1 - prior, prior)):
            for report, prob in enumerate(case.reports[state]):
                action = plan[report] if use_test else plan[0]
                if action == "model":
                    repair = state if accurate else 1 - state
                    fee = case.call_fee
                else:
                    repair = action
                    fee = F(0)
                loss += state_prob * prob * (fee + case.mistake_loss * (repair != state))
        values.append(loss)
    # At perfect accuracy m is the call fee; at zero accuracy it includes one mistake.
    slope = (values[0] - values[1]) / case.mistake_loss
    return values[1] - slope * case.call_fee, slope


def policy_lines(case, prior):
    actions = (0, 1, "model")
    core = {loss_line(case, prior, (act,), False) for act in actions}
    equipped = core | {
        loss_line(case, prior, plan, True)
        for plan in product(actions, repeat=len(case.reports[0]))
    }
    return core, equipped


def cheapest(lines, m):
    return min(intercept + slope * m for intercept, slope in lines)


def report_risks(case, prior):
    """Compute optimal prescription risk after each positive-probability report."""
    branches = []
    for p0, p1 in zip(*case.reports):
        left, right = (1 - prior) * p0, prior * p1
        if left + right:
            branches.append((left + right, case.mistake_loss * min(left, right) / (left + right)))
    return branches


def check_group(case, prior):
    core, equipped = policy_lines(case, prior)
    base = case.mistake_loss * min(prior, 1 - prior)
    branches = report_risks(case, prior)

    def unclipped(m):
        return min(base, m) - case.test_fee - sum(q * min(risk, m) for q, risk in branches)

    lo, hi = case.call_fee, case.call_fee + case.mistake_loss
    knots = {lo, hi} | {r for r in (base, *(risk for _, risk in branches)) if lo < r < hi}
    ordered = sorted(knots)
    for x, y in zip(ordered, ordered[1:]):
        a, b = unclipped(x), unclipped(y)
        if a * b < 0:
            knots.add(x - a * (y - x) / (b - a))
    # Include all knots of the independent enumerator as well as the proposed formula.
    for (a, b), (c, d) in combinations(equipped, 2):
        if b != d:
            cross = (c - a) / (b - d)
            if lo < cross < hi:
                knots.add(cross)
    ordered = sorted(knots)
    probes = sorted(knots | {(x + y) / 2 for x, y in zip(ordered, ordered[1:])})
    gains = []
    for m in probes:
        gain = cheapest(core, m) - cheapest(equipped, m)
        if gain != max(F(0), unclipped(m)):
            raise ValueError(f"Policy enumeration disagrees at prior={prior}, m={m}")
        gains.append(gain)
    for i, (x, y) in enumerate(zip(probes, probes[1:])):
        if y <= base and gains[i] > gains[i + 1]:
            raise ValueError("Gain decreases on the rising side of the peak")
        if x >= base and gains[i] < gains[i + 1]:
            raise ValueError("Gain increases on the falling side of the peak")
    return len(probes)


def check_workload(reference):
    priors = (F(1, 20), F(1, 5), F(1, 2))
    model_losses = [reference.call_fee + (1 - s) for s in (F(17, 20), F(49, 50), F(1))]
    gains = []
    for prior in priors:
        core, equipped = policy_lines(reference, prior)
        gains.append([cheapest(core, m) - cheapest(equipped, m) for m in model_losses])
    if gains != [[0, 0, F(3, 800)], [F(3, 50), 0, 0], [0, 0, 0]]:
        raise ValueError(f"Unexpected operating savings by risk and accuracy: {gains}")
    # Sample just below, on and above both price boundaries and at zero/uniform shares.
    low_shares = (0, F(159, 600), F(160, 600), F(161, 600), F(1, 3), 1)
    medium_shares = (0, F(9, 600), F(10, 600), F(11, 600), F(1, 3), 1)
    tested = 0
    for low, medium in product(low_shares, medium_shares):
        if low + medium > 1:
            continue
        shares = (low, medium, 1 - low - medium)
        net = [600 * sum(w * g for w, g in zip(shares, group_gains)) - F(3, 5)
               for group_gains in zip(*gains)]
        margins = (medium - F(1, 60), -1, low - F(4, 15))
        for observed, margin in zip(net, margins):
            if (observed > 0, observed == 0) != (margin > 0, margin == 0):
                raise ValueError(f"Wrong purchase decision or tie for shares {shares}: {net}")
        tested += 1
    return tested


def joint_policy_costs(case, prior, wrong_and_report):
    """Enumerate policies from P(model wrong, report | defect), allowing dependence."""
    branches = []
    for y in range(len(case.reports[0])):
        report_mass = [(1 - prior) * case.reports[0][y], prior * case.reports[1][y]]
        for state in (0, 1):
            if not 0 <= wrong_and_report[state][y] <= case.reports[state][y]:
                raise ValueError("Infeasible joint model-error and report probability")
        wrong_mass = (1 - prior) * wrong_and_report[0][y] + prior * wrong_and_report[1][y]
        branches.append({
            0: case.mistake_loss * report_mass[1],
            1: case.mistake_loss * report_mass[0],
            "model": case.call_fee * sum(report_mass) + case.mistake_loss * wrong_mass,
            "stop": case.mistake_loss * sum(report_mass),
        })
    actions = (0, 1, "model", "stop")
    core = min(sum(branch[action] for branch in branches) for action in actions)
    tested = case.test_fee + min(
        sum(branch[action] for branch, action in zip(branches, plan))
        for plan in product(actions, repeat=len(branches))
    )
    return core, tested


def check_sensitivities(reference):
    priors = (F(1, 20), F(1, 5), F(1, 2))
    error = F(3, 20)
    independent = tuple(tuple(error * q for q in row) for row in reference.reports)
    concentrated = ((F(3, 80), F(9, 80)),) * 2
    if any(sum(row) != error for joint in (independent, concentrated) for row in joint):
        raise ValueError("Model accuracy differs between defect types or conditions")

    medium_prior = priors[1]
    positive = (1 - medium_prior) * reference.reports[0][1] + medium_prior * reference.reports[1][1]
    dependence = {}
    for label, medium_joint, expected_medium in (
        ("independent", independent, F(7, 50)),
        ("concentrated", concentrated, F(1, 5)),
    ):
        costs = [joint_policy_costs(reference, p, medium_joint if p == medium_prior else independent)
                 for p in priors]
        medium_core, medium_tested = costs[1]
        operating_gains = [max(0, core - tested) for core, tested in costs]
        if (medium_core != F(1, 5) or medium_tested != expected_medium
                or operating_gains[0] or operating_gains[2]):
            raise ValueError(f"Unexpected group costs for {label} errors: {costs}")
        mean_gain = sum(operating_gains) / 3
        wrong_positive = (1 - medium_prior) * medium_joint[0][1] + medium_prior * medium_joint[1][1]
        dependence[label] = {
            "medium_positive_report_probability": str(positive),
            "medium_model_error_on_positive": str(wrong_positive / positive),
            "medium_model_error_on_negative": str((error - wrong_positive) / (1 - positive)),
            "medium_core_loss": str(medium_core),
            "medium_tested_loss": str(medium_tested),
            "break_even_jobs": str(F(3, 5) / mean_gain) if mean_gain else None,
        }

    # At perfect accuracy, enumerate below, at and above the price tie. Each case has
    # 200 jobs per risk group in expectation and a fixed 3/5 installation fee.
    price_margins = {}
    for fee, expected in ((reference.test_fee, F(3, 20)), (F(83, 4000), F(0)), (F(21, 1000), F(-1, 20))):
        case = Fixture(reference.reports, reference.call_fee, fee, reference.mistake_loss)
        costs = [joint_policy_costs(case, p, ((0, 0), (0, 0))) for p in priors]
        net = 200 * sum(max(0, core - tested) for core, tested in costs) - F(3, 5)
        if net != expected:
            raise ValueError(f"Unexpected 600-job net saving at test fee {fee}: {net}")
        price_margins[str(fee)] = str(net)
    return {"at_85_percent": dependence, "perfect_model_net_saving_by_test_fee": price_margins}


def main():
    symmetric = ((F(3, 4), F(1, 4)), (F(1, 4), F(3, 4)))
    reference = Fixture(symmetric, F(1, 20), F(1, 50), F(1))
    fixtures = [
        reference,
        Fixture(symmetric, F(0), F(1, 50), F(1)),
        Fixture(symmetric, F(1, 10), F(0), F(2)),
        Fixture(((F(1), F(0)), (F(1), F(0))), F(1, 10), F(1, 5), F(1)),
        Fixture(((F(1), F(0)), (F(0), F(1))), F(1, 10), F(1, 7), F(1)),
        Fixture(((F(1, 2), F(1, 2), F(0)), (F(1, 3), F(1, 6), F(1, 2))),
                F(1, 5), F(1, 11), F(3, 2)),
    ]
    priors = (F(0), F(1, 20), F(1, 5), F(1, 2), F(4, 5), F(1))
    probes = sum(check_group(case, prior) for case, prior in product(fixtures, priors))
    print(json.dumps({"fixture_prior_pairs": len(fixtures) * len(priors),
                      "knot_and_midpoint_comparisons": probes,
                      "reference_workload_mixes": check_workload(reference),
                      "constructed_sensitivities": check_sensitivities(reference)}, indent=2))


if __name__ == "__main__":
    main()

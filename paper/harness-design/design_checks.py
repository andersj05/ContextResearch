"""Exact checks for the repair controller and installation example. Run with Python 3.10+."""

from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
import json


TERMINALS = ("repair-0", "repair-1", "delegate", "stop")
# A one-entry tuple chooses immediately. Two entries specify actions after reports 0 and 1.
IMMEDIATE = [(action,) for action in TERMINALS]
AFTER_TEST = list(product(TERMINALS, repeat=2))
ALL_PLANS = IMMEDIATE + AFTER_TEST
PRIORS = (F(1, 20), F(1, 5), F(1, 2))
TEST_ACCURACY = F(3, 4)
TEST_FEE = F(1, 50)
MODEL_FEE = F(1, 20)
MODULE_FEE = F(3, 10)
EPISODES = 600
PORTFOLIOS = ((), ("acquisition",), ("disclosure",), ("acquisition", "disclosure"))


@dataclass(frozen=True)
class Loss:
    terminal: F
    fees: F

    @property
    def total(self):
        return self.terminal + self.fees


def evaluate(plan, prior, model_accuracy):
    """Grade an actual tree by enumerating all eight (type, public report, private cue) outcomes."""
    terminal = fees = F(0)
    test = len(plan) == 2
    for state, public, private in product(range(2), repeat=3):
        state_mass = prior if state else 1 - prior
        public_mass = TEST_ACCURACY if public == state else 1 - TEST_ACCURACY
        private_mass = model_accuracy if private == state else 1 - model_accuracy
        mass = state_mass * public_mass * private_mass
        action = plan[public] if test else plan[0]
        if action == "delegate":
            mistake = private != state
        elif action == "stop":
            mistake = True
        else:
            mistake = action != f"repair-{state}"
        terminal += mass * mistake
        fees += mass * (TEST_FEE * test + MODEL_FEE * (action == "delegate"))
    return Loss(terminal, fees)


@dataclass(frozen=True)
class Line:
    slope: F
    intercept: F

    def value(self, x):
        return self.slope * x + self.intercept


def plan_lines(left, right, loss_at):
    """Each plan's loss is affine in the prior, or in its single model call's error probability."""
    lines = {}
    for plan in ALL_PLANS:
        low, high = loss_at(plan, left), loss_at(plan, right)
        slope = (high - low) / (right - left)
        lines[plan] = Line(slope, low - slope * left)
    return lines


def crossing_points(lines, left, right):
    points = {left, right}
    for one, other in combinations(set(lines.values()), 2):
        if one.slope == other.slope:
            continue
        x = (other.intercept - one.intercept) / (one.slope - other.slope)
        if left < x < right:
            points.add(x)
    return points


def endpoints_and_midpoints(knots):
    knots = sorted(knots)
    return sorted(set(knots) | {(a + b) / 2 for a, b in zip(knots, knots[1:])})


def first_action(plan):
    if len(plan) == 2:
        return "test"
    return "prescribe" if plan[0].startswith("repair-") else plan[0]


def check_controller():
    # By symmetry it suffices to check priors in [0,1/2]. Include both the claimed
    # hinges and every intersection of enumerated trees so each open interval is affine.
    left, right = F(0), F(1, 2)
    lower, upper = F(7, 65), F(13, 35)
    lines = plan_lines(left, right, lambda tree, p: evaluate(tree, p, F(17, 20)).total)
    knots = crossing_points(lines, left, right) | {lower, upper, F(1, 13), F(3, 7)}
    for p in endpoints_and_midpoints(knots):
        costs = {tree: line.value(p) for tree, line in lines.items()}
        best = min(costs.values())
        actual = {first_action(tree) for tree, value in costs.items() if value == best}
        expected = set()
        if p <= lower:
            expected.add("prescribe")
        if lower <= p <= upper:
            expected.add("test")
        if p >= upper:
            expected.add("delegate")
        if p <= F(1, 13):
            tested = TEST_FEE + p
        elif p <= F(3, 7):
            tested = F(7, 100) + 7 * p / 20
        else:
            tested = F(11, 50)
        if actual != expected or min(costs[tree] for tree in AFTER_TEST) != tested:
            raise ValueError(f"Controller formula disagrees with enumerated plans at p={p}")
    return len(knots)


def package_gain(m):
    gains = (max(F(0), 13 * m / 20 - F(7, 100)), max(F(0), F(7, 400) - 11 * m / 40))
    return sum(gains) / len(PRIORS)


def check_package_curve():
    # Here m is expected operating loss for immediate delegation, including the fee.
    left, right = F(1, 20), F(1, 5)
    low_tie, high_tie = F(29, 550), F(73, 650)
    knots = {left, right, F(7, 110), F(7, 65), low_tie, high_tie}
    all_lines = []
    for prior in PRIORS:
        lines = plan_lines(left, right, lambda tree, m: evaluate(tree, prior, 1 + MODEL_FEE - m).total)
        all_lines.append(lines)
        knots |= crossing_points(lines, left, right)
    for m in endpoints_and_midpoints(knots):
        gains = []
        for lines in all_lines:
            plain = min(lines[tree].value(m) for tree in IMMEDIATE)
            equipped = min(line.value(m) for line in lines.values())
            gains.append(plain - equipped)
        gross = sum(gains) / len(PRIORS)
        if gross != package_gain(m):
            raise ValueError(f"Package gain disagrees with enumerated plans at m={m}")
        net = EPISODES * gross - 2 * MODULE_FEE
        if (net > 0) != (m < low_tie or m > high_tie) or (net == 0) != (m in (low_tie, high_tie)):
            raise ValueError(f"Incorrect installation decision or boundary tie at m={m}")
    return len(knots)


def plan_name(plan):
    if len(plan) == 1:
        return plan[0]
    return f"test: 0 -> {plan[0]}, 1 -> {plan[1]}"


def evaluate_portfolio(modules, accuracy):
    feasible = ALL_PLANS if len(modules) == 2 else IMMEDIATE
    choices = {}
    terminals = fees = F(0)
    for prior in PRIORS:
        values = {tree: evaluate(tree, prior, accuracy) for tree in feasible}
        # Resolve equal costs by registry order only for the breakdown and plan name.
        chosen = min(feasible, key=lambda tree: values[tree].total)
        choices[str(prior)] = plan_name(chosen)
        terminals += values[chosen].terminal / len(PRIORS)
        fees += values[chosen].fees / len(PRIORS)
    setup = len(modules) * MODULE_FEE
    return {
        "portfolio": "+".join(modules) or "none",
        "plan_by_prior": choices,
        "mean_terminal_loss": terminals,
        "mean_operating_fees": fees,
        "mean_loss_including_fees": terminals + fees,
        "installation_cost": setup,
        "fleet_total_loss": EPISODES * (terminals + fees) + setup,
    }


def check_examples():
    prior, accuracy = F(1, 5), F(19, 20)
    tested = min(evaluate(tree, prior, accuracy).total for tree in AFTER_TEST)
    delegated = evaluate(("delegate",), prior, accuracy).total
    if (tested, delegated) != (F(21, 200), F(1, 10)):
        raise ValueError("Incorrect 95%-accuracy controller comparison at prior 1/5")
    cases = (
        (F(17, 20), "acquisition+disclosure", F(393, 5)),
        (F(49, 50), "none", F(38)),
        (F(1), "acquisition+disclosure", F(597, 20)),
    )
    results = []
    for accuracy, expected_portfolio, expected_loss in cases:
        portfolios = [evaluate_portfolio(modules, accuracy) for modules in PORTFOLIOS]
        winner = min(portfolios, key=lambda entry: entry["fleet_total_loss"])
        if winner["portfolio"] != expected_portfolio or winner["fleet_total_loss"] != expected_loss:
            raise ValueError(f"Unexpected optimum at accuracy {accuracy}")
        results.append({
            "accuracy": accuracy,
            "gross_package_gain_per_job": package_gain(1 - accuracy + MODEL_FEE),
            "fleet_total_by_portfolio": {p["portfolio"]: p["fleet_total_loss"] for p in portfolios},
            "optimizer": winner,
        })
    return results


def main():
    output = {
        "scope": "Exact finite mathematical illustration with equal frequencies of the three observed priors",
        "plan_registry": {
            "immediate_decisions": list(TERMINALS),
            "immediate_plans": len(IMMEDIATE),
            "test_contingent_plans": len(AFTER_TEST),
            "outcomes_per_plan": 8,
            "priors": PRIORS,
            "jobs": EPISODES,
            "public_test_accuracy": TEST_ACCURACY,
            "public_test_fee": TEST_FEE,
            "delegation_fee": MODEL_FEE,
            "installation_cost_per_module": MODULE_FEE,
            "required_for_test": list(PORTFOLIOS[-1]),
        },
        "affine_checks": {
            "prior_knots_including_ties": check_controller(),
            "model_risk_knots_including_ties": check_package_curve(),
            "method": "Compare all knots and one midpoint of every interval of constant line ordering",
        },
        "examples": check_examples(),
    }
    print(json.dumps(output, indent=2, default=str))


if __name__ == "__main__":
    main()

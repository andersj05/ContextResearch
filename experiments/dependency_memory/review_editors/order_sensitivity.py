"""Post-run, order-conditional randomization sensitivity for the two fresh-editor contrasts."""
import argparse
from collections import Counter
from itertools import combinations, permutations, product

from ..repair_check_pilot.intake import read
from .design import ARMS, OUT, write_json


def compare(blocks, left, right):
    """Keep each time slot's public outcome and the third arm's slots fixed."""
    orders = [tuple(row["arm"] for row in block) for block in blocks]
    scores = [[int(row["public"]) for row in block] for block in blocks]
    def margin(order, values):
        return values[order.index(left)] - values[order.index(right)]
    observed = sum(margin(order, values) for order, values in zip(orders, scores))
    swap = {left: right, right: left}
    hist = Counter()
    for flips in product((False, True), repeat=len(blocks)):
        candidate = [tuple(swap.get(a, a) for a in o) if f else o for o, f in zip(orders, flips)]
        if sorted(Counter(candidate).values()) == [1, 1, 1, 1, 2, 2]:
            hist[sum(margin(o, values) for o, values in zip(candidate, scores))] += 1

    # Independent enumeration starts from the two doubled orders and consumes
    # available orders per block, instead of flipping the realized schedule.
    held = (set(ARMS) - {left, right}).pop()
    available = list(permutations(ARMS))
    other = Counter()
    def assign(block, remaining, total):
        if block == len(blocks):
            other[total] += 1
            return
        for order in available:
            if remaining[order] and order.index(held) == orders[block].index(held):
                remaining[order] -= 1
                assign(block + 1, remaining, total + margin(order, scores[block]))
                remaining[order] += 1
    for doubled in combinations(available, 2):
        assign(0, Counter(available + list(doubled)), 0)
    if hist != other or hist != Counter({-k: n for k, n in hist.items()}):
        raise ValueError("conditional enumeration mismatch")
    upper = sum(n for k, n in hist.items() if k >= observed)
    return dict(left=left, right=right, fixed=held, observed_margin=observed,
                conditional_schedules=sum(hist.values()), upper_tail=upper, p=upper/sum(hist.values()),
                histogram={str(k): n for k, n in sorted(hist.items())})


def calculate():
    rows = read(OUT / "summary.json")["rows"]
    blocks = [[r for r in rows if r["block"] == block] for block in range(1, 9)]
    return [compare(blocks, a, b) for a, b in (("decision", "full"), ("full", "without"))]


def verify():
    results = calculate()
    if results != read(OUT / "order-sensitivity.json"):
        raise ValueError("saved conditional randomization sensitivity differs")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.write:
        path = OUT / "order-sensitivity.json"
        if path.exists():
            raise FileExistsError(path)
        write_json(path, calculate())
    print(verify())

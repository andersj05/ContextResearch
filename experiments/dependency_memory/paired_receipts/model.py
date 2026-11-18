"""Prices of public receipt designs and the optimal one-bit binary lookup."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations


@dataclass(frozen=True)
class Pair:
    """Directional request masses may already include the chance of this pair."""

    demand: tuple
    free_companion: tuple
    price: tuple

    def __post_init__(self):
        if any(len(v) != 2 for v in (self.demand, self.free_companion, self.price)):
            raise ValueError("A pair must have two endpoints")
        if min(self.demand) < 0 or min(self.price) <= 0 or any(not 0 <= p <= 1 for p in self.free_companion):
            raise ValueError("Invalid demand, recovery price or availability")

    def gains(self):
        literal = [w * cost for w, cost in zip(self.demand, self.price)]
        difference = 0
        for i, (mass, free, cost) in enumerate(zip(self.demand, self.free_companion, self.price)):
            difference += mass * (free * cost + (1 - free) * max(0, cost - self.price[1 - i]))
        return (*literal, difference)


def best_saving(pairs, capacity):
    if not isinstance(capacity, int) or capacity < 0:
        raise ValueError("Capacity must be a nonnegative integer in alphabet symbols")
    return sum(sorted((max(pair.gains()) for pair in pairs), reverse=True)[:capacity])


@dataclass(frozen=True)
class Receipt:
    """Public descriptor. Only the encoded Boolean depends on the current patch."""

    literal: bool
    pattern: tuple

    def encode(self, row):
        if self.literal or len(self.pattern) == 1:
            index, _ = self.pattern[0]
            if row[index] not in "PF":
                raise ValueError("Two-sided decoding requires a binary outcome at its public address")
            return row[index] == self.pattern[0][1]
        return all(row[index] == sign for index, sign in self.pattern)

    def decode(self, bit):
        if self.literal or len(self.pattern) == 1:
            index, sign = self.pattern[0]
            return {index: sign if bit else ("F" if sign == "P" else "P")}
        return dict(self.pattern) if bit else {}


def first_literal(weights):
    if not weights or max(weights) <= 0:
        raise ValueError("No requested target")
    index = max(range(len(weights)), key=weights.__getitem__)
    return Receipt(True, ((index, "P"),))


def fit_receipt(rows, weights, masses=None):
    """Exact empirical optimum by row subsets. Tie rules use public address order."""
    literal = first_literal(weights)
    if min(weights) < 0 or not rows or any(len(row) != len(weights) or set(row) - {"P", "F"} for row in rows):
        raise ValueError("Training requires complete binary vectors and nonnegative request weights")
    if masses is None:
        masses = [1] * len(rows)
    if len(masses) != len(rows) or min(masses) <= 0:
        raise ValueError("Positive training masses must match rows")
    candidates = {literal}
    for size in range(1, len(rows) + 1):
        for subset in combinations(rows, size):
            pattern = tuple((i, col[0]) for i, col in enumerate(zip(*subset))
                            if weights[i] > 0 and len(set(col)) == 1)
            if len(pattern) >= 2:
                candidates.add(Receipt(False, pattern))

    def rank(receipt):
        scope_weight = sum(weights[i] for i, _ in receipt.pattern)
        matching = sum(mass for row, mass in zip(rows, masses) if receipt.literal or receipt.encode(row))
        return (-scope_weight * matching, not receipt.literal, -len(receipt.pattern), receipt.pattern)

    return min(candidates, key=rank)


def binary_pair_hit(majority_probability, free_probability):
    """Equal endpoint demand and prices, iid nondegenerate Bernoulli outcomes."""
    t, p = majority_probability, free_probability
    if not Fraction(1, 2) <= t < 1 or not 0 <= p <= 1:
        raise ValueError("Expected full-support binary inputs and a probability of disclosure")
    return max(Fraction(1, 2), p, (1 - p) * t * t + p * t)

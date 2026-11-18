"""Optimize actual decision trees on every cell, without entropy or a linear-code restriction."""

from fractions import Fraction
from functools import lru_cache
from itertools import product

from .model import Pair, best_saving, binary_pair_hit


# Each four-tuple counts (ask A without/with free B, ask B without/with free A).
PROFILES = (
    ((4, 0, 4, 0), (1, 1)), ((3, 1, 3, 1), (1, 1)),
    ((2, 2, 2, 2), (1, 1)), ((1, 3, 1, 3), (1, 1)), ((0, 4, 0, 4), (1, 1)),
    ((4, 1, 1, 0), (7, 2)), ((0, 2, 5, 1), (2, 7)), ((4, 0, 0, 1), (1, 1)),
)


def design(profile):
    (a0, a1, b0, b1), price = profile
    return Pair((a0 + a1, b0 + b1), (Fraction(a1, a0 + a1), Fraction(b1, b0 + b1)), price)


def direct(profile):
    (a0, a1, b0, b1), (ca, cb) = profile
    return (a0 + a1) * ca + (b0 + b1) * cb


@lru_cache(maxsize=10000)
def cell_costs(q, counts, prices):
    """Costs times world multiplicity for each direction and disclosure state."""
    mass = sum(counts)
    costs = []
    for direction in (0, 1):
        possible = [set() for _ in range(q)]
        frequency = [0] * q
        for index, count in enumerate(counts):
            if count:
                left, right = divmod(index, q)
                target, companion = (left, right) if direction == 0 else (right, left)
                possible[companion].add(target)
                frequency[companion] += count
        target_price, companion_price = prices[direction], prices[1 - direction]
        after_companion = target_price * sum(n for n, values in zip(frequency, possible) if len(values) > 1)
        before_companion = 0
        if len(set().union(*possible)) > 1:
            before_companion = min(target_price * mass, companion_price * mass + after_companion)
        costs.extend((before_companion, after_companion))
    return tuple(costs)


def score_cell(q, table, profile):
    demand, prices = profile
    return sum(n * cost for n, cost in zip(demand, cell_costs(q, table, prices)))


def one_pair(q, masses, profiles):
    """Every labeled final map. Preprice possible cells to keep enumeration small."""
    n = q * q
    prices = []
    for mask in range(1 << n):
        table = tuple(m if mask & (1 << k) else 0 for k, m in enumerate(masses))
        prices.append([score_cell(q, table, profile) for profile in profiles])
    best = [direct(profile) * sum(masses) for profile in profiles]
    maps = 0
    for labels in product(range(q), repeat=n):
        cells = [0] * q
        for world, label in enumerate(labels):
            cells[label] |= 1 << world
        for i in range(len(profiles)):
            best[i] = min(best[i], sum(prices[cell][i] for cell in cells))
        maps += 1
    return maps, best


def two_pairs():
    # Each code maps sixteen equiprobable worlds into two parent states. The
    # one-bit child can forward the whole parent after either pair is named.
    mixes = ((0, 0), (4, 4), (1, 3), (5, 6), (6, 7), (3, 5))
    tables = list(product(range(5), repeat=4))
    price = {table: [score_cell(2, table, p) + score_cell(2, tuple(4 - x for x in table), p)
                     for p in PROFILES] for table in tables}
    groups = [[sum(1 << w for w in range(16) if key(w) == state) for state in range(4)]
              for key in (lambda w: w // 4, lambda w: w % 4)]
    best = [16 * (direct(PROFILES[i]) + direct(PROFILES[j])) for i, j in mixes]
    for mask in range(1 << 16):
        left, right = [price[tuple((mask & group).bit_count() for group in pair)] for pair in groups]
        for k, (i, j) in enumerate(mixes):
            best[k] = min(best[k], left[i] + right[j])
    result = []
    for (i, j), num in zip(mixes, best):
        profiles = [PROFILES[i], PROFILES[j]]
        predicted = sum(map(direct, profiles)) - best_saving(list(map(design, profiles)), 1)
        if num != 16 * predicted:
            raise ValueError("A shared two-pair encoder contradicts the allocation theorem")
        result.append({"profiles": [i, j], "minimum_mean_paid_cost":
                       str(Fraction(num, 16 * sum(sum(p[0]) for p in profiles)))})
    return result


def general_binary_receipts():
    """A separate exhaustive test of the two-cell structural argument on four bits."""
    worlds = list(product((0, 1), repeat=4))
    laws = ([1] * 16, [3 ** sum(x) for x in worlds], [1 + (i * i % 13) for i in range(16)],
            [int(x[0] == x[2]) * (1 + sum(x)) for x in worlds])
    demands = ((1, 1, 1, 1), (2, 1, 1, 3), (1, 6, 0, 2), (2, 0, 3, 1))
    coordinate_masks = [sum(1 << i for i, x in enumerate(worlds) if x[j]) for j in range(4)]
    full = (1 << len(worlds)) - 1
    rows = []
    for mass, weights in zip(laws, demands):
        total_mass = sum(mass)
        best_pattern = max(weights) * total_mass
        for pattern in product((-1, 0, 1), repeat=4):
            ids = [j for j, x in enumerate(pattern) if x >= 0]
            matching = sum(w for x, w in zip(worlds, mass) if all(x[j] == pattern[j] for j in ids))
            best_pattern = max(best_pattern, matching * sum(weights[j] for j in ids))
        # Cell probabilities can vanish in the scoring law. The whole Boolean
        # cube remains admissible when determining which answers are safe.
        probability = [0] * (full + 1)
        value = [0] * (full + 1)
        for cell in range(1, full + 1):
            pivot = cell & -cell
            probability[cell] = probability[cell ^ pivot] + mass[pivot.bit_length() - 1]
            fixed = sum(w for w, mask in zip(weights, coordinate_masks) if cell & mask in (0, cell))
            value[cell] = probability[cell] * fixed
        exhaustive = max(value[cell] + value[full ^ cell] for cell in range(full + 1))
        if exhaustive != best_pattern:
            raise ValueError("Arbitrary Boolean receipt beats the pattern formula")
        rows.append(str(Fraction(exhaustive, total_mass * sum(weights))))
    return rows


def check():
    uniform = {}
    for q in (2, 3):
        maps, best = one_pair(q, [1] * (q * q), PROFILES)
        for profile, value in zip(PROFILES, best):
            if value != q * q * (direct(profile) - max(design(profile).gains())):
                raise ValueError("Unrestricted final coding contradicts the priced formula")
        uniform[str(q)] = {"labeled_maps": maps, "profiles": len(best),
                           "mean_cost": [str(Fraction(n, q * q * sum(p[0]))) for p, n in zip(PROFILES, best)]}
    biased = []
    for high, low in ((1, 1), (2, 1), (3, 1), (7, 1)):
        mass = (high * high, high * low, high * low, low * low)
        profiles = PROFILES[:5]
        _, best = one_pair(2, mass, profiles)
        hits = [1 - Fraction(v, sum(mass) * sum(p[0])) for v, p in zip(best, profiles)]
        expected = [binary_pair_hit(Fraction(high, high + low), Fraction(i, 4)) for i in range(5)]
        if hits != expected:
            raise ValueError("Biased-pair Boolean classification failed")
        biased.append({"majority": str(Fraction(high, high + low)), "hit_rates": list(map(str, hits))})
    return {"single_uniform_pair": uniform, "two_pair_parent_maps": 65536, "two_pair_profiles": two_pairs(),
            "biased_binary_pairs": biased, "four_bit_receipt_maps": 65536,
            "four_bit_laws": general_binary_receipts()}

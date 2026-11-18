"""Two public centers in two ordinary ID fields, with no extra mode bit."""

from itertools import product
from math import comb

from . import sparse


MODES = ("plain", "exact_base", "two_centers")


def pack(n, left, right):
    return (left << n.bit_length()) | right


def encode(n, failures, base, mode):
    if n < 2 or mode not in MODES or any(not 0 <= i < n for i in failures | (base or set())):
        raise ValueError("Invalid reference receipt input")
    if mode == "plain" or len(failures) <= 2:
        return sparse.encode(failures, n, 2, plain=True)
    if base is not None:
        changed = sorted(i + 1 for i in failures ^ base)
        if not changed:
            return pack(n, 1, 1)
        if mode == "two_centers" and len(changed) <= 2:
            return pack(n, 0, changed[0]) if len(changed) == 1 else pack(n, changed[1], changed[0])
    return pack(n, 2, 2)


def decode(n, word, base, mode):
    if n < 2 or mode not in MODES or not 0 <= word < (1 << (2 * n.bit_length())):
        raise ValueError("Invalid reference receipt word")
    if mode == "plain":
        return sparse.decode(word, n, 2, plain=True)
    left, right = divmod(word, 1 << n.bit_length())
    if max(left, right) > n:
        raise ValueError("Field outside the dictionary")
    if left == right:
        if left == 0:
            return set()
        if left == 2:
            return None
        if left == 1 and base is not None:
            return set(base)
        raise ValueError("Reserved repeated field")
    if right == 0 or 0 < left < right:
        return {v - 1 for v in (left, right) if v}
    if base is None or mode != "two_centers":
        raise ValueError("No public mode for a difference from the base")
    return base ^ {v - 1 for v in (left, right) if v}


def union_size(n, distance):
    """Number of different masks in two radius-two Hamming balls."""
    intersection = sum(comb(distance, a) * comb(n - distance, b)
                       for a in range(min(2, distance) + 1) for b in range(min(2, n - distance) + 1)
                       if a + b <= 2 and distance - a + b <= 2)
    return 2 * sparse.pattern_count(n, 2) - intersection


def exhaustive():
    round_trips = 0
    invalid_words = 0
    for n in range(2, 9):
        masks = [{i for i in range(n) if mask & (1 << i)} for mask in range(1 << n)]
        for base in masks:
            covered = 0
            for failures in masks:
                for mode in MODES:
                    possible = (len(failures) <= 2 or
                                mode in ("exact_base", "two_centers") and failures == base or
                                mode == "two_centers" and len(failures ^ base) <= 2)
                    expected = failures if possible else None
                    if decode(n, encode(n, failures, base, mode), base, mode) != expected:
                        raise ValueError("Reference-code round trip failed")
                    round_trips += 1
                    if mode == "two_centers" and possible:
                        covered += 1
            if covered != union_size(n, len(base)):
                raise ValueError("Hamming ball union size disagrees with membership")
            for left, right in product(range(1 << n.bit_length()), repeat=2):
                invalid = max(left, right) > n or left == right > 2
                try:
                    result = decode(n, pack(n, left, right), base, "two_centers")
                except ValueError:
                    if not invalid:
                        raise
                    invalid_words += 1
                else:
                    if invalid or (result is None) != (left == right == 2):
                        raise ValueError("Malformed field accepted or confused with an ordinary value")
    return {"round_trips": round_trips, "malformed_words_rejected": invalid_words}

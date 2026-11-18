"""Exact message count for complete sparse runs and two true failures on overflow."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import comb, isqrt

from . import replay


def sparse_count(n):
    return 1 + n + comb(n, 2)


def capacity(n):
    if n < 3:
        raise ValueError("Need at least three test IDs for overflow")
    return 1 + n * n - n * n // 4


def pair_rank(a, b):
    return comb(b, 2) + a


def pair_from_rank(word):
    b = (1 + isqrt(1 + 8 * word)) // 2
    return word - comb(b, 2), b


def encode(n, failed):
    capacity(n)
    ids = sorted(failed)
    if len(set(ids)) != len(ids) or any(not 0 <= i < n for i in ids):
        raise ValueError("Invalid failure IDs")
    if not ids:
        return 0
    if len(ids) == 1:
        return 1 + ids[0]
    if len(ids) == 2:
        return 1 + n + pair_rank(*ids)
    cut = n // 2
    if ids[1] < cut:
        return sparse_count(n) + pair_rank(*ids[:2])
    a, b = [v - cut for v in ids if v >= cut][:2]
    return sparse_count(n) + comb(cut, 2) + pair_rank(a, b)


def decode(n, word):
    if not 0 <= word < capacity(n):
        raise ValueError("Unused witness codeword")
    if word == 0:
        return True, set()
    if word <= n:
        return True, {word - 1}
    if word < sparse_count(n):
        return True, set(pair_from_rank(word - 1 - n))
    local = word - sparse_count(n)
    cut = n // 2
    if local < comb(cut, 2):
        return False, set(pair_from_rank(local))
    return False, {cut + i for i in pair_from_rank(local - comb(cut, 2))}


def enumerate_families(n):
    """Search all possible families of admissible witness pairs independently."""
    edges = list(combinations(range(n), 2))
    triple_masks = [sum(1 << edges.index(pair) for pair in combinations(triple, 2))
                    for triple in combinations(range(n), 3)]
    best = min(code.bit_count() for code in range(1 << len(edges))
               if all(code & triangle for triangle in triple_masks))
    return {"families": 1 << len(edges), "minimum_dense_messages": best}


def build():
    minima = {str(n): enumerate_families(n) for n in range(3, 7)}
    for key, row in minima.items():
        n = int(key)
        if row["minimum_dense_messages"] + sparse_count(n) != capacity(n):
            raise ValueError("Brute-force witness family differs from the exact optimum")
    round_trips = 0
    for n in range(3, 11):
        words = set()
        for mask in range(1 << n):
            failed = {i for i in range(n) if mask & (1 << i)}
            word = encode(n, failed)
            complete, answer = decode(n, word)
            if complete != (len(failed) <= 2) or not answer <= failed or len(answer) != min(2, len(failed)):
                raise ValueError("Invalid witness or completeness assertion")
            words.add(word)
            round_trips += 1
        if words != set(range(capacity(n))):
            raise ValueError("Constructed code misses an optimum message")

    grades = replay.OUT / "grade-inputs.json"
    refs = replay.OUT / "reference-transfer.json"
    scopes = {"nov16_round_two": {key: len(s["dictionary"]) for key,s in replay.read(grades)["issues"].items()}}
    raw = replay.read(refs)
    for label in ("development", "separate_transfer"):
        scopes[label] = {key: value["dictionary_entries"] for key,value in raw[label]["tasks"].items()}
    widths = {}
    saved = Counter()
    extra = Counter()
    for label, group in scopes.items():
        widths[label] = {}
        for key, n in group.items():
            words = capacity(n)
            bits = (words - 1).bit_length()
            plain = 2 * n.bit_length()
            escape = sparse_count(n).bit_length()
            widths[label][key] = {"n": n, "minimum_messages": words, "minimum_bits": bits,
                                  "two_fields_bits": plain, "sparse_or_escape_minimum_bits": escape}
            saved[str(plain - bits)] += 1
            extra[str(bits - escape)] += 1
    bindings = (grades, refs, replay.PACKAGE / "witness_capacity.py")
    return {"source_sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in bindings},
            "family_minima": minima, "round_trips": round_trips, "widths": widths,
            "bits_saved_over_two_fields": dict(saved), "bits_added_over_sparse_or_escape": dict(extra)}


def verify():
    answer = build()
    if answer != replay.read(replay.OUT / "witness-capacity.json"):
        raise ValueError("Witness capacity evidence differs from regeneration")
    return sum(row["families"] for row in answer["family_minima"].values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    if parser.parse_args().action == "build":
        replay.save(replay.OUT / "witness-capacity.json", build())
    else:
        print(f"Verified optimum across {verify()} candidate witness families")

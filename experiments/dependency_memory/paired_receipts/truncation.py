"""Preserve exact sparse vectors and actionable failures on dense vectors."""

import argparse
from collections import Counter
import json
from math import comb
from hashlib import sha256

from . import replay, sparse


MODES = ("overflow", "prefix", "ordered", "flag", "ordered_with_base")


def pack(fields, width):
    word = 0
    for field in fields:
        word = (word << width) | field
    return word


def make_word(n, k, failed, mode, base=None):
    if not 2 <= k <= n or mode not in MODES or any(not 0 <= i < n for i in failed):
        raise ValueError("Invalid truncated receipt")
    if mode == "overflow":
        return sparse.encode(failed, n, k, plain=True)
    prefix = [i + 1 for i in sorted(failed)[:k]]
    truncated = len(failed) > k
    if truncated and mode == "ordered_with_base" and base == failed:
        prefix = [1, 1]
    elif truncated and mode in ("ordered", "ordered_with_base"):
        prefix.reverse()
    word = pack(prefix + [0] * (k - len(prefix)), n.bit_length())
    return (word << 1) + int(truncated) if mode == "flag" else word


def read_word(n, k, word, mode, base=None):
    if not 2 <= k <= n or mode not in MODES or word < 0:
        raise ValueError("Invalid receipt header")
    if mode == "overflow":
        answer = sparse.decode(word, n, k, plain=True)
        return (False, set()) if answer is None else (True, answer)
    truncated = False
    if mode == "flag":
        word, truncated = divmod(word, 2)
    width = n.bit_length()
    if word.bit_length() > k * width:
        raise ValueError("Receipt wider than contracted")
    fields = [(word >> (j * width)) & ((1 << width) - 1) for j in reversed(range(k))]
    if mode == "ordered_with_base" and base is not None and fields == [1, 1] + [0] * (k - 2):
        return True, set(base)
    values = [i for i in fields if i]
    if fields != values + [0] * (k - len(values)) or any(i > n for i in values) or len(values) != len(set(values)):
        raise ValueError("Invalid padding or index")
    if values != sorted(values):
        if mode not in ("ordered", "ordered_with_base") or len(values) != k or values != sorted(values, reverse=True):
            raise ValueError("Unexpected list order")
        truncated = True
    if mode == "prefix" and len(values) == k:
        truncated = True
    if truncated and len(values) != k:
        raise ValueError("Truncation requires a full prefix")
    return not truncated, {i - 1 for i in values}


def small_check():
    comparisons = 0
    for n in range(2, 10):
        base = {i for i in range(n) if i % 2}
        for k in range(2, min(4, n) + 1):
            for mask in range(1 << n):
                failed = {i for i in range(n) if mask & (1 << i)}
                for mode in MODES:
                    complete, found = read_word(n, k, make_word(n, k, failed, mode, base), mode, base)
                    width = k * n.bit_length() + int(mode == "flag")
                    if make_word(n, k, failed, mode, base).bit_length() > width:
                        raise ValueError("Hidden bit")
                    if complete != (len(failed) <= k and (mode != "prefix" or len(failed) < k)
                                    or mode == "ordered_with_base" and failed == base):
                        raise ValueError("False or missing completeness claim")
                    expected = failed if complete else (set() if mode == "overflow" else set(sorted(failed)[:k]))
                    if found != expected:
                        raise ValueError("Incorrect failure witness")
                    comparisons += 1
    return comparisons


def measure(rows):
    totals = {mode: Counter() for mode in MODES}
    sizes = set()
    strict = []
    for ident, n, failed, base in rows:
        sizes.add(n)
        if sum(comb(n, i) for i in range(4)) <= 1 << (2 * n.bit_length()):
            raise ValueError("Counting obstruction to three guaranteed failures does not hold on this scope")
        for mode in MODES:
            word = make_word(n, 2, failed, mode, base)
            complete, found = read_word(n, 2, word, mode, base)
            if not found <= failed or (complete and found != failed):
                raise ValueError("Unsafe certification")
            known = n if complete else len(found)
            totals[mode].update(patches=1, complete_vectors=int(known == n), requests=n, resolved=known,
                                failures=len(failed), resolved_failures=len(found), wrong=0)
        if len(failed) > 2:
            strict.append({"patch": ident, "actual_failures": len(failed),
                           "ordered_witness_ids": sorted(failed)[:2], "matches_base": failed == base})
    return {"strategies": {name: dict(counts) for name, counts in totals.items()}, "overflow_examples": strict,
            "dictionary_sizes": sorted(sizes), "plain_payload_bits": [2 * min(sizes).bit_length(), 2 * max(sizes).bit_length()]}


def build():
    inp = replay.OUT / "grade-inputs.json"
    transferred = replay.OUT / "reference-transfer.json"
    original = []
    for data in replay.read(inp)["issues"].values():
        for name, patch in data["patches"].items():
            if "--r2--" in name:
                row = patch["vector"]
                if set(row) - {"P", "F"}:
                    raise ValueError("The original binary-domain check no longer holds")
                original.append((name, len(row), {i for i, sign in enumerate(row) if sign == "F"}, None))
    results = {"nov16_round_two": measure(original)}
    comparison = replay.read(transferred)
    for label in ("development", "separate_transfer"):
        rows = []
        for task in comparison[label]["tasks"].values():
            base = None if task["base_failures"] is None else set(task["base_failures"])
            for name, patch in task["patches"].items():
                if not patch["scope_valid"]:
                    raise ValueError("Missing binary scope cannot be used to certify a failure")
                rows.append((name, task["dictionary_entries"], set(patch["failed_indices"]), base))
        results[label] = measure(rows)
    paths = [inp, transferred, replay.PACKAGE / "TRUNCATION.md", replay.PACKAGE / "truncation.py"]
    return {"bindings": {p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            "finite_round_trips": small_check(), "cohorts": results}


def verify():
    data = build()
    if data != replay.read(replay.OUT / "partial-answers.json"):
        raise ValueError("Partial receipt outcomes differ from the stored result")
    return data["finite_round_trips"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    if parser.parse_args().action == "build":
        replay.save(replay.OUT / "partial-answers.json", build())
    else:
        print(json.dumps({"partial_receipt_checks": verify()}))

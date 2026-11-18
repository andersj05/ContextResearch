"""Decode every individual test outcome implied by a known first-k policy."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256

from . import replay, truncation


MODES = ("prefix", "ordered", "flag")


def implied(n, k, word, mode):
    """Return the failure and pass sets common to every source of this word."""
    complete, failures = truncation.read_word(n, k, word, mode)
    if complete:
        return failures, set(range(n)) - failures
    last = max(failures)
    passes = set(range(last + 1)) - failures
    if mode != "prefix" and n - last == 2:
        failures.add(last + 1)
    return failures, passes


def check_preimages():
    checked = 0
    for n in range(2, 10):
        all_ids = set(range(n))
        for k in range(2, min(n, 4) + 1):
            for mode in MODES:
                fibers = defaultdict(list)
                for mask in range(1 << n):
                    failures = {i for i in all_ids if mask & (1 << i)}
                    fibers[truncation.make_word(n, k, failures, mode)].append(failures)
                for word, possible in fibers.items():
                    expected = set.intersection(*possible), all_ids - set.union(*possible)
                    if implied(n, k, word, mode) != expected:
                        raise ValueError("Decoder disagrees with the full message preimage")
                    checked += 1
    return checked


def cohort_rows():
    grades = replay.read(replay.OUT / "grade-inputs.json")
    for issue in grades["issues"].values():
        for patch, entry in issue["patches"].items():
            if "--r2--" in patch:
                row = entry["vector"]
                if set(row) - {"P", "F"}:
                    raise ValueError("Incomplete binary vector")
                yield "nov16_round_two", len(row), {i for i, sign in enumerate(row) if sign == "F"}
    reference = replay.read(replay.OUT / "reference-transfer.json")
    for cohort in ("development", "separate_transfer"):
        for task in reference[cohort]["tasks"].values():
            for patch in task["patches"].values():
                if not patch["scope_valid"]:
                    raise ValueError("Incomplete transfer scope")
                yield cohort, task["dictionary_entries"], set(patch["failed_indices"])


def build():
    scores = defaultdict(lambda: {mode: Counter() for mode in MODES})
    for cohort, n, failures in cohort_rows():
        for mode in MODES:
            word = truncation.make_word(n, 2, failures, mode)
            found, passed = implied(n, 2, word, mode)
            if not found <= failures or passed & failures:
                raise ValueError("Invalid inferred outcome")
            known = len(found) + len(passed)
            scores[cohort][mode].update(patches=1, complete_vectors=int(known == n), requests=n,
                                        resolved=known, failures=len(failures), resolved_failures=len(found), wrong=0)
    for counters in scores.values():
        if counters["ordered"] != counters["flag"]:
            raise ValueError("Order and explicit flag must convey the same information")
    paths = (replay.PACKAGE / "PREFIX_DECODING.md", replay.PACKAGE / "prefix_inference.py",
             replay.PACKAGE / "truncation.py", replay.OUT / "grade-inputs.json", replay.OUT / "reference-transfer.json")
    return {"bindings": {p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            "finite_message_preimages": check_preimages(), "cohorts": dict(scores)}


def verify():
    actual = build()
    if actual != replay.read(replay.OUT / "prefix-inference.json"):
        raise ValueError("Prefix decoder evidence differs from regeneration")
    return actual["finite_message_preimages"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    if parser.parse_args().action == "build":
        replay.save(replay.OUT / "prefix-inference.json", build())
    else:
        print(f"Verified {verify()} complete message preimages")

"""Exact parent size for a one-bit second handoff before revealing the reference."""

from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse
import json

from ..paired_receipts import replay
from .finite import partitions

PACKAGE = Path(__file__).resolve().parent
OUT = replay.RESULTS / "scope_handoff_2026-11-23" / "timing-evidence.json"


def linear_rank(values):
    basis = {}
    for value in values:
        while value:
            pivot = value.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = value
                break
            value ^= basis[pivot]
    return len(basis)


def parent_width(profiles):
    """Map admitted changes to decision profiles. None means the final bit cannot suffice."""
    if profiles.get(0) != 0:
        raise ValueError("No change must be admitted and have the zero profile")
    basis = {}
    for change, profile in profiles.items():
        vector, answer = change, profile
        while vector:
            pivot = vector.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = vector, answer
                break
            row, image = basis[pivot]
            vector ^= row
            answer ^= image
        if not vector and answer:
            return None
    return linear_rank(profiles.values())


def separating_tables(n):
    """For each displacement, all Boolean encoders separating every translated pair."""
    size = 1 << n
    tables = range(1 << size)
    result = {}
    for delta in range(size):
        result[delta] = sum(1 << table for table in tables
                            if all(((table >> x) ^ (table >> (x ^ delta))) & 1 for x in range(size)))
    return result


def admissible_children(n, game, separated):
    """Two differently labeled possibilities at the same reference must get different bits."""
    tables = (1 << (1 << (1 << n))) - 1
    for a, label_a in game.items():
        for b, label_b in game.items():
            if label_a != label_b:
                tables &= separated[a ^ b]
    return tables


def parent_search(n, children):
    """Try every partition of the source cube and every compatible one-bit child."""
    best = {}
    checked = 0
    for cells in partitions(1 << n, 1 << n):
        factorable = 0
        for i, valid in enumerate(children):
            opt = valid
            while opt:
                bit = opt & -opt
                table = bit.bit_length() - 1
                if all((cell & table) in (0, cell) for cell in cells):
                    factorable |= 1 << i
                    break
                opt ^= bit
        subset = factorable
        while True:
            best[subset] = min(best.get(subset, 1 << n), len(cells))
            if not subset:
                break
            subset = (subset - 1) & factorable
        checked += 1
    return best, checked


def finite_audit():
    results = []
    for n in (1, 2, 3):
        size = 1 << n
        separated = separating_tables(n)
        admitted = impossible = 0
        for labels in product((-1, 0, 1), repeat=size - 1):
            game = {0: 0}
            game.update({d: value for d, value in enumerate(labels, 1) if value >= 0})
            tables = admissible_children(n, game, separated)
            width = parent_width(game)
            if bool(tables) != (width is not None):
                raise AssertionError("General linear-compatibility criterion failed")
            if width is None:
                impossible += 1
            else:
                admitted += 1
        children = []
        for scope in range(1, size):
            game = {0: 0}
            game.update({1 << i: (scope >> i) & 1 for i in range(n)})
            valid = admissible_children(n, game, separated)
            parity_table = sum(((x & scope).bit_count() % 2) << x for x in range(size))
            complement = parity_table ^ ((1 << size) - 1)
            if valid != ((1 << parity_table) | (1 << complement)):
                raise AssertionError("One-bit child functions differ from parity and complement")
            children.append(valid)
        best, count = parent_search(n, children)
        for family, states in best.items():
            scopes = [s for s in range(1, size) if family & (1 << (s - 1))]
            profiles = {0: 0}
            for i in range(n):
                profiles[1 << i] = sum(((scope >> i) & 1) << j for j, scope in enumerate(scopes))
            if states != 1 << linear_rank(scopes) or states != 1 << parent_width(profiles):
                raise AssertionError("Nonlinear optimal parent differs from the rank prediction")
        if len(best) != 1 << (size - 1):
            raise AssertionError("A scope family was omitted")
        results.append(dict(tests=n, child_tables=1 << size, parent_partitions=count,
                            scope_families=len(best), general_games_possible=admitted, general_games_impossible=impossible))
    return results


def build():
    main = OUT.with_name("evidence.json")
    data = replay.read(main)["group_change"]["cohorts"]
    sizes = {cohort: {key: {"tests": row["tests"], "groups": row["groups"],
                            "early_reference_parent_bits": row["groups"].bit_length(),
                            "late_reference_parent_bits": row["groups"]}
                      for key, row in cases.items()} for cohort, cases in data.items() if cohort != "nov16_round_one"}
    # Singleton queries form a basis when every subset is allowed.
    all_subsets = {1 << i: 1 << i for i in range(1000)}
    all_subsets[0] = 0
    overlapping = {0: 0, 1: 0b101, 2: 0b011, 4: 0b110}
    examples = {
        "all_subsets_1000": {"early": (len(set(all_subsets.values())) - 1).bit_length(),
                             "late": parent_width(all_subsets)},
        "three_overlapping_pairs": {"early": (len(set(overlapping.values())) - 1).bit_length(),
                                    "late": parent_width(overlapping)},
        "either_or_both_protected_flip": {"late": parent_width({0: 0, 1: 1, 2: 1, 3: 1})},
    }
    return {"kind": "finite one-bit handoff games and dictionary-only projections", "new_model_calls": 0,
            "bindings": {p.name: sha256(p.read_bytes()).hexdigest() for p in
                         (PACKAGE / "TWO_CUTS.md", PACKAGE / "timing.py", PACKAGE / "finite.py", main)},
            "finite": finite_audit(), "examples": examples, "archived_dictionary_sizes": sizes}


def verify():
    data = build()
    if data != replay.read(OUT):
        raise ValueError("Two-cut results differ from independent regeneration")
    return sum(row["scope_families"] for row in data["finite"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("build", "check"))
    if p.parse_args().action == "build":
        replay.save(OUT, build())
    else:
        print(json.dumps({"scope_families": verify()}))

"""Exact group widths, per-pair reconstruction and the separately frozen first round."""

from collections import Counter
from itertools import combinations

from . import archive, model
from .blocks import BlockCode


def finite():
    checks = graphs = 0
    for sizes in ((3,), (1, 1), (2, 2), (3, 2, 1), (2, 2, 1, 1, 1), (1, 1, 1, 1), (1, 1, 1, 1, 1)):
        labels = [group for group, size in enumerate(sizes, 1) for _ in range(size)]
        code = BlockCode(labels)
        worlds = [{i for i in range(len(labels)) if x & (1 << i)} for x in range(1 << len(labels))]
        messages = [code.encode(bits) for bits in worlds]
        conflicts = set()
        for y, reference in enumerate(worlds):
            possible = {}
            for x, candidate in enumerate(worlds):
                altered = reference ^ candidate
                groups = {labels[i] for i in altered}
                if len(groups) <= 1:
                    possible[x] = groups
                    if code.decode(messages[x] ^ messages[y]) != altered:
                        raise AssertionError("Failed to reconstruct one arbitrary changed group")
                    checks += 1
            conflicts.update((a, b) for a, b in combinations(possible, 2) if possible[a] != possible[b])
        for a, b in combinations(range(len(worlds)), 2):
            touched = {labels[i] for i in worlds[a] ^ worlds[b]}
            if ((a, b) in conflicts) != (len(touched) <= 2):
                raise AssertionError("Location and reconstruction have different confusability graphs")
        if max(messages).bit_length() > code.bits or code.lower_bits != code.bits:
            raise AssertionError("The constructed code missed the lower bound on a checked layout")
        graphs += 1
    return {"complete_small_graphs": graphs, "promised_source_reference_pairs": checks}


def count(rows):
    c = Counter()
    for row in rows:
        c["pairs"] += 1
        if row.get("invalid"):
            c["invalid"] += 1
        else:
            c["no_change" if not row["flips"] else "one_flip" if row["flips"] == 1
              else "several_flips_in_one_group" if row["groups"] == 1 else "multiple_groups"] += 1
            c["full_" + row["full"]] += 1
            c["location_" + row["location"]] += 1
    return dict(sorted(c.items()))


def build():
    cohorts = {}
    inputs = (*archive.original_inputs(), *archive.transfer_inputs(), *archive.original_inputs(1))
    for cohort, issue, names, patches in inputs:
        group_names, labels = model.group_labels(names)
        code = BlockCode(labels)
        ordered = sorted(patches)
        messages = {k: code.encode(v) for k, (v, _) in patches.items() if v is not None}
        if any(x.bit_length() > code.bits for x in messages.values()):
            raise AssertionError("Encoder exceeded the charged payload")
        rows, seen = [], set()
        for a, b in combinations(ordered, 2):
            y, x = patches[a][0], patches[b][0]
            row = {"reference": a, "candidate": b, "distinct_pair": False}
            if x is None or y is None:
                row["invalid"] = True
            else:
                flips = x ^ y
                groups = {labels[i] for i in flips}
                decoded = code.decode(messages[a] ^ messages[b])
                row.update(flips=len(flips), groups=len(groups),
                           full="unknown" if decoded is None else "exact" if decoded == flips else "wrong",
                           location="unknown" if decoded is None else "exact"
                           if {labels[i] for i in decoded} == groups else "wrong")
                if len(groups) <= 1 and row["full"] != "exact":
                    raise AssertionError("Missed an eligible archive pair")
                key = frozenset((x, y))
                if len(key) == 2 and key not in seen:
                    seen.add(key)
                    row["distinct_pair"] = True
            rows.append(row)
        cohorts.setdefault(cohort, {})[issue] = {
            "tests": len(names), "groups": len(group_names), "group_sizes_descending": [code.sizes[g] for g in code.order],
            "two_largest_bits": code.two_largest, "sphere_bits": code.sphere_bits, "upper_bits": code.bits,
            "lower_bits": code.lower_bits, "one_test_location_bits": len(group_names).bit_length(),
            "grades": {key: h for key, (_, h) in patches.items()}, "pairs": rows}
    summary = {}
    for name, issues in cohorts.items():
        rows = [row for data in issues.values() for row in data["pairs"]]
        summary[name] = {"all_pairs": count(rows), "distinct_unequal_pairs": count(r for r in rows if r["distinct_pair"]),
                         "tight_dictionaries": sum(d["upper_bits"] == d["lower_bits"] for d in issues.values())}
    return {"finite": finite(), "cohorts": cohorts, "summary": summary}

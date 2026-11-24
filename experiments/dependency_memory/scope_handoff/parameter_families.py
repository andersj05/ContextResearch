"""Project onto public parameter-family representatives and expand the decoded change."""

from collections import Counter
from itertools import combinations

from . import archive, model
from .blocks import BlockCode


def build():
    cohorts = {}
    for cohort, issue, names, patches in (*archive.original_inputs(), *archive.transfer_inputs(), *archive.original_inputs(1)):
        _, labels = model.group_labels(names)
        members = {}
        for i, name in enumerate(names):
            members.setdefault((labels[i], name.partition("[")[0]), []).append(i)
        families = list(members.values())
        code = BlockCode([labels[f[0]] for f in families])
        full_code = BlockCode(labels)
        mapping = {i: j for j, family in enumerate(families) for i in family}
        representatives = {f[0]: j for j, f in enumerate(families)}
        messages = {key: code.encode({representatives[i] for i in failed if i in representatives})
                    for key, (failed, _) in patches.items() if failed is not None}
        rows = []
        seen = set()
        for a, b in combinations(sorted(patches), 2):
            x, y = patches[a][0], patches[b][0]
            row = {"reference": a, "candidate": b, "distinct_pair": False}
            if x is None or y is None:
                row["invalid"] = True
            else:
                flips = x ^ y
                touched = {mapping[i] for i in flips}
                partial = []
                for j in sorted(touched):
                    altered = [names[i] for i in families[j] if i in flips]
                    if len(altered) < len(families[j]):
                        partial.append({"stem": names[families[j][0]].partition("[")[0],
                                        "members": len(families[j]), "changed": altered})
                groups = len({labels[i] for i in flips})
                predicted = code.decode(messages[a] ^ messages[b])
                decoded = None if predicted is None else {i for j in predicted for i in families[j]}
                row.update(flips=len(flips), groups=groups, partial_families=partial,
                           in_promise=groups <= 1 and not partial, false_clear=bool(flips) and decoded == set(),
                           outcome="unknown" if decoded is None else "exact" if decoded == flips else "wrong")
                if row["in_promise"] and row["outcome"] != "exact":
                    raise AssertionError("Family-aware code failed within its stated promise")
                key = frozenset((x, y))
                if len(key) == 2 and key not in seen:
                    seen.add(key)
                    row["distinct_pair"] = True
            rows.append(row)
        cohorts.setdefault(cohort, {})[issue] = {
            "families": len(families), "nonsingleton_families": sum(len(f) > 1 for f in families),
            "tests": len(names), "unstructured_group_bits": full_code.bits,
            "ranks_descending": [code.sizes[g] for g in code.order],
            "family_lower_bits": code.lower_bits, "family_upper_bits": code.bits, "pairs": rows}
    def count(rows):
        totals = Counter()
        for row in rows:
            totals["pairs"] += 1
            if row.get("invalid"):
                totals["invalid"] += 1
                continue
            totals["permitted" if row["in_promise"] else "outside"] += 1
            totals[row["outcome"]] += 1
            if row["false_clear"]:
                totals["false_clear"] += 1
            if row["partial_families"]:
                totals["partial_family"] += 1
                if row["groups"] == 1:
                    totals["partial_family_in_one_group"] += 1
            if row["groups"] > 1:
                totals["multiple_groups"] += 1
        return dict(sorted(totals.items()))
    summary = {}
    for cohort, issues in cohorts.items():
        rows = [r for t in issues.values() for r in t["pairs"]]
        summary[cohort] = {"all_pairs": count(rows), "distinct_unequal_pairs": count(r for r in rows if r["distinct_pair"]),
                           "tighter_width": sum(t["family_upper_bits"] < t["unstructured_group_bits"] for t in issues.values()),
                           "exact_width": sum(t["family_lower_bits"] == t["family_upper_bits"] for t in issues.values())}
    return {"summary": summary, "cohorts": cohorts}

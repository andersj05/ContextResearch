"""Compare immutable within-issue grade vectors without giving the encoder its reference."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json

from ..paired_receipts import reference_replay, replay, transfer
from . import model


def original_inputs(round_number=2):
    package = replay.read(replay.OUT / "grade-inputs.json")
    for issue, data in package["issues"].items():
        names = data["dictionary"]
        patches = {}
        for ident, row in data["patches"].items():
            if f"--r{round_number}--" in ident:
                vector = row["vector"]
                valid = len(vector) == len(names) and set(vector) <= {"P", "F"}
                failed = frozenset(i for i, state in enumerate(vector) if state == "F") if valid else None
                patches[ident] = failed, row["grade_sha256"]
        yield "nov16_round_two" if round_number == 2 else "nov16_round_one", issue, names, patches


def transfer_inputs():
    published = replay.read(replay.OUT / "reference-transfer.json")
    for cohort, archive, normalize in (
        ("development", transfer.ARCHIVE, transfer.stable_case_name),
        ("separate_transfer", replay.RESULTS / "native_tool_transfer_2026-11-08", reference_replay.native_name),
    ):
        accepted = replay.read(archive / "qualification" / "accepted.json")
        audits = {task["task_id"]: task for task in accepted["tasks"]}
        for task in replay.read(archive / "tasks.json"):
            ident = task["id"]
            data = published[cohort]["tasks"][ident]
            ref, digest = reference_replay.qualification_grade(archive, accepted, audits[ident], "reference")
            states = reference_replay.case_states(task, ref, normalize)
            names = sorted(name for name, vals in states.items() if len(vals) == 1 and vals[0] in replay.BINARY)
            if digest != data["reference_sha256"] or len(names) != data["dictionary_entries"]:
                raise ValueError(f"The ordered grading scope changed for {cohort}/{ident}")
            patches = {key: (frozenset(row["failed_indices"]) if row["scope_valid"] else None, row["grade_sha256"])
                       for key, row in data["patches"].items()}
            yield cohort, ident, names, patches


def comparison(reference, candidate, labels, count):
    flips = reference ^ candidate
    truth = sorted({labels[i] for i in flips})
    fast = model.decode_groups(model.encode(candidate, labels) ^ model.encode(reference, labels), count)
    guarded = model.guarded_groups(model.guarded_message(candidate), model.guarded_message(reference), labels)
    return {"flips": len(flips), "changed_groups": truth, "group_xor": fast, "guarded": guarded,
            "bitmap": sorted({labels[i] for i in range(len(labels)) if (i in candidate) != (i in reference)})}


def summarize(rows):
    counts = Counter()
    for row in rows:
        counts["pairs"] += 1
        if row.get("invalid"):
            counts["invalid"] += 1
            continue
        d = row["flips"]
        bucket = str(d) if d < 3 else "3plus"
        counts["distance_" + bucket] += 1
        for method in ("group_xor", "guarded", "bitmap"):
            output = row[method]
            status = "unknown" if output is None else "exact" if output == row["changed_groups"] else "wrong"
            counts[f"{method}_{status}"] += 1
            counts[f"{method}_{bucket}_{status}"] += 1
            if output == [] and row["changed_groups"]:
                counts[method + "_false_clear"] += 1
            if method == "bitmap" and status != "exact":
                raise AssertionError("Full bitmap missed a change")
            if d <= 1 and status != "exact":
                raise AssertionError("Incorrect within the one-change promise")
            if method == "guarded" and d == 2 and status != "unknown":
                raise AssertionError("Two changes did not trigger the mandatory flag")
    return dict(sorted(counts.items()))


def build():
    cohorts = {}
    for cohort, issue, names, patches in (*original_inputs(), *transfer_inputs()):
        if len(names) != len(set(names)) or not names:
            raise ValueError(f"Invalid dictionary in {issue}")
        groups, labels = model.group_labels(names)
        n = len(names)
        for values, _ in patches.values():
            if values is not None and any(i < 0 or i >= n for i in values):
                raise ValueError(f"Invalid failed index in {issue}")
        rows = []
        seen = set()
        for previous, current in combinations(sorted(patches), 2):
            y, x = patches[previous][0], patches[current][0]
            row = {"reference": previous, "candidate": current, "distinct_pair": False}
            if x is None or y is None:
                row["invalid"] = True
            else:
                row.update(comparison(y, x, labels, len(groups)))
                key = frozenset((x, y))
                if len(key) == 2 and key not in seen:
                    seen.add(key)
                    row["distinct_pair"] = True
            rows.append(row)
        digest = sha256(json.dumps(names, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        cohorts.setdefault(cohort, {})[issue] = {
            "dictionary_sha256": digest, "tests": n, "group_names_in_label_order": groups,
            "group_bits": len(groups).bit_length(), "guard_bits": 1 + (n - 1).bit_length(),
            "bitmap_bits": n, "grade_sha256": {key: h for key, (_, h) in patches.items()},
            "invalid_patch_count": sum(values is None for values, _ in patches.values()), "pairs": rows}
    summary = {}
    for cohort, issues in cohorts.items():
        pairs = [row for issue in issues.values() for row in issue["pairs"]]
        summary[cohort] = {"issues": len(issues), "candidates": sum(len(x["grade_sha256"]) for x in issues.values()),
                           "all_pairs": summarize(pairs),
                           "distinct_unequal_pairs": summarize(row for row in pairs if row["distinct_pair"])}
    return {"cohorts": cohorts, "summary": summary}

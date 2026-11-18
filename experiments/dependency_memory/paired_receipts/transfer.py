"""Apply the fixed sparse formats to all primary grades of a separate tracked cohort."""

from collections import Counter, defaultdict
from hashlib import sha256
import argparse
import json

from . import replay, sparse
from ..decision_tools.fresh_grade import stable_case_name


ARCHIVE = replay.RESULTS / "decision_tools_fresh_2026-11-06"


def states(task, record):
    values = defaultdict(list)
    for case in record["cases"]:
        values[stable_case_name(task, case["name"])].append(case["status"])
    return values


def evaluate():
    tasks = replay.read(ARCHIVE / "tasks.json")
    qualification = replay.read(ARCHIVE / "qualification" / "accepted.json")
    accepted = {row["task_id"]: row for row in qualification["tasks"]}
    if not qualification["passed"] or len(tasks) != len(accepted) or len(tasks) != 8:
        raise ValueError("Changed qualification cohort")
    totals = {k: Counter() for k in range(4)}
    overflow = {k: [] for k in totals}
    issues = {}
    observed_names = set()
    for task in tasks:
        key = task["id"]
        audit = accepted[key]
        ref_path = "grading/" + audit["checks"]["reference"]["identity"] + ".json"
        ref_data = (ARCHIVE / ref_path).read_bytes()
        ref_hash = sha256(ref_data).hexdigest()
        if not audit["passed"] or audit["grade_bindings"][ref_path] != ref_hash:
            raise ValueError("Qualification reference changed")
        reference = states(task, json.loads(ref_data))
        names = sorted(k for k, values in reference.items() if len(values) == 1 and values[0] in replay.BINARY)
        scope = set(names)
        n = len(names)
        if n < 4:
            raise ValueError("Reference too small to share one overflow state for the declared capacities")
        episodes = {}
        for repeat in (1, 2):
            for arm in ("reader", "bundle"):
                ident = f"{key}--r{repeat}--{arm}"
                episode = replay.read(ARCHIVE / "episodes" / ident / "result.json")
                grade_path = f"grading/episode-{ident}.json"
                if (episode["grade_path"] != grade_path or episode["task_id"] != key or
                        episode["arm"] != arm or episode["repeat"] != repeat):
                    raise ValueError("Episode does not name its primary grade")
                raw = (ARCHIVE / grade_path).read_bytes()
                grade = json.loads(raw)
                if grade["task_id"] != key or grade["identity"] != "episode-" + ident:
                    raise ValueError("Grade identity mismatch")
                current = states(task, grade)
                unknown = [name for name in names if len(current.get(name, [])) != 1 or current[name][0] not in replay.BINARY]
                failed = {i for i, name in enumerate(names)
                          if len(current.get(name, [])) == 1 and replay.BINARY.get(current[name][0]) == "F"}
                invalid = bool(unknown) or grade["timed_out"] or not episode["known_completion"]
                outside = Counter(v for name in current.keys() - scope for v in current[name])
                episodes[ident] = {
                    "grade_sha256": sha256(raw).hexdigest(), "scope_complete": not invalid,
                    "failed_indices": sorted(failed), "unknown_names": unknown, "outside_statuses": dict(outside),
                    "new_names": len(current.keys() - reference.keys()),
                }
                observed_names.add(ident)
                for k in totals:
                    expected = None if invalid or len(failed) > k else failed
                    for plain in (False, True):
                        # Missing reference statuses use the same paid-for escape as overflow.
                        values = set(range(k + 1)) if invalid else failed
                        word = sparse.encode(values, n, k, plain)
                        if sparse.decode(word, n, k, plain) != expected:
                            raise ValueError("External receipt failed to reconstruct its primary grade")
                    available = expected is not None
                    totals[k].update(patches=1, complete_patches=int(available), requests=n,
                                     resolved=n * int(available), failed_requests=len(failed),
                                     resolved_failures=len(failed) * int(available), wrong=0)
                    if not available:
                        overflow[k].append(ident)
        issues[key] = {
            "repo": task["repo"], "upstream_pr": task["pr"], "dictionary_entries": n,
            "dictionary_json_bytes": replay.byte_size(names), "qualification_reference": ref_path,
            "qualification_sha256": ref_hash, "outside_reference_names": len(reference) - n,
            "patches": episodes,
        }
    archive_ids = {p.parent.name for p in (ARCHIVE / "episodes").glob("*/result.json")}
    if observed_names != archive_ids or len(observed_names) != 32:
        raise ValueError("Transfer allocation differs from every archived primary episode")
    lengths = [entry["dictionary_entries"] for entry in issues.values()]
    output = {}
    for k, counts in totals.items():
        ranks = [sparse.ranked_bits(n, k) for n in lengths]
        plains = [sparse.plain_bits(n, k) for n in lengths]
        output[str(k)] = {**counts, "overflow": overflow[k], "ranked_bits_range": [min(ranks), max(ranks)],
                          "plain_bits_range": [min(plains), max(plains)]}
    patch_rows = [r for t in issues.values() for r in t["patches"].values()]
    return {
        "protocol_sha256": sha256((replay.PACKAGE / "TRANSFER_PROTOCOL.md").read_bytes()).hexdigest(),
        "code_sha256": sha256((replay.PACKAGE / "transfer.py").read_bytes()).hexdigest(),
        "sparse_codec_sha256": sha256((replay.PACKAGE / "sparse.py").read_bytes()).hexdigest(),
        "issues": issues, "capacities": output, "new_names": sum(row["new_names"] for row in patch_rows),
        "unknown_scopes": sum(not row["scope_complete"] for row in patch_rows),
        "outside_statuses": dict(sum((Counter(row["outside_statuses"]) for row in patch_rows), Counter())),
        "bitmap_bits_range": [min(lengths), max(lengths)],
    }


def verify():
    data = evaluate()
    if data != replay.read(replay.OUT / "transfer.json"):
        raise ValueError("Frozen-cap transfer differs from saved primary grades")
    return data["capacities"]["2"]["complete_patches"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    if parser.parse_args().action == "build":
        replay.save(replay.OUT / "transfer.json", evaluate())
    else:
        print(json.dumps({"complete_patches_at_two_ids": verify()}))

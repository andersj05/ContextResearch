"""Replay the fixed two-center code using qualification grades available before patches."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json

from . import reference_code, replay, transfer
from ..native_tool_transfer.grade import stable_case_name as native_name


def case_states(task, grade, normalize):
    values = defaultdict(list)
    for case in grade["cases"]:
        values[normalize(task, case["name"])].append(case["status"])
    return values


def binary_vector(names, states):
    failed = set()
    unknown = []
    for index, name in enumerate(names):
        values = states.get(name, [])
        if len(values) != 1 or values[0] not in replay.BINARY:
            unknown.append(name)
        elif replay.BINARY[values[0]] == "F":
            failed.add(index)
    return failed, unknown


def qualification_grade(archive, accepted, task_record, role):
    ident = task_record["checks"][role]["identity"]
    relative = "grading/" + ident + ".json"
    raw = (archive / relative).read_bytes()
    digest = sha256(raw).hexdigest()
    if digest != task_record.get("grade_bindings", accepted.get("grade_bindings", {}))[relative]:
        raise ValueError("Changed qualification evidence")
    return json.loads(raw), digest


def cohort(archive, normalize, expected_count):
    accepted = replay.read(archive / "qualification" / "accepted.json")
    audits = {row["task_id"]: row for row in accepted["tasks"]}
    if not accepted["passed"]:
        raise ValueError("Unqualified cohort")
    episodes = defaultdict(list)
    for path in sorted((archive / "episodes").glob("*/result.json")):
        item = replay.read(path)
        episodes[item["task_id"]].append((path.parent.name, item))
    totals = {mode: Counter() for mode in reference_code.MODES}
    overflows = {mode: [] for mode in reference_code.MODES}
    summary = {}
    for task in replay.read(archive / "tasks.json"):
        key = task["id"]
        qual = audits[key]
        if not qual["passed"]:
            raise ValueError("Unqualified task")
        ref, ref_hash = qualification_grade(archive, accepted, qual, "reference")
        base_grade, base_hash = qualification_grade(archive, accepted, qual, "base")
        ref_states = case_states(task, ref, normalize)
        names = sorted(k for k, v in ref_states.items() if len(v) == 1 and v[0] in replay.BINARY)
        n = len(names)
        if n < 2:
            raise ValueError("Insufficient public dictionary")
        scope = set(names)
        base, missing_base = binary_vector(names, case_states(task, base_grade, normalize))
        if missing_base or base_grade["timed_out"]:
            base = None
        task_data = {
            "repo": task["repo"], "pr": task["pr"], "dictionary_entries": n,
            "dictionary_json_bytes": replay.byte_size(names), "bits_per_patch": 2 * n.bit_length(),
            "reference_sha256": ref_hash, "base_sha256": base_hash, "base_grade_seconds": base_grade["seconds"],
            "base_failures": sorted(base) if base is not None else None, "missing_base": missing_base,
            "base_indices_json_bytes": replay.byte_size(sorted(base)) if base is not None else 0, "patches": {},
        }
        for ident, episode in episodes[key]:
            relative = "grading/episode-" + ident + ".json"
            if episode["grade_path"] != relative:
                raise ValueError("Not the primary grade")
            raw = (archive / relative).read_bytes()
            grade = json.loads(raw)
            if grade["identity"] != "episode-" + ident or grade["task_id"] != key:
                raise ValueError("Primary grade identity mismatch")
            current = case_states(task, grade, normalize)
            failed, unknown = binary_vector(names, current)
            invalid = bool(unknown) or grade["timed_out"] or (not grade["cases"])
            outside = Counter(v for name in current.keys() - scope for v in current[name])
            task_data["patches"][ident] = {
                "grade_sha256": sha256(raw).hexdigest(), "unknown_model_completion": not episode["known_completion"],
                "failed_indices": sorted(failed), "missing": unknown, "outside_statuses": dict(outside),
                "new_names": len(current.keys() - ref_states.keys()), "scope_valid": not invalid,
                "distance_from_base": len(failed ^ base) if base is not None and not invalid else None,
            }
            for mode in reference_code.MODES:
                if invalid:
                    field = 1 if mode == "plain" else 2
                    word = reference_code.pack(n, field, field)
                else:
                    word = reference_code.encode(n, failed, base, mode)
                decoded = reference_code.decode(n, word, base, mode)
                if decoded is not None and (invalid or decoded != failed):
                    raise ValueError("False held-out certificate")
                known = decoded is not None
                totals[mode].update(patches=1, complete_patches=int(known), requests=n, resolved=n * int(known),
                                    failures=len(failed), resolved_failures=len(failed) * int(known), wrong=0)
                if not known:
                    overflows[mode].append(ident)
        summary[key] = task_data
    if totals["plain"]["patches"] != expected_count or set(episodes) - set(summary):
        raise ValueError("Incomplete historical allocation")
    return {"tasks": summary, "strategies": {mode: {**counts, "overflow": overflows[mode]}
                                             for mode, counts in totals.items()}}


def build():
    package = replay.PACKAGE
    return {
        "bindings": {name: sha256((package / name).read_bytes()).hexdigest() for name in
                     ("BASELINE_PROTOCOL.md", "reference_replay.py", "reference_code.py", "sparse.py")},
        "finite": reference_code.exhaustive(),
        "development": cohort(transfer.ARCHIVE, transfer.stable_case_name, 32),
        "separate_transfer": cohort(replay.RESULTS / "native_tool_transfer_2026-11-08", native_name, 25),
    }


def verify():
    result = build()
    if result != replay.read(replay.OUT / "reference-transfer.json"):
        raise ValueError("Reference-code audit differs from primary grades")
    return result["finite"]["round_trips"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    if parser.parse_args().action == "build":
        replay.save(replay.OUT / "reference-transfer.json", build())
    else:
        print(json.dumps({"small_reference_code_round_trips": verify()}))

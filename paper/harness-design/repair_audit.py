"""Replay retry decisions using the immutable November grades and editor receipts."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path


SOURCE_DIR = "experiments/dependency_memory/results/guard_feedback_2026-11-26"
ARCHIVE = Path(__file__).resolve().parent / ".." / ".." / SOURCE_DIR
SOURCE_COMMIT = "c72bd77f0746eff746d05c6453613c69ac687850"
ARMS = ("counts", "change-counts", "changed-inputs")
POLICIES = ("keep", "retry", "example", "example_and_panel")


def error_count(grade):
    errors = grade["private_errors"]
    if errors < 0 or grade["private_pass"] != (errors == 0):
        raise ValueError("Inconsistent archived whole-patch grade")
    return errors


def read_projection():
    grades = json.loads(gzip.decompress((ARCHIVE / "final-grades.json.gz").read_bytes()))
    rows = []
    unusable = []
    for grade in grades:
        first = grade["first"]
        if first is None:
            unusable.append(grade["id"])
            continue
        if grade["clean_visible"] != (first["memory_pass"] and first["panel_pass"]):
            raise ValueError(f"Inconsistent visible status for {grade['id']}")
        retries = {}
        for arm in ARMS:
            identity = f"{grade['id']}-{arm}"
            receipt = json.loads((ARCHIVE / "actors/episodes" / (identity + ".json")).read_bytes())
            if grade[arm] is None or receipt["status"] != "answered" or not receipt["usage"]:
                raise ValueError(f"Missing grade or metering for {identity}")
            retries[arm] = {"errors": error_count(grade[arm]),
                            "seconds": receipt["wall_seconds"],
                            "tokens": receipt["usage"]["totalTokens"]}
        rows.append({"id": grade["id"], "review": grade["slug"],
                     "example_pass": first["memory_pass"], "panel_pass": first["panel_pass"],
                     "first_errors": error_count(first), "retries": retries})
    if len({r["id"] for r in rows} | set(unusable)) != len(grades):
        raise ValueError("Duplicate proposal identity")
    return {"source_commit": SOURCE_COMMIT, "source_directory": SOURCE_DIR,
            "unusable_first_submissions": sorted(unusable),
            "proposals": sorted(rows, key=lambda row: row["id"])}


def read_import_checks(path, rows):
    source = path.read_bytes()
    checks = json.loads(gzip.decompress(source))
    loaded = {}
    for check in checks["rows"]:
        identity = check["id"]
        if identity in loaded or type(check["module_loaded"]) is not bool:
            raise ValueError(f"Duplicate or invalid import verdict for {identity}")
        loaded[identity] = check["module_loaded"]
    expected = {f"{row['id']}-{arm}" for row in rows for arm in ARMS}
    if loaded.keys() != expected:
        raise ValueError("Import verdict identities differ from the recorded retry identities")
    return loaded, hashlib.sha256(source).hexdigest()


def replay(rows, arm, policy, loaded=None):
    scores = Counter(complete=0, calls=0, errors=0, repairs=0, damaged=0, tokens=0)
    if loaded is not None:
        scores["import_fallbacks"] = 0
    seconds = 0.0
    for row in rows:
        first = row["first_errors"]
        retry = {"keep": False, "retry": True,
                 "example": not row["example_pass"],
                 "example_and_panel": not (row["example_pass"] and row["panel_pass"])}[policy]
        final = first
        if retry:
            editor = row["retries"][arm]
            if loaded is not None and not loaded[f"{row['id']}-{arm}"]:
                scores["import_fallbacks"] += 1
            else:
                final = editor["errors"]
            scores.update(calls=1, tokens=editor["tokens"])
            seconds += editor["seconds"]
        scores.update(complete=int(final == 0), errors=final,
                      repairs=int(first > 0 and final == 0), damaged=int(first == 0 and final > 0))
    return {**scores, "editor_seconds": round(seconds, 3)}


def compare(data):
    rows = data["proposals"]
    groups = {review: [r for r in rows if r["review"] == review]
              for review in sorted({r["review"] for r in rows})}
    policies = {arm: {name: replay(rows, arm, name) for name in POLICIES} for arm in ARMS}
    diagnostic = {"example_and_panel_pass": Counter(), "either_fails": Counter()}
    for row in rows:
        visible = "example_and_panel_pass" if row["example_pass"] and row["panel_pass"] else "either_fails"
        diagnostic[visible]["private_pass" if row["first_errors"] == 0 else "private_fail"] += 1
    extra = [r for r in rows if r["example_pass"] and not r["panel_pass"]]
    extra_cost = {arm: replay(extra, arm, "retry") for arm in ARMS}
    extra_keep = replay(extra, ARMS[0], "keep")
    for arm in ARMS:
        example = policies[arm]["example"]
        panel = policies[arm]["example_and_panel"]
        for key in ("complete", "errors", "tokens", "calls"):
            if panel[key] - example[key] != extra_cost[arm][key] - extra_keep[key]:
                raise ValueError(f"Incremental panel comparison disagrees for {arm}, {key}")
    return {"usable_first_submissions": len(rows),
            "unusable_first_submissions": data["unusable_first_submissions"],
            "first_patch_grade_by_visible_status": diagnostic, "policies_by_feedback": policies,
            "additional_panel_triggers_by_review": dict(Counter(r["review"] for r in extra)),
            "additional_panel_triggers": {"keep": extra_keep, "retry_by_feedback": extra_cost},
            "changed_inputs_by_review": {review: {p: replay(subset, "changed-inputs", p)
                                                   for p in POLICIES}
                                         for review, subset in groups.items()}}


def verify_archive_totals(results):
    routing = json.loads((ARCHIVE / "routing.json").read_bytes())
    for arm, policies in results["policies_by_feedback"].items():
        all_calls = policies["retry"]
        selected = policies["example_and_panel"]
        raw = routing[arm]
        observed = (all_calls["complete"], selected["complete"], selected["calls"],
                    selected["errors"], all_calls["tokens"] - selected["tokens"])
        archived = (raw["all_final_complete"], raw["selective_complete"], raw["calls_retained"],
                    raw["selective_errors"], raw["observed_skipped_tokens"])
        if observed != archived:
            raise ValueError(f"Replay disagrees with the archived baseline for {arm}")


def emit(data, destination):
    output = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if destination is None:
        print(output, end="")
    else:
        destination.write_bytes(output.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="Use the bundled repair-routing-input.json")
    parser.add_argument("--import-checks", type=Path,
                        help="Also replay promotion conditional on the recorded import-check.json.gz verdicts")
    parser.add_argument("--export-input", type=Path, help="Write a projection of the original archive")
    parser.add_argument("--output", type=Path, help="Write the computed audit as JSON")
    args = parser.parse_args()
    if args.data and args.export_input:
        parser.error("--export-input requires reading the original archive")
    sample = json.loads(args.data.read_bytes()) if args.data else read_projection()
    audit = compare(sample)
    if args.import_checks:
        rows = sample["proposals"]
        loaded, digest = read_import_checks(args.import_checks, rows)
        audit["import_protection"] = {
            "source_file": "import-check.json.gz",
            "source_sha256": digest,
            "promotion_rule": "Keep the first patch if the recorded retry failed to import.",
            "editor_seconds_scope": "Retry editor only. Import checking and fixture costs are excluded.",
            "policies_by_feedback": {
                arm: {name: replay(rows, arm, name, loaded) for name in POLICIES} for arm in ARMS
            },
        }
    if not args.data:
        verify_archive_totals(audit)
    if args.export_input:
        emit(sample, args.export_input)
    emit(audit, args.output)

"""Audit originally failing named checks against primary candidate and upstream grades."""

from collections import Counter

from ..paired_receipts import replay
from .comparison_replay import COHORTS, case_states, load_bound


def transitions(grade, obligations):
    states = case_states(grade)
    observed = {}
    for name in obligations:
        statuses = states.get(name, [])
        observed[name] = statuses[0] if len(statuses) == 1 else ("absent" if not statuses else "duplicated")
    passed = sum(status == "passed" for status in observed.values())
    coverage = "all" if passed == len(obligations) else ("some" if passed else "none")
    return {"exit": grade["exit_code"], "coverage": coverage if obligations else "no_obligations", "observed": observed}


def build():
    results = {}
    for cohort in COHORTS:
        root = replay.RESULTS / cohort
        bound = {}
        manifest = load_bound(root, "manifest.json", bound)
        validation = load_bound(root, "task_validation.json", bound)
        issues = {}
        counts = Counter()
        for row in validation["tasks"]:
            issue = row["task_id"]
            def qualification(role):
                return load_bound(root, row[role].get("record", f"task_validation/{issue}-{role}.json"), bound)
            base = case_states(qualification("heldout_base"))
            checks = {k: v[0] for k, v in base.items() if len(v) == 1 and v[0] in ("failure", "error")}
            ref = transitions(qualification("heldout_reference"), checks)
            items = {}
            for job in manifest["schedule"]:
                if job["task_id"] != issue:
                    continue
                path = "episodes/" + job["id"] + "/grade.json"
                outcome = transitions(load_bound(root, path, bound), checks)
                items[job["id"]] = outcome
                if outcome["exit"] == 0:
                    counts["green_" + outcome["coverage"]] += 1
                    if issue != "fresh5":
                        counts["other_green_" + outcome["coverage"]] += 1
                else:
                    counts["other_exit"] += 1
            issues[issue] = {"base_failures": checks, "reference": ref, "candidates": items}
        results[cohort] = {"bindings": bound, "issues": issues, "counts": dict(counts)}
    return results

"""Evaluate three prespecified acceptance rules against both finite behavior grades."""
from collections import Counter

from ..repair_check_pilot.intake import read
from .common import CASES, OUT, save_once


def table():
    entries = read(OUT / "summary.json")["records"]
    results = {}
    for case in CASES:
        groups = {}
        for cohort in ("all", "decision_only"):
            rows = [r for r in entries if r["case"] == case and (cohort == "all" or r["arm"] == "decision")]
            grades = {}
            for grade in ("primary", "joint"):
                policies = {}
                for policy in ("public", "comparison_example", "targeted_example"):
                    counts = Counter(dict(correct_accept=0, false_accept=0, false_reject=0, correct_reject=0))
                    for row in rows:
                        v = row["scores"]
                        accept = v.get("public", False) and v.get(policy, False)
                        correct = v.get(grade, False)
                        counts[{(True, True): "correct_accept", (False, True): "false_reject",
                                (True, False): "false_accept", (False, False): "correct_reject"}[accept, correct]] += 1
                    assert sum(counts.values()) == len(rows)
                    policies[policy] = dict(counts)
                grades[grade] = policies
            groups[cohort] = grades
        results[case] = groups
    return results


if __name__ == "__main__":
    result = table()
    save_once(OUT / "gate.json", result)
    for case, groups in result.items():
        print(case, groups["all"]["joint"])

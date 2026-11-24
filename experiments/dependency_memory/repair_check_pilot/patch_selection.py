"""Replay keep-or-revise choices using only the November 23 public observations."""
import argparse
import json

from .intake import OUT, read


RESULT = OUT.parent / "patch_selection_2026-11-24" / "replay.json"
CHECKS = ("suite", "reviewer", "reader")
ISSUE_ARMS = ("first", "A", "B", "C")


def suite_status(ordinary):
    suite = ordinary["public_suite"]
    if not suite or ordinary["smoke"]["rc"] != 0:
        return "unknown"
    counts = suite["counts"]
    if suite["rc"] == 0 and counts.get("passed", 0):
        return "pass"
    if suite["rc"] == 1 and counts.get("failure", 0) and not counts.get("error", 0):
        return "test failure"
    return "unknown"


def case_counts(ordinary):
    suite = ordinary["public_suite"]
    if not suite or ordinary["smoke"]["rc"] != 0 or suite["rc"] not in (0, 1):
        return None
    counts = suite["counts"]
    if any(n for kind, n in counts.items() if kind not in ("passed", "failure", "skipped")):
        return None
    failures = counts.get("failure", 0)
    executed = counts.get("passed", 0) + failures
    if not executed or (suite["rc"] == 1) != bool(failures):
        return None
    return {"command": suite["command"], "executed": executed,
            "skipped": counts.get("skipped", 0), "failures": failures}


def added_failures(first, revised):
    if first is None or revised is None:
        return False
    return (all(first[k] == revised[k] for k in ("command", "executed", "skipped"))
            and revised["failures"] > first["failures"])


def suite_seconds(ordinary):
    return ordinary["smoke"]["seconds"] + (ordinary["public_suite"] or {}).get("seconds", 0)


def select(mode, first, revised, changed):
    """Return the submitted source and whether an extra public recheck is needed."""
    if mode == "stop":
        return ("first" if first == "pass" else "A"), False
    if mode != "veto":
        raise ValueError(f"Unknown selection mode {mode}")
    if first != "pass" or not changed:
        return "A", False
    failed = revised in ("assertion failed", "exception", "test failure")
    return ("first" if failed else "A"), True


def stages(check, mode, selected):
    required = ["first"]
    if check == "reader":
        required.append("reader")
    if check == "reviewer" or mode == "veto" or selected == "A":
        required.append("review")
    if mode == "veto" or selected == "A":
        required.append("A")
    return required


def issue_choices(folder, name, regraded):
    public_first = read(folder / "public" / f"{name}.review.json")["ordinary"]
    public_checks = read(folder / "public" / f"{name}.final.json")
    archived = read(folder / "grades" / f"{name}.json")
    states = archived["states"]
    ids = {arm: states[arm]["source_sha256"] for arm in ISSUE_ARMS}
    changed = ids["A"] != ids["first"]
    signals = {"suite": [suite_status(public_first), suite_status(states["A"]["ordinary"])]}
    for check, role, kind in (("reviewer", "review", "ordinary_review"), ("reader", "reader", "reader")):
        if public_checks[role]["check"] != archived["checks"][kind]:
            raise ValueError(f"Public check differs between executions for {name} {role}")
        signals[check] = [public_checks[role]["observation"]["status"], states["A"]["checks"][kind]["status"]]

    elapsed = {}
    seconds = {"suite": suite_seconds(states["A"]["ordinary"]),
               "reviewer": states["A"]["checks"]["ordinary_review"]["seconds"],
               "reader": states["A"]["checks"]["reader"]["seconds"]}
    choices = {
        "keep_first": ("first", False, ["first"]),
        "ordinary": ("A", False, ["first", "review", "A"]),
        "reader_in_log": ("B", False, ["first", "reader", "B"]),
        "reader_highlighted": ("C", False, ["first", "reader", "C"]),
    }
    for check, (before, after) in signals.items():
        for mode in ("stop", "veto"):
            source, recheck = select(mode, before, after, changed)
            choices[f"{check}_{mode}"] = (source, recheck, stages(check, mode, source))
            if recheck:
                elapsed[f"{check}_{mode}"] = seconds[check]

    counts = {"first": case_counts(public_first)}
    for arm in ("A", "B", "C"):
        label = f"count_veto_{arm}"
        ordinary = states[arm]["ordinary"]
        counts[arm] = case_counts(ordinary)
        recheck = ids[arm] != ids["first"]
        use_first = recheck and added_failures(counts["first"], counts[arm])
        required = ["first", "review" if arm == "A" else "reader", arm]
        choices[label] = ("first" if use_first else arm, recheck, required)
        if recheck:
            elapsed[label] = suite_seconds(ordinary)

    # Each decision above is fixed before the private regrade is read for scoring.
    if ids != regraded["submissions"]:
        raise ValueError(f"Independent source bindings differ for {name}")
    grades = {arm: regraded["distinct_grades"][digest]["pass"] for arm, digest in ids.items()}
    roles = ("first", "review", "reader", "A", "B", "C")
    tokens = {}
    for role in roles:
        receipt = read(folder / "episodes" / f"{name}.{role}.json")
        if receipt["status"] != "answered":
            raise ValueError(f"Missing terminal answer for {name}.{role}")
        usage = receipt["usage"]
        if usage["inputTokens"] + usage["outputTokens"] != usage["totalTokens"]:
            raise ValueError(f"Inconsistent token count for {name}.{role}")
        tokens[role] = usage["totalTokens"]
    decisions = {
        policy: {"source": source, "recheck": recheck, "roles": required,
                 "revision_recheck_seconds": round(elapsed.get(policy, 0), 4),
                 "tokens": sum(tokens[r] for r in required), "pass": grades[source]}
        for policy, (source, recheck, required) in choices.items()
    }
    reader_status = {"first": public_checks["reader"]["observation"]["status"]}
    reader_status.update({arm: states[arm]["checks"]["reader"]["status"] for arm in "ABC"})
    return {"source_sha256": ids, "pass_by_source": grades, "signals_first_then_ordinary": signals,
            "public_suite_counts": counts, "reader_check_by_submission": reader_status,
            "tokens_by_role": tokens, "decisions": decisions}


def summarize(rows):
    totals = {}
    for policy in next(iter(rows.values()))["decisions"]:
        decisions = {name: row["decisions"][policy] for name, row in rows.items()}
        totals[policy] = {
            "passing": sum(d["pass"] for d in decisions.values()),
            "rescued_vs_ordinary": [k for k, d in decisions.items() if d["pass"] and not rows[k]["pass_by_source"]["A"]],
            "harmed_vs_ordinary": [k for k, d in decisions.items() if not d["pass"] and rows[k]["pass_by_source"]["A"]],
            "calls": sum(len(d["roles"]) for d in decisions.values()),
            "tokens": sum(d["tokens"] for d in decisions.values()),
            "revision_rechecks": sum(d["recheck"] for d in decisions.values()),
            "revision_recheck_seconds": round(sum(d["revision_recheck_seconds"] for d in decisions.values()), 4),
        }
        if policy.startswith("count_veto_"):
            proposed = policy[-1]
            totals[policy]["vetoed"] = [k for k, d in decisions.items() if d["source"] == "first"]
            totals[policy]["rescued_vs_proposed"] = [
                k for k, d in decisions.items() if d["pass"] and not rows[k]["pass_by_source"][proposed]]
            totals[policy]["harmed_vs_proposed"] = [
                k for k, d in decisions.items() if not d["pass"] and rows[k]["pass_by_source"][proposed]]
    ceilings = {}
    for label, arms in (("first_or_ordinary", ("first", "A")), ("all_four", ISSUE_ARMS)):
        ceilings[label] = [name for name, row in rows.items() if any(row["pass_by_source"][a] for a in arms)]
    return {"issues": list(rows), "policies": totals, "issues_with_any_pass": ceilings}


def build():
    correction = OUT / "corrected-row"
    rows = {}
    for folder in (OUT, correction):
        repeated = read(folder / "regrade.json")
        tasks = read(folder / "intake.json")["tasks"]
        if set(tasks) != set(repeated) or rows.keys() & tasks.keys():
            raise ValueError("Regrade and intake identifiers differ or overlap")
        rows.update({name: issue_choices(folder, name, repeated[name]) for name in tasks})
    original = sorted(read(OUT / "intake.json")["tasks"])
    corrected = sorted(r["id"] for r in read(OUT / "all-results.json")["corrected_issues"])
    if len(set(corrected)) != 10 or len(original) != 10 or len(set(original) & set(corrected)) != 9:
        raise ValueError("Unexpected overlap between the two ten-issue cohorts")
    return {"issues": rows, "corrected_ten": summarize({k: rows[k] for k in corrected}),
            "original_ten": summarize({k: rows[k] for k in original})}


def verify():
    replay = build()
    if replay != read(RESULT):
        raise ValueError("Saved patch selection replay differs from the receipt calculation")
    return len(replay["issues"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate the saved replay")
    args = parser.parse_args()
    if args.write:
        RESULT.parent.mkdir(parents=True, exist_ok=True)
        RESULT.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        print(f"Verified {verify()} distinct issues across the overlapping cohorts.")

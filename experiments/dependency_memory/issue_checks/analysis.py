"""Derive the paired outcomes from named test receipts and verify the independent repeats."""
import argparse
from collections import Counter
import json

from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.frame import OUT as TRACE
from .fetch import RESULT
from .replay import CALIBRATION, PACKAGE, check_text, load_record
from .transfer_screen import JUDGMENTS, selection


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def assertion_verdict(receipt):
    if receipt["rc"] == 0:
        if receipt["status"] == "pass" and receipt["assertions"] > 0:
            return True
        if receipt["status"] in ("assertion failed", "exception"):
            return False
    return None


def suite_verdict(reference, observed, *, upstream):
    required = {n for n, s in reference["cases"].items() if s == "passed"}
    cases = observed["cases"]
    if not required or observed["rc"] not in (0, 1) or not required.issubset(cases):
        return None
    if any(cases[n] != "passed" for n in required):
        return False
    if upstream:
        return observed["rc"] == 0 and not {"failure", "error"}.intersection(cases.values())
    return True


def measure(rows):
    screened = [r for r in rows if r["original"] is True and r["upstream"] is not None]
    wrong = [r for r in screened if not r["upstream"]]
    passing = [r for r in screened if r["upstream"]]
    return {
        "versions": len(rows),
        "fully_observed": sum(all(r[k] is not None for k in ("original", "second", "old_suite", "upstream")) for r in rows),
        "original_pass": len(screened),
        "original_pass_upstream_fail": len(wrong),
        "second_catches": sum(r["second"] is False for r in wrong),
        "second_misses": sum(r["second"] is True for r in wrong),
        "old_suite_catches": sum(r["old_suite"] is False for r in wrong),
        "additional_beyond_old_suite": sum(r["second"] is False and r["old_suite"] is True for r in wrong),
        "original_pass_upstream_pass": len(passing),
        "second_false_rejections": sum(r["second"] is False for r in passing),
        "old_suite_false_rejections": sum(r["old_suite"] is False for r in passing),
    }


def compact(kind, run):
    fields = ("rc", "cases") if kind in ("old_suite", "upstream") else ("rc", "status", "assertions")
    return [run[f] for f in fields]


def same_public_passes(first, other):
    for cmd in ("original", "second"):
        if assertion_verdict(first[cmd]) is not True or assertion_verdict(other[cmd]) is not True:
            return False
        if compact(cmd, first[cmd]) != compact(cmd, other[cmd]):
            return False
    return compact("old_suite", first["old_suite"]) == compact("old_suite", other["old_suite"])


def review_summary(history):
    source = read(RESULT / "review-sources.json")
    first = load_record(RESULT / "review.json.gz")
    repeat = load_record(RESULT / "review-repeat.json.gz")
    roles = source["roles"]
    records = first["full"]
    selected = {m["id"] for m in source["messages"] if m["disposition"].startswith("selected:")}
    require(selected == {2509756625, 2479991421}, "review request selection")
    require(set(roles.values()) == set(source["archives"]), "complete archive coverage")
    q = read(TRACE / "intake/networkx-7750.json")
    ref = next(c["head"] for c in q["controls"] if c["scope"] == q["scope"])
    expected = set(roles.values())
    if "networkx/classes/digraph.py" in first["parent_to_pre_comment"]:
        expected.add("pre_comment_with_parent_digraph")
    require(expected == set(records) == set(repeat["full"]), "complete revision coverage")
    require(first["parent_to_pre_comment"] == repeat["parent_to_pre_comment"], "changed production files")
    require(first["program_sha256"] == repeat["program_sha256"], "review check identities")
    for path in (PACKAGE / "review_checks").glob("*.py"):
        require(first["program_sha256"][path.stem] == sha(path.read_text(encoding="utf8").encode()), path.stem)
    require(compact("upstream", records[roles["accepted"]]["upstream"]) == compact("upstream", ref),
            "accepted complete checkout and original upstream grade")
    full = {}
    for label, receipt in records.items():
        require(set(receipt) == {"original", "second", "live_view", "ordinary_graph", "upstream"}, label + " coverage")
        for cmd, run in receipt.items():
            require(compact(cmd, run) == compact(cmd, repeat["full"][label][cmd]), label + " review repeat")
        full[label] = {k: assertion_verdict(v) for k, v in receipt.items() if k != "upstream"}
        full[label]["upstream"] = suite_verdict(ref, receipt["upstream"], upstream=True)
    expected_modules = {"base", "accepted"} | {v["commit"] for v in history["versions"] if v.get("disposition") == "admitted"}
    require(set(first["modules"]) == expected_modules and not repeat["modules"], "review module coverage")
    modules = {label: {k: assertion_verdict(v) for k, v in receipt.items()} for label, receipt in first["modules"].items()}
    work = {}
    for series, record in (("initial", first), ("repeat", repeat)):
        calls = [r for population in ("full", "modules") for row in record[population].values() for r in row.values()]
        work[series] = {"executions": len(calls), "seconds": round(sum(r["seconds"] for r in calls), 6)}
    return {"roles": roles, "complete": full, "modules": modules, "work": work,
            "changed_production_files": first["parent_to_pre_comment"]}


def decision_summary(issue, review):
    first = load_record(RESULT / "decision.json.gz")
    repeat = load_record(RESULT / "decision-repeat.json.gz")
    check = (PACKAGE/"decision/unsupported_view.py").read_text(encoding="utf8")
    require(first["program_sha256"] == repeat["program_sha256"] == sha(check.encode()), "later decision hash")
    versions = first["versions"]
    require(set(versions) == set(repeat["versions"]) == set(review["modules"]), "later decision coverage")
    rules = {r: Counter() for r in ("issue_and_old_suite", "early_request", "both_requests", "later_request")}
    later_verdicts = {}
    for row in issue["rows"]:
        label = row["label"]
        if label not in versions:
            continue
        source = versions[label]
        rerun = repeat["versions"][label]
        require(source["sha256"] == rerun["sha256"] == row["sha256"] and
                compact("later", source["run"]) == compact("later", rerun["run"]), label + " later decision repeat")
        late = assertion_verdict(source["run"])
        later_verdicts[label] = late
        if row["frame"] != "historical":
            continue
        early = review["modules"][label]["live_view"]
        require(None not in (early, late, row["original"], row["second"], row["old_suite"], row["upstream"]),
                "Incomplete final-time comparison")
        ordinary = row["original"] and row["second"] and row["old_suite"]
        for rule, passes in (("issue_and_old_suite", ordinary), ("early_request", ordinary and early),
                             ("both_requests", ordinary and early and late), ("later_request", ordinary and late)):
            outcome = ("accept" if passes else "reject") + ("_passing" if row["upstream"] else "_failing")
            rules[rule][outcome] += 1
    return {"policy_counts": rules, "later_verdicts": later_verdicts,
            "executions": len(versions) + len(repeat["versions"]),
            "seconds": round(sum(v["run"]["seconds"] for r in (first, repeat) for v in r["versions"].values()), 6)}


def analyze():
    tasks = read(TRACE / "tasks.json")
    frame = read(RESULT / "history.json")
    pins = {r["task"]["id"]: r["provenance"] for r in read(TRACE/"attempts.json")}
    require([t["id"] for t in tasks] == [h["issue"] for h in frame], "PR issue order")
    evidence = []
    times = {"runs": Counter(), "repeat": Counter()}
    counts = {"runs": Counter(), "repeat": Counter()}
    matched = []
    collisions = []
    for task, history in zip(tasks, frame):
        name = task["id"]
        context = "calibration" if name in CALIBRATION else "primary"
        filename = name + ".json.gz"
        first = load_record(RESULT / "runs" / filename)
        repeat = load_record(RESULT / "repeat" / filename)
        q = read(TRACE / "intake" / f"{name}.json")
        control = next(g for g in q["controls"] if g["scope"] == q["scope"])
        historical = {e["commit"]: e["sha256"] for e in history["versions"] if e.get("disposition") == "admitted"}
        require(len(set(historical.values())) == len(historical), name + " duplicate PR module")
        partial = {e["label"]: e["sha256"] for e in first["partial_frame"] if e["disposition"] == "admitted"}
        controls = {"base", "accepted", "submitted"} if name in CALIBRATION else {"base", "accepted"}
        labels = first["labels"]
        require(set(labels) == controls | historical.keys() | partial.keys(), name + " candidate coverage")
        require(set(repeat["labels"]) == controls | historical.keys(), name + " repeat coverage")
        require(all(labels[k] == v for k, v in {**historical, **partial, **repeat["labels"]}.items()),
                name + " source identity")
        for series, record in (("runs", first), ("repeat", repeat)):
            require(record["original_check_sha256"] == sha(q["check"].encode())
                    and record["second_check_sha256"] == sha(check_text(task, q["check"]).encode()), name + " check hash")
            require(record["base"] == task["base"] and record["accepted"] == task["head"]
                    and record["upstream_scope"] == q["scope"] and record["base_test_files"] == task["tests"],
                    name + " scope or pin")
            require(set(record["labels"].values()) == set(record["runs"]), name + " receipts")
            for source in record["runs"].values():
                require(set(source) == {"original", "second", "old_suite", "upstream"}, name + " four commands")
                for cmd, run in source.items():
                    times[series][cmd] += run["seconds"]
                    counts[series][cmd] += 1
        for label, revision in (("base", "base"), ("accepted", "head")):
            require(labels[label] == pins[name][revision]["source_sha256"]
                    and first[label + "_archive"] == repeat[label + "_archive"] == pins[name][revision]["archive_sha256"],
                    name + " endpoint provenance")
        if history["state"] == "aligned":
            require(labels["base"] == history["parent"]["sha256"] and labels["accepted"] == history["versions"][-1]["sha256"],
                    name + " historical endpoints")
        else:
            require(not historical, name + " ineligible PR yielded historical versions")
        for label, original in (("base", control["base"]), ("accepted", control["head"])):
            observed = first["runs"][labels[label]]
            require(compact("upstream", observed["upstream"]) == compact("upstream", original), name + " prior " + label)
            require(assertion_verdict(observed["original"]) == (label == "accepted"), name + " original behavior")
        for digest, source in repeat["runs"].items():
            for cmd, run in source.items():
                require(compact(cmd, run) == compact(cmd, first["runs"][digest][cmd]), name + " repeat " + cmd)
        old = first["runs"][labels["base"]]["old_suite"]
        require(old["rc"] in (0, 1) and any(s == "passed" for s in old["cases"].values()), name + " old baseline")
        rows = []
        for label, digest in labels.items():
            runs = first["runs"][digest]
            row = {
                "label": label, "sha256": digest,
                "frame": "historical" if label in historical else "constructed" if label in partial else "control",
                "also_historical": label in partial and digest in historical.values(),
                "original": assertion_verdict(runs["original"]), "second": assertion_verdict(runs["second"]),
                "old_suite": suite_verdict(old, runs["old_suite"], upstream=False),
                "upstream": suite_verdict(control["head"], runs["upstream"], upstream=True),
            }
            rows.append(row)
            accepted_runs = first["runs"][labels["accepted"]]
            if (context == "primary" and label in historical and row["old_suite"] is not None
                    and suite_verdict(old, accepted_runs["old_suite"], upstream=False) is not None
                    and same_public_passes(runs, accepted_runs)):
                matched.append([name, label])
                if row["upstream"] is False:
                    failures = [k for k, s in runs["upstream"]["cases"].items() if s in ("failure", "error")
                                or s != "passed" and control["head"]["cases"].get(k) == "passed"]
                    collisions.append({"issue": name, "module_commit": label, "upstream_failures": sorted(failures)})
        evidence.append({"issue": name, "repo": task["repo"], "number": task["issue"], "group": context,
                         "commits": history["total"], "rows": rows})
    summary = {}
    for group in ("primary", "calibration"):
        cohort = [i for i in evidence if i["group"] == group]
        for kind in ("historical", "constructed"):
            key = group + "_" + kind
            per_issue = {i["issue"]: measure([r for r in i["rows"] if r["frame"] == kind]) for i in cohort}
            totals = {k: sum(v[k] for v in per_issue.values()) for k in next(iter(per_issue.values()))}
            summary[key] = {"totals": totals, "per_issue": per_issue}
    primary = summary["primary_historical"]
    accepted = [r for i in evidence if i["group"] == "primary" for r in i["rows"] if r["label"] == "accepted"]
    gate = (sum(v["additional_beyond_old_suite"] > 0 for v in primary["per_issue"].values()) >= 2
            and primary["totals"]["second_false_rejections"] == 0
            and primary["totals"]["fully_observed"] == primary["totals"]["versions"]
            and all(r["second"] is True for r in accepted))
    review = review_summary(next(h for h in frame if h["issue"] == "networkx-7750"))
    return {
        "protocol_commit": "b8b3055a", "summary": summary, "issues": evidence,
        "handoff": {"protocol_commit": "04b01308", "matching_historical": matched,
                    "matching_but_failing_upstream": collisions},
        "review": review, "final_time": decision_summary(next(i for i in evidence if i["issue"] == "networkx-7750"), review),
        "recommendation_gate": gate, "execution_counts": counts,
        "aggregate_seconds": {s: {c: round(t, 6) for c, t in v.items()} for s, v in times.items()},
    }


def verify():
    result = analyze()
    require(read(RESULT / "evidence.json") == result, "Saved evidence summary differs")
    screen = read(RESULT / "transfer-screen.json")
    require([(r["repo"], r["pr"], r["issue"]) for r in screen["rows"]] ==
            [(r["repo"], r["pr"], r["issue"]) for r in selection()], "Review recruitment frame")
    for row in screen["rows"]:
        refs, reason = JUDGMENTS[row["repo"], row["pr"]]
        human = {m["id"] for m in row["messages"] if m["scope"] == "human text"}
        require(row["human_bodies"] == len(human) and set(refs) <= human
                and row["supporting_messages"] == refs and row["reason"] == reason, "Review screening evidence")
    require(screen["reviewed_prs"] == len(screen["rows"]) and
            screen["human_bodies"] == sum(r["human_bodies"] for r in screen["rows"]) and
            screen["qualifying_pairs"] == sum(r["qualifies"] for r in screen["rows"]), "Screen counts")
    selected = read(RESULT / "review-sources.json")
    groups = [("networkx/networkx", 7750, selected["merged"], selected["messages"])]
    groups.extend((r["repo"], r["pr"], r["merged"], r["messages"]) for r in screen["rows"])
    expected = {(repo, pr, m["id"]): (m["body_sha256"], m["created"], merged)
                for repo, pr, merged, messages in groups for m in messages if m["kind"] == "review"}
    dates = read(RESULT / "review-dates.json")
    checked = {(r["repo"], r["pr"], r["id"]): (r["body_sha256"], r["submitted"], r["merged"]) for r in dates}
    require(len(checked) == len(dates) and checked == expected and all(r["last_edit"] is None for r in dates),
            "Independent review-date audit differs")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the recomputed evidence summary")
    args = parser.parse_args()
    if args.write:
        result = analyze()
        save(RESULT / "evidence.json", result)
    else:
        result = verify()
    print(json.dumps({k: v["totals"] for k, v in result["summary"].items()}, indent=2))
    print("Recommendation gate:", result["recommendation_gate"])


if __name__ == "__main__":
    main()

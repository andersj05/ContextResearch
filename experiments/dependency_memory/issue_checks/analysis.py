"""Derive the paired outcomes from named test receipts and verify the independent repeats."""
import argparse
from collections import Counter
import json

from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.frame import OUT as TRACE
from .fetch import RESULT
from .replay import CALIBRATION, check_text, load_record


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


def analyze():
    tasks = read(TRACE / "tasks.json")
    frame = read(RESULT / "history.json")
    require([t["id"] for t in tasks] == [h["issue"] for h in frame], "PR issue order")
    evidence = []
    times = {"runs": Counter(), "repeat": Counter()}
    counts = {"runs": Counter(), "repeat": Counter()}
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
        require(labels["base"] == history["parent"]["sha256"] and labels["accepted"] == history["versions"][-1]["sha256"],
                name + " historical endpoints")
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
    return {
        "protocol_commit": "b8b3055a", "summary": summary, "issues": evidence,
        "recommendation_gate": gate, "execution_counts": counts,
        "aggregate_seconds": {s: {c: round(t, 6) for c, t in v.items()} for s, v in times.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the recomputed evidence summary")
    args = parser.parse_args()
    result = analyze()
    path = RESULT / "evidence.json"
    if args.write:
        save(path, result)
    else:
        require(read(path) == result, "Saved evidence summary differs")
    print(json.dumps({k: v["totals"] for k, v in result["summary"].items()}, indent=2))
    print("Recommendation gate:", result["recommendation_gate"])


if __name__ == "__main__":
    main()

"""Reconstruct the blind file selections and score against next-version path sets."""
import argparse
from collections import Counter
import json

from .capture import predict
from .policy import split_misses
from .records import OUT, PROJECTS, read, save

RULES = ("diff", "latest", "review")


def target_paths(files):
    return {row.get("old_path", path) if row.get("status") == "R" else path
            for path, row in files.items() if not path.startswith("/")}


def exact_cost(cases, rule, k):
    scores = Counter({"cases": len(cases), "open": 0, "hit_paths": 0, "target_paths": 0,
                      "any": 0, "complete": 0, "oracle_complete": 0,
                      "outside_diff": 0, "over_budget": 0, "ordering": 0})
    recalls = []
    for row in cases:
        target = set(row["target"])
        order = row["rankings"]
        selected = order[rule] if k is None else order[rule][:k]
        budget = len(selected) if k is None else k
        parts = split_misses(order["diff"], selected, target, budget)
        hits = parts.pop("hits")
        assert hits + sum(parts.values()) == len(target)
        scores.update(parts)
        scores.update({"open": len(selected), "hit_paths": hits, "target_paths": len(target),
                       "any": int(hits > 0), "complete": int(hits == len(target)),
                       "oracle_complete": int(parts["outside_diff"]+parts["over_budget"] == 0)})
        recalls.append(hits/len(target))
    return {**scores, "mean_path_recall": round(sum(recalls)/len(recalls), 6) if recalls else None}


def paired(cases, challenger, baseline, k):
    tally = Counter({key:0 for key in ("win","loss","tie","same_selection")})
    for row in cases:
        target = set(row["target"])
        a, b = (set(row["rankings"][key][:k]) for key in (challenger, baseline))
        left, right = target <= a, target <= b
        tally["win" if left>right else "loss" if left<right else "tie"] += 1
        tally["same_selection"] += int(a == b)
    return dict(tally)


def cohort(rows):
    scores = {str(k): {rule: exact_cost(rows, rule, k) for rule in RULES} for k in (1,2,3)}
    anchor_counts = Counter(len(r["rankings"]["anchors"]) for r in rows)
    return {"cases": len(rows), "anchor_histogram": dict(sorted(anchor_counts.items())),
            "scores": scores, "all_anchors": exact_cost(rows, "anchors", None),
            "entire_diff": exact_cost(rows, "diff", None),
            "pairs_at_two": {base:paired(rows,"review",base,2) for base in ("diff","latest")}}


def analyze(frames, before, locked, after):
    projects, rows, transitions = {}, [], {}
    counts = Counter()
    before_cost = Counter()
    after_cost = Counter()
    for project in PROJECTS:
        frame = frames[project]["changes"]
        ids = {str(c["change"]) for c in frame}
        if not (len(ids)==len(frame) and ids==before[project].keys()==locked[project].keys()==after[project].keys()):
            raise ValueError(f"Unreconciled identities in {project}")
        local = []
        disp = Counter()
        for c in frame:
            key = str(c["change"])
            info, truth = before[project][key], after[project][key]
            pred = predict(c, info)
            assert pred == locked[project][key]
            revs = {r["number"]:r for r in c["revisions"]}
            rev = pred.get("revision")
            if pred["disposition"] != "selected":
                expected = pred["disposition"]
            elif rev+1 not in revs:
                expected = "final_revision" if rev==max(revs) else "missing_successor"
            elif len(revs[rev]["parents"]) != 1 or revs[rev]["parents"]!=revs[rev+1]["parents"]:
                expected = "different_base"
            else:
                assert f"/revisions/{rev+1}/files/?base={rev}" in truth["receipt"]["url"]
                expected = "scored" if target_paths(truth["files"]) else "empty_delta"
            if truth["disposition"] != expected:
                raise ValueError(f"Invalid disposition for {project} {key}")
            disp[expected] += 1
            for receipt in info["receipts"]:
                before_cost.update({"requests":1, "bytes":receipt["bytes"], "seconds":receipt["seconds"],
                                    "retries": len(receipt["previous"])})
            if "receipt" in truth:
                rec = truth["receipt"]
                after_cost.update({"requests":1,"bytes":rec["bytes"],"seconds":rec["seconds"],
                                   "retries": len(rec["previous"])})
            if expected == "scored":
                ranks = pred["rankings"]
                target = sorted(target_paths(truth["files"]))
                for rule in RULES:
                    assert len(ranks[rule])==len(set(ranks[rule])) and set(ranks[rule])==set(ranks["diff"])
                entry = {"project":project, "change":int(key), "revision":rev, "target":target, "rankings":ranks}
                local.append(entry)
                transitions[f"{project}/{key}"] = {k:entry[k] for k in ("revision","target")}
        projects[project] = {"frame":len(frame), "dispositions":dict(sorted(disp.items())), **cohort(local)}
        counts.update(disp)
        rows += local
    overall = cohort(rows)
    pairs = overall["pairs_at_two"]
    case_count = len(rows)
    positive_both = sum(all(a["win"]>a["loss"] for a in p["pairs_at_two"].values()) for p in projects.values())
    advance = (case_count >= 30 and sum(p["cases"]>0 for p in projects.values()) >= 3
               and all(10*(x["win"]-x["loss"])>=case_count for x in pairs.values()) and positive_both>=2)
    initial = [rec for fr in frames.values() for rec in fr["receipts"]]
    return {"frame": sum(counts.values()), "dispositions": dict(sorted(counts.items())), "projects": projects,
            "overall": overall, "binding":cohort([r for r in rows if len(r["rankings"]["diff"])>2]),
            "positive_in_both_comparisons_projects": positive_both, "advance_to_editor_test":advance,
            "capture": {"frame_requests":len(initial),"frame_bytes":sum(r["bytes"] for r in initial),
                        "frame_seconds":round(sum(r["seconds"] for r in initial),4),
                        "before":dict(before_cost), "after":dict(after_cost)}, "scored_changes": transitions}


def result(out=OUT):
    return analyze(*(read(out/(name+".json.gz")) for name in ("frame","before","predictions","after")))


def verify(out=OUT):
    observed = json.loads(json.dumps(result(out)))
    if observed != read(out/"summary.json"):
        raise ValueError("File-reopening summary differs from recorded inputs and outcomes")
    return observed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--period", choices=["february","june"], default="february")
    args = parser.parse_args()
    out = OUT if args.period == "february" else OUT/"june"
    if args.write:
        save(out/"summary.json", result(out))
    v = verify(out)
    print(json.dumps({k:v[k] for k in ("frame","dispositions","advance_to_editor_test")}))
    print(json.dumps(v["overall"]["scores"]["2"]))

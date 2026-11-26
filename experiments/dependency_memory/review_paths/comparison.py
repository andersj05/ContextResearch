"""Compare a real third file open with the sharp two-file limit at each change."""
import argparse
from collections import Counter
from fractions import Fraction
import json

from .analysis import target_paths, verify as verify_rankings
from .records import OUT, read, save


def budget_counts(rows):
    counts = Counter({k:0 for k in ("cases","two","three","oracle_two","three_only","oracle_only",
                                      "opens_two","opens_three","outside_changes","wide_inside_changes",
                                      "ordering_only_changes","outside_new_paths","outside_existing_paths")})
    for order, target, files in rows:
        candidate, y = set(order), set(target)
        oracle = y <= candidate and len(y) <= 2
        two, three = y<=set(order[:2]), y<=set(order[:3])
        assert not two or (three and oracle)
        missing = y - candidate
        counts.update({"cases":1,"two":int(two),"three":int(three),"oracle_two":int(oracle),
                       "three_only":int(three and not oracle),"oracle_only":int(oracle and not three),
                       "opens_two":len(order[:2]),"opens_three":len(order[:3]),
                       "outside_changes":int(bool(missing)), "wide_inside_changes":int(not missing and len(y)>2),
                       "ordering_only_changes":int(oracle and not two)})
        for path,row in files.items():
            name = row.get("old_path",path) if row.get("status")=="R" else path
            if name in missing:
                counts["outside_new_paths" if row.get("status") in ("A","C") else "outside_existing_paths"] += 1
    assert counts["cases"] == sum(counts[k] for k in ("two","outside_changes","wide_inside_changes","ordering_only_changes"))
    assert counts["three"]-counts["oracle_two"] == counts["three_only"]-counts["oracle_only"]
    gained = counts["three"]-counts["two"]
    cost = counts["opens_three"]-counts["opens_two"]
    ratio = str(Fraction(cost,gained)) if gained else None
    return {**counts, "extra_opens":cost, "extra_complete":gained, "penalty_break_even_in_opens":ratio}


def period(out):
    summary = verify_rankings(out)
    preds, truth = (read(out/(name+".json.gz")) for name in ("predictions","after"))
    rows, projects = [], {}
    for project, changes in preds.items():
        batch = []
        for key,pred in changes.items():
            outcome = truth[project][key]
            if outcome["disposition"] != "scored":
                continue
            files = outcome["files"]
            batch.append((pred["rankings"]["latest"], target_paths(files), files))
        projects[project] = budget_counts(batch)
        rows += batch
    totals = budget_counts(rows)
    for k in (2,3):
        check = summary["overall"]["scores"][str(k)]["latest"]
        assert totals["two" if k==2 else "three"] == check["complete"]
    assert totals["oracle_two"] == summary["overall"]["scores"]["2"]["latest"]["oracle_complete"]
    return {"projects":projects,"totals":totals}


def result():
    feb, june = (read(path/"frame.json.gz") for path in (OUT,OUT/"june"))
    for p in feb:
        first,second = ({r["change"] for r in batch[p]["changes"]} for batch in (feb,june))
        assert first.isdisjoint(second)
    periods = {name:period(path) for name,path in (("february",OUT),("june",OUT/"june"))}
    periods["replicated_strict_inequality"] = all(p["totals"]["three"]>p["totals"]["oracle_two"] for p in periods.values())
    return periods


def verify():
    r = result()
    if r != read(OUT/"comparison.json"):
        raise ValueError("Budget comparison differs from the archived cases")
    return r


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    if parser.parse_args().write:
        save(OUT/"comparison.json",result())
    print(json.dumps(verify(),indent=2))

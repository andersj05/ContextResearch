"""Recount the primary and transfer scores from source metadata, including timestamp ties."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal

from .records import OUT, read, save


def seconds(stamp):
    date, _, fraction = stamp.partition(".")
    whole = datetime.fromisoformat(date).replace(tzinfo=timezone.utc)
    return Decimal(int(whole.timestamp())) + Decimal("0." + (fraction or "0"))


def recount(out):
    frame, source, outcomes = (read(out/(name+".json.gz")) for name in ("frame","before","after"))
    totals = Counter(dict.fromkeys(("cases","latest_two","latest_three","oracle_two",
                                    "tied_latest_paths","varying_verdicts","minimum_two","maximum_two"),0))
    for project, batch in frame.items():
        for change in batch["changes"]:
            key = str(change["change"])
            given, outcome = source[project][key], outcomes[project][key]
            revisions = sorted(change["revisions"], key=lambda r:r["created"])
            visible = []
            for comment in sorted(given["comments"],key=lambda r:r["updated"]):
                if comment["auto"] or comment["side"]!="REVISION" or comment["path"].startswith("/"):
                    continue
                if comment["author"] is None or comment["author"]==change["owner"]:
                    continue
                prior = [r for r in revisions if r["created"]<=comment["updated"]]
                if prior and prior[-1]["number"]==comment["revision"]:
                    visible.append(comment)
            if not visible:
                assert outcome["disposition"]=="no_external_inline"
                continue
            first = visible[0]
            incumbent = next(r for r in revisions if r["number"]==first["revision"])
            deadline = seconds(first["updated"])+300
            later = [r for r in revisions if r["number"]>incumbent["number"]]
            if not later or seconds(later[0]["created"])<=deadline:
                assert outcome["disposition"] in ("rapid_revision","final_revision")
                continue
            nxt = later[0]
            if nxt["number"]!=incumbent["number"]+1:
                assert outcome["disposition"]=="missing_successor"
                continue
            if nxt["parents"]!=incumbent["parents"] or len(nxt["parents"])!=1:
                assert outcome["disposition"]=="different_base"
                continue
            actual = {f.get("old_path",p) if f.get("status")=="R" else p for p,f in outcome["files"].items()
                      if not p.startswith("/")}
            if not actual:
                assert outcome["disposition"]=="empty_delta"
                continue
            assert outcome["disposition"]=="scored"
            weights = {p:f.get("lines_inserted",0)+f.get("lines_deleted",0) for p,f in given["files"].items()
                       if not p.startswith("/") and f.get("status")!="D"}
            by_size = sorted(weights,key=lambda p:(-weights[p],p))
            eligible = [r for r in visible if r["revision"]==first["revision"] and r["path"] in weights
                        and seconds(r["updated"])<=deadline]
            latest_time = max((r["updated"] for r in eligible),default=None)
            choices = sorted({r["path"] for r in eligible if r["updated"]==latest_time})
            orders = [[p]+[f for f in by_size if f!=p] for p in choices] or [by_size]
            possible = [actual.issubset(order[:2]) for order in orders]
            totals.update({"cases":1,"latest_two":possible[0],"latest_three":actual.issubset(orders[0][:3]),
                           "oracle_two":len(actual)<=2 and actual<=weights.keys(), "tied_latest_paths":len(choices)>1,
                           "varying_verdicts":min(possible)!=max(possible),"minimum_two":min(possible),
                           "maximum_two":max(possible)})
    return dict(totals)


def verify():
    raw = {name:recount(out) for name,out in (("february",OUT),("june",OUT/"june"))}
    for name, counts in raw.items():
        published = read(OUT/"comparison.json")[name]["totals"]
        assert [counts[k] for k in ("cases","latest_two","oracle_two","latest_three")]==[
            published[k] for k in ("cases","two","oracle_two","three")]
    if raw != read(OUT/"recount.json"):
        raise ValueError("Independent recount differs from archive")
    return raw


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    if parser.parse_args().write:
        save(OUT/"recount.json",{n:recount(d) for n,d in (("february",OUT),("june",OUT/"june"))})
    print(verify())

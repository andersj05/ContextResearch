"""Audit literal path evidence in the previously locked reviews, without storing comment prose."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import re

from .analysis import target_paths
from .capture import request
from .records import CACHE, OUT, read, save


def digest(value):
    return sha256(value.encode("utf-8")).hexdigest()


def tokens(text):
    return {s for token in re.findall(r"[\w./+\-]+",text) if (s:=token.strip("./"))}


def jobs():
    for time,out in (("february",OUT),("june",OUT/"june")):
        preds, outcomes = (read(out/(name+".json.gz")) for name in ("predictions","after"))
        for project, cases in preds.items():
            for num,pred in cases.items():
                if outcomes[project][num]["disposition"] == "scored":
                    yield time,project,num,pred,outcomes[project][num]


def collect(job):
    time, project, num, pred, _ = job
    path = CACHE/"mention-audit"/time/project/(num+".json.gz")
    if path.exists():
        return read(path)
    raw, receipt = request(project,f"/changes/{num}/comments/")
    published = {r["id"]:(p,r) for p,rs in raw.items() for r in rs}
    comments = []
    for locked in pred["comments"]:
        p,row = published[locked["id"]]
        if p != locked["path"] or row["updated"] != locked["updated"]:
            raise ValueError(f"Public record changed at {project}/{num}/{locked['id']}")
        text = row["message"]
        words = tokens(text)
        comments.append({"id":row["id"],"path":p,"updated":row["updated"],"body_sha256":digest(text),
                         "tokens":sorted(map(digest,words)),
                         "basenames":sorted({digest(s.rsplit("/",1)[-1]) for s in words})})
    result = {"period":time,"project":project,"change":num,"comments":comments,"receipt":receipt}
    save(path,result)
    return result


def summarize():
    rows = read(OUT/"mentions.json.gz")
    periods = {}
    positives = []
    for job,row in zip(jobs(),rows,strict=True):
        period,project,num,pred,truth=job
        assert (period,project,num)==(row["period"],row["project"],row["change"])
        assert [(r["id"],r["updated"],r["path"]) for r in row["comments"]]==[
            (r["id"],r["updated"],r["path"]) for r in pred["comments"]]
        counts=periods.setdefault(period,Counter({key:0 for key in
            ("changes","comments","inside_paths","outside_paths","inside_full","outside_full",
             "inside_basename","outside_basename","changes_with_outside","changes_with_outside_basename")}))
        words={t for c in row["comments"] for t in c["tokens"]}
        bare={t for c in row["comments"] for t in c["basenames"]}
        targets=target_paths(truth["files"])
        diff=set(pred["rankings"]["diff"])
        counts.update({"changes":1,"comments":len(row["comments"]),"changes_with_outside":bool(targets-diff)})
        outside_hit=False
        for p in sorted(targets):
            category="inside" if p in diff else "outside"
            full=digest(p) in words
            base=digest(p.rsplit("/",1)[-1]) in bare
            assert not full or base
            counts.update({category+"_paths":1,category+"_full":full,category+"_basename":base})
            if base:
                positives.append({"period":period,"project":project,"change":num,"path":p,"group":category,
                                  "full":full})
                outside_hit |= category=="outside"
        counts["changes_with_outside_basename"]+=int(outside_hit)
    return {"periods":{k:dict(v) for k,v in periods.items()},"matched_path_occurrences":positives}


def verify():
    r=summarize()
    if r!=read(OUT/"mention-summary.json"):
        raise ValueError("Literal path audit differs from the recorded comment fingerprints")
    return r


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch",action="store_true")
    args=parser.parse_args()
    if args.fetch:
        with ThreadPoolExecutor(max_workers=4) as pool:
            rows=list(pool.map(collect,jobs()))
        save(OUT/"mentions.json.gz",rows)
        save(OUT/"mention-summary.json",summarize())
    print(verify()["periods"])

"""Reconstruct all distinct submitted source files and repeat the upstream grades."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import json

from . import actors
from .grading import clean_pass, key, sandbox_task, snapshot
from .intake import OUT, read, save, sha, sources
from .study import response


def one(task):
    name=key(task)
    src=json.loads(gzip.decompress((OUT/"source-files.json.gz").read_bytes()))[name]["base"]["source"]
    first=actors.edit(src,response(name+".first")["edits"])[0]
    submissions={"first":first}
    submissions.update({k:actors.edit(first,response(name+"."+k)["edits"])[0] for k in "ABC"})
    grades=read(OUT/"grades"/(name+".json"))["states"]
    cache={}
    comparisons={}
    for arm,text in submissions.items():
        h=sha(text.encode())
        if h not in cache:
            grade=sandbox_task(task,text,True,["suite",*task["scope"]])
            cache[h]={"rc":grade["rc"],"counts":grade["counts"],"bad":grade["bad"],"pass":clean_pass(grade)}
        entry=cache[h]
        original=grades[arm]
        if (entry["rc"]!=original["grade"]["rc"] or entry["counts"]!=original["grade"]["counts"] or
                sorted(entry["bad"])!=sorted(original["grade"]["bad"]) or entry["pass"]!=original["grade_pass"]):
            raise ValueError("Independent grade disagrees on "+name+" "+arm)
        comparisons[arm]=h
    return name,{"submissions":comparisons,"distinct_grades":cache}


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["fetch-pins","repeat"])
    args=p.parse_args()
    tasks=read(OUT/"intake.json")["tasks"]
    if args.action=="fetch-pins":
        for t in tasks.values():
            sources(t)
            for rev in ("base","head"):
                if (snapshot(t,rev)/".study-ready").read_text()!=t["archives"][rev]:
                    raise ValueError("upstream archive digest "+key(t))
    else:
        with ThreadPoolExecutor(max_workers=3) as pool: results=dict(pool.map(one,tasks.values()))
        save(OUT/"regrade.json",results)
        print("Matched",sum(len(v["submissions"]) for v in results.values()),"submissions and",
              sum(len(v["distinct_grades"]) for v in results.values()),"independent source grades")

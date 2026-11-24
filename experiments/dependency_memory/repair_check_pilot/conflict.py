"""Conditional experiment on issued instructions for conflicting public evidence."""
import argparse
import gzip
import json
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from . import actors, grading, study
from .intake import OUT, PACKAGE, read, save, sha

HERE=OUT/"conflict"
ARMS=("ordinary","reconcile")


def prepare():
    if (HERE/"intake.json").exists(): raise FileExistsError("conflict freeze exists")
    original=read(OUT/"intake.json")
    final=json.loads(gzip.decompress((OUT/"packets/final.json.gz").read_bytes()))["prompts"]
    text=(PACKAGE/"CONFLICT_PROTOCOL.md").read_text(encoding="utf8")
    directions={k:" ".join(text.split(marker)[1].strip().split("\n\n",1)[0].splitlines()) for k,marker in
                zip(ARMS,("**Ordinary review**","**Reconcile the expectations**"))}
    screened={}
    inputs={}
    for name,t in original["tasks"].items():
        base=read(OUT/"public"/(name+".review.json"))["ordinary"]
        chk=read(OUT/"public"/(name+".final.json"))["reader"]["observation"]["status"]
        included=(name!="arrow-1181" and base["smoke"]["rc"]==0 and (base["public_suite"] or {}).get("counts",{}).get("failure",0)>0 and chk=="pass")
        screened[name]={"included":included,"raw_check":chk,"ordinary":base["public_suite"]["counts"] if base["public_suite"] else {}}
        if not included: continue
        for repeat in range(1,9):
            for a in ARMS:
                ident=f"{name}.{a}.{repeat:02d}"
                inputs[ident]=final[name+".C"]+"\n\nReview instruction\n"+directions[a]
    order=sorted(inputs)
    random.Random(2026112306).shuffle(order)
    path=HERE/"packets/final.json.gz"
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open("xb") as f: f.write(gzip.compress(json.dumps({"order":order,"prompts":inputs,"sha256":{k:sha(v.encode()) for k,v in inputs.items()}}).encode(),mtime=0))
    save(HERE/"intake.json",{"implementation":original["implementation"],"client":original["client"],"screened":screened,
         "directions":directions,"protocol_sha256":sha((PACKAGE/"CONFLICT_PROTOCOL.md").read_bytes()),
         "runner_sha256":sha((PACKAGE/"conflict.py").read_bytes()),"seed":2026112306,"model":original["model"],"frozen_utc":study.utc()})
    print("Eligible", [n for n,v in screened.items() if v["included"]],len(inputs),"calls")


def score():
    tasks=read(OUT/"intake.json")["tasks"]
    pack=json.loads(gzip.decompress((HERE/"packets/final.json.gz").read_bytes()))
    groups={}
    records={}
    for ident in pack["order"]:
        n,arm,_=ident.split(".")
        rec=read(HERE/"episodes"/(ident+".json"))
        if rec["prompt_sha256"]!=pack["sha256"][ident]: raise ValueError("conflict prompt drift")
        initial=study.candidate(tasks[n])[0]
        final,status=actors.edit(initial,(rec.get("answer") or {}).get("edits",[]))
        h=sha(final.encode())
        groups[(n,h)]=final
        records[ident]={"task":n,"arm":arm,"status":rec["status"],"edit":status,"sha256":h,
                        "tokens":rec.get("usage",{}).get("totalTokens"),"seconds":rec.get("seconds"),
                        "changed":final!=initial}
    def grade(item):
        (n,h),source=item
        g=grading.sandbox_task(tasks[n],source,True,["suite",*tasks[n]["scope"]])
        return (n,h),{"pass":grading.clean_pass(g),"counts":g["counts"],"bad":g["bad"],"rc":g["rc"]}
    with ThreadPoolExecutor(max_workers=3) as pool: grades=dict(pool.map(grade,groups.items()))
    totals={}
    for rec in records.values():
        n,a=rec["task"],rec["arm"]
        rec["grade"]=grades[(n,rec["sha256"])]
        cell=totals.setdefault(n,{x:Counter() for x in ARMS})[a]
        cell.update(calls=1,passed=int(rec["status"]=="answered" and rec["grade"]["pass"]),edits=int(rec["changed"]),
                    tokens=rec["tokens"] or 0,seconds=rec["seconds"] or 0,missing_usage=int(rec["tokens"] is None))
    out={"rows":records,"by_issue":totals,"distinct_source_grades":len(grades),
         "keep_first":{n:read(OUT/"grades"/(n+".json"))["states"]["first"]["grade_pass"] for n in totals}}
    save(HERE/"summary.json",out)
    print(totals)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=("prepare","dispatch","score"))
    a=p.parse_args()
    if a.action=="prepare": prepare()
    elif a.action=="score": score()
    else:
        frozen=read(HERE/"intake.json")
        if frozen["runner_sha256"]!=sha((PACKAGE/"conflict.py").read_bytes()): raise ValueError("conflict runner drift")
        study.OUT=HERE
        study.dispatch("final")

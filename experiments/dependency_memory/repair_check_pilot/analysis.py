"""Independently grade delivered source and compare public checks on the same states."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
import gzip
import json
from math import comb

from . import actors
from .grading import clean_pass, code, key, sandbox_task
from .intake import OUT, read, save, sha
from .study import candidate, ordinary, packet_path, receipt, response


def ablations(base,gold):
    before=base.splitlines(keepends=True)
    after=gold.splitlines(keepends=True)
    # A unified-diff hunk uses three context lines, merging changes up to six lines apart.
    groups=list(SequenceMatcher(None,before,after,autojunk=False).get_grouped_opcodes(3))
    if len(groups)<2: return {}
    variants={}
    for i,g in enumerate(groups):
        lo,hi=g[0][1],g[-1][2]
        first,last=g[0][3],g[-1][4]
        variants["omit-hunk-"+str(i+1)]="".join(after[:first]+before[lo:hi]+after[last:])
    return variants


def evaluate(task):
    name=key(task)
    base,gold=code(task,"base"),code(task,"head")
    first,st=candidate(task)
    sources={"base":base,"reference":gold,"first":first}
    statuses={"first":st}
    for arm in "ABC":
        sources[arm],statuses[arm]=actors.edit(first,response(name+"."+arm)["edits"])
    sources.update(ablations(base,gold))
    check_text={"reader":response(name+".reader")["check"],"ordinary_review":response(name+".review")["check"],
                "issue_literal":actors.literal(task)}
    cache={}
    results={}
    for label,source in sources.items():
        digest=sha(source.encode())
        if digest not in cache:
            grade=sandbox_task(task,source,True,["suite",*task["scope"]])
            cache[digest]={"grade":{k:grade[k] for k in ("command","rc","counts","bad","seconds")},
                           "grade_pass":clean_pass(grade),"ordinary":ordinary(task,source),
                           "checks":{kind:actors.execute_check(task,source,txt) for kind,txt in check_text.items()}}
        results[label]={"source_sha256":digest,**cache[digest]}
    if results["base"]["grade_pass"] or not results["reference"]["grade_pass"]:
        raise ValueError("Independent source controls disagree on "+name)
    result={"task":name,"states":results,"edits":statuses,"checks":check_text,"unique_sources":len(cache)}
    save(OUT/"grades"/(name+".json"),result)
    print(name,len(cache),[results[a]["grade_pass"] for a in ("first","A","B","C")],flush=True)
    return result


def passes_ordinary(state):
    suite=state["ordinary"]["public_suite"]
    return state["ordinary"]["smoke"]["rc"]==0 and bool(suite and suite["rc"]==0 and suite["counts"].get("passed",0))


def binomial_sign(n,m):
    return min(1,2*sum(comb(n+m,j) for j in range(min(n,m)+1))/2**(n+m)) if n+m else 1


def summarize():
    frozen=read(OUT/"intake.json")
    rows=[]
    pairs={}
    checks={}
    costs={k:{"tokens":0,"episode_seconds":0,"missing_usage":0,"public_seconds":0,"format_seconds":0} for k in "ABC"}
    grade_by_issue={}
    for name,task in frozen["tasks"].items():
        data=read(OUT/"grades"/(name+".json"))
        states=data["states"]
        passed={k:receipt(name+"."+k)["status"]=="answered" and states[k]["grade_pass"] for k in ("first","A","B","C")}
        row={"id":name,"repo":task["repo"],"issue":task["issue"],"frame":task["frame"],"pass":passed,
             "changed":{k:states[k]["source_sha256"]!=states["first"]["source_sha256"] for k in "ABC"},
             "ordinary_first":passes_ordinary(states["first"]),"checks":{}}
        for kind in data["checks"]:
            row["checks"][kind]={s:states[s]["checks"][kind]["status"] for s in ("base","reference","first")}
        rows.append(row)
        grade_by_issue[name]=data
        for arm in "ABC":
            prep="review" if arm=="A" else "reader"
            for identity in (name+".first",name+"."+prep,name+"."+arm):
                rec=receipt(identity)
                costs[arm]["tokens"]+=rec.get("usage",{}).get("totalTokens",0)
                costs[arm]["missing_usage"]+=int("usage" not in rec)
                costs[arm]["episode_seconds"]+=rec.get("seconds",0)
            orig=read(OUT/"public"/(name+".review.json"))["ordinary"]
            observation=read(OUT/"public"/(name+".final.json"))[prep]["observation"]
            costs[arm]["public_seconds"]+=orig["smoke"]["seconds"]+(orig["public_suite"] or {}).get("seconds",0)+observation["seconds"]
            costs[arm]["format_seconds"]+=read(OUT/"public"/(name+".format.json"))[arm]/1e9
    for old,new in (("A","B"),("B","C"),("first","A"),("first","B"),("first","C")):
        gains=[r["id"] for r in rows if not r["pass"][old] and r["pass"][new]]
        losses=[r["id"] for r in rows if r["pass"][old] and not r["pass"][new]]
        leave={}
        for repo in sorted({r["repo"] for r in rows}):
            subset=[r for r in rows if r["repo"]!=repo]
            leave[repo]=[sum(int(r["pass"][new])-int(r["pass"][old]) for r in subset),len(subset)]
        pairs[old+"-"+new]={"gains":gains,"losses":losses,"two_sided_exact_sign_p":binomial_sign(len(gains),len(losses)),
                           "leave_one_repository_out":leave}
    for k in ("reader","ordinary_review","issue_literal"):
        valid=[r["id"] for r in rows if r["checks"][k]["reference"]=="pass" and r["checks"][k]["base"] in ("assertion failed","exception")]
        checks[k]={"base_to_reference":valid,
            "reference_pass":sum(r["checks"][k]["reference"]=="pass" for r in rows),
            "reference_status":dict(Counter(r["checks"][k]["reference"] for r in rows)),
            "flags_incorrect_first":[r["id"] for r in rows if r["id"] in valid and not r["pass"]["first"]
                                     and r["checks"][k]["first"] in ("assertion failed","exception")],
            "wrong_alarm_passing_first":[r["id"] for r in rows if r["pass"]["first"] and
                                  r["checks"][k]["first"] in ("assertion failed","exception")]}
    variants=[]
    for name,d in grade_by_issue.items():
        valid=name in checks["reader"]["base_to_reference"]
        for label,s in d["states"].items():
            if label.startswith("omit-hunk-"):
                variants.append({"issue":name,"variant":label,"graded_pass":s["grade_pass"],"ordinary_pass":passes_ordinary(s),
                                 "reader":s["checks"]["reader"]["status"],"validated_reader":valid})
    result={"issues":rows,"successes":{a:sum(r["pass"][a] for r in rows) for a in ("first","A","B","C")},
            "paired":pairs,"checks":checks,"costs_per_deployed_arm":costs,"constructed_variants":variants,
            "generation_status":dict(Counter(read(p)["status"] for p in (OUT/"episodes").glob("*.json")))}
    save(OUT/"summary.json",result)
    print(result["successes"],checks["reader"],"variants",len(variants))
    return result


def audit():
    frozen=read(OUT/"intake.json")
    tasks=frozen["tasks"]
    seen=set()
    for phase in ("first","review","final"):
        packs=json.loads(gzip.decompress(packet_path(phase).read_bytes()))
        for name,prompt in packs["prompts"].items():
            r=receipt(name)
            if sha(prompt.encode())!=r["prompt_sha256"] or r["prompt_sha256"]!=packs["sha256"][name]:
                raise ValueError("packet integrity "+name)
            if r["thread"] in seen: raise ValueError("reused actor")
            seen.add(r["thread"])
    for t in tasks.values():
        name=key(t)
        records=read(OUT/"grades"/(name+".json"))["states"]
        if records["base"]["grade_pass"] or not records["reference"]["grade_pass"]: raise ValueError(name)
        base=code(t,"base")
        first,_=actors.edit(base,response(name+".first")["edits"])
        sources={"base":base,"reference":code(t,"head"),"first":first,**ablations(base,code(t,"head"))}
        for a in "ABC": sources[a]=actors.edit(first,response(name+"."+a)["edits"])[0]
        if set(sources)!=set(records) or any(sha(s.encode())!=records[k]["source_sha256"] for k,s in sources.items()):
            raise ValueError("submission replay "+name)
    print("Verified",len(tasks),"issues and",len(seen),"distinct threads")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["grade","summarize","audit"])
    args=p.parse_args()
    if args.action=="grade":
        tasks=read(OUT/"intake.json")["tasks"]
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(evaluate,[t for t in tasks.values() if not (OUT/"grades"/(key(t)+".json")).exists()]))
    elif args.action=="summarize": summarize()
    else: audit()

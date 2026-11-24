"""Check the frozen repair cohort, paired budgets, and saved named test results."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "experiments/dependency_memory/results/trace_repair_2026-11-24"


def load(path):
    return json.loads((DATA/path).read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify():
    launch = load("launch.json")
    tasks = load("tasks.json")
    attempts = load("attempts.json")
    accepted = []
    for item in attempts:
        task = item["task"]
        q = load("intake/"+task["id"]+".json")
        if q["state"] != "qualified":
            continue
        accepted.append(task)
        require(q["public_base"]["status"] in ("assertion failed","exception")
                and q["public_head"]["status"]=="pass" and q["public_head"]["assertions"]>0, task["id"])
        control = next(g for g in q["controls"] if g["scope"]==q["scope"])
        require(control["head"]["rc"]==0 and control["base"]["rc"]==1 and q["baseline_failures"], task["id"])
        require(all(control["base"]["cases"][n]=="failure" and control["head"]["cases"][n]=="passed"
                    for n in q["baseline_failures"]),task["id"])
    require(tasks==accepted and max(Counter(t["repo"] for t in tasks).values())<=3,"selection")
    for base, mapping in [(ROOT,launch["implementation"]),(DATA,launch["input_sha256"])]:
        for path,digest in mapping.items():
            require(hashlib.sha256((base/path).read_bytes()).hexdigest()==digest,path)
    ids=[t["id"] for t in tasks]
    random.Random(launch["seed"]).shuffle(ids)
    desired=[{"id":task,"arm":arm} for i,task in enumerate(ids)
             for arm in (("ordinary","trace") if i%2==0 else ("trace","ordinary"))]
    require(desired==launch["allocation"],"assignment")
    result = load("results.json")
    table={r["id"]:r for r in result["issues"]}
    totals = Counter()
    verdicts = {}
    for task in tasks:
        ident=task["id"]
        q=load("intake/"+ident+".json")
        head=next(g["head"] for g in q["controls"] if g["scope"]==q["scope"])
        for arm in ("ordinary","trace"):
            name=ident+"-"+arm
            kit=load("starters/"+name+".json")
            require(len(kit["source"].encode())==kit["source_bytes"]<=8000,name+" starter")
            history=sorted((DATA/"operations").glob(name+"-r*.json"))
            require(1<=len(history)<=4,name+" turns")
            usage=0
            elapsed=kit["seconds"]
            counters=Counter()
            for i,path in enumerate(history,1):
                step=load(path)
                dispatch=step["identity"]
                receipt=load("episodes/edit/"+dispatch+".json")
                packet=load("packets/edit/"+dispatch+".json")
                require(dispatch==f"{name}-r{i}" and step["round"]==i, dispatch)
                require((kit["source"] in packet["prompt"]) and len(packet["prompt"].encode())<=36000
                        and receipt["prompt_sha256"]==hashlib.sha256(packet["prompt"].encode()).hexdigest(),dispatch)
                require(receipt["client"]==launch["client"] and receipt["model"]["model"]==launch["model"]
                        and all(receipt["model"][x]==0 for x in ("active_mcp","prior_turns","project_instructions")),dispatch)
                tokens=receipt.get("usage",{}).get("totalTokens")
                require(tokens==step["tokens"] and len(step["observation"].encode())<=10000,dispatch)
                if tokens is None or usage+tokens>40000 or elapsed+receipt.get("seconds",0)>=360:
                    require(not step["edits"] and bool(step["stop"]),dispatch+" budget")
                require((i==len(history))==bool(step["stop"]),dispatch+" terminal")
                usage+=tokens or 0
                elapsed+=step["seconds"]
                counters.update({k:step[k] for k in ("rerun","test")})
            require(counters["rerun"]<=2 and counters["test"]<=1,name+" public executions")
            a=load("grades/"+name+".json")
            b=load("regrade/"+name+".json")
            row=table[ident][arm]
            require(a["run"]["rc"]==b["run"]["rc"] and a["run"]["cases"]==b["run"]["cases"],name+" regrade")
            passed = a["run"]["rc"]==0 and all(a["run"]["cases"].get(n)=="passed" for n,s in head["cases"].items()
                                                if s=="passed") and not ({"failure","error"} & set(a["run"]["cases"].values()))
            require(passed==a["passed"]==b["passed"]==row["passed"],name+" grade")
            require(usage==row["cost"]["tokens"] and abs(elapsed-row["cost"]["seconds"])<.001,name+" cost")
            require(row["same_named_grades"] and row["repeat_passed"]==passed,name+" repeat")
            totals[arm]+=passed
            totals["model_turns"]+=len(history)
            verdicts[ident,arm]=passed
    wins=sum(verdicts[t,"trace"] and not verdicts[t,"ordinary"] for t in ids)
    losses=sum(verdicts[t,"ordinary"] and not verdicts[t,"trace"] for t in ids)
    d=wins+losses
    p=min(1,2*sum(math.comb(d,k) for k in range(min(wins,losses)+1))/(2**d))
    s=result["summary"]
    require((wins,losses,p)==(s["trace_only"],s["ordinary_only"],s["paired_sign_p"]),"paired test")
    require(all(totals[a]==s[a] for a in ("ordinary","trace")),"paired totals")
    incomplete={a:sum(table[t][a]["stop"]=="model unavailable" for t in ids) for a in ("ordinary","trace")}
    complete_wins={a:sum(table[t][a]["passed"] for t in ids if table[t][a]["stop"]!="model unavailable")
                   for a in ("ordinary","trace")}
    complete_pairs=sum(all(table[t][a]["stop"]!="model unavailable" for a in ("ordinary","trace")) for t in ids)
    low=complete_wins["trace"]-complete_wins["ordinary"]-incomplete["ordinary"]
    high=complete_wins["trace"]+incomplete["trace"]-complete_wins["ordinary"]
    for item in load("postgrade-examples.json"):
        statuses={name:rec["status"] for name,rec in item["runs"].items()}
        row=table[item["issue"]][item["arm"]]
        require(row["public_pass"] and not row["passed"] and row["touched"], item["issue"])
        require(statuses["base"] in {"exception","assertion failed"} and statuses["submission"]=="assertion failed"
                and statuses["accepted"]=="pass",item["issue"]+" follow-up")
    return dict(issues=len(ids),regraded=2*len(ids),**totals,uninterrupted_pairs=complete_pairs,
                net_passes_if_missing_arbitrary=[low, high])


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))

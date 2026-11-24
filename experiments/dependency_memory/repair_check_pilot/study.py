"""Freeze intake, create public packets, dispatch text-only actors and grade locally."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import gzip
import json
import os
from pathlib import Path
import random
import subprocess
import time

from ..handoff_reuse import model_session
from . import actors
from .grading import PYTHON, LEGACY_PYTHON, code, key, qual_path, sandbox_task, snapshot
from .intake import OUT, PACKAGE, PROJECTS, ROOT, WORK, read, save, sha

SEED=2026112305
ROLES={"first":["first"],"review":["review","reader"],"final":["A","B","C"]}
FILES=("PROTOCOL.md","INTAKE_EXTENSION.md","intake.py","grading.py","actors.py","study.py","analysis.py")


def utc():
    return datetime.now(timezone.utc).isoformat()


def safe_log(run):
    return {k:run[k] for k in ("command","rc","counts","seconds") if k in run}


def compact_qual(q):
    return {"state":q["state"],"runs":[{"scope":z["scope"],"head":safe_log(z["head"]),
              "base":safe_log(z["base"]) if z["base"] else None,
              "base_failed":z["base"]["bad"] if z["base"] else []} for z in q.get("runs",[])]}


def freeze():
    if (OUT/"intake.json").exists(): raise FileExistsError("intake already sealed")
    result={"frozen_utc":utc(),"rule_commit":"4f28e482","reserve_commit":"dd2c3549","audit":{},"tasks":{}}
    for index,(repo,mod) in enumerate(PROJECTS.items()):
        pool=read(WORK/"metadata"/mod/"pool.json")
        cap=3 if index<4 else min(3,12-len(result["tasks"]))
        entries=[]
        count=0
        for t in pool:
            if count==cap: break
            rec={k:t[k] for k in ("pr","created","reason")}
            entries.append(rec)
            if t["reason"]!="metadata eligible": continue
            path=qual_path(t)
            if not path.is_file(): raise ValueError("Outstanding control for "+key(t))
            q=read(path)
            rec.update(issue=t["issue"],control=compact_qual(q))
            if q["state"]!="qualified": continue
            task={**t,"scope":q["scope"],"ordinary_test":q["ordinary_test"],
                  "frame":"original" if index<4 else "reserve",
                  "base_source_sha256":sha(code(t,"base").encode()),
                  "head_source_sha256":sha(code(t,"head").encode()),
                  "archives":{r:(snapshot(t,r)/".study-ready").read_text(encoding="ascii") for r in ("base","head")}}
            result["tasks"][key(t)]=task
            count+=1
        result["audit"][mod]={"pool_size":len(pool),"screened":entries,"admitted":count}
    result["runtimes"]={name:{"packages":subprocess.check_output([str(py),"-m","pip","freeze"],text=True).splitlines(),
        "python":subprocess.check_output([str(py),"--version"],text=True).strip()} for name,py in
        [("default",PYTHON),("tqdm",LEGACY_PYTHON)] if py.is_file()}
    result["implementation"]={n:sha((PACKAGE/n).read_bytes()) for n in FILES}
    result["adapter"]={f.name:sha(f.read_bytes()) for f in (Path(model_session.__file__),ROOT/"experiments/dependency_memory/rollback_pilot/subscription/process.py")}
    result["client"]={"version":"codex-cli 0.169.1","sha256":"f76f94d08b0793bfa129ae62c09341ee32ae96d57e69968ae6b8d7c71a20d8c4"}
    result["model"]=model_session.MODEL
    result["seed"]=SEED
    save(OUT/"intake.json",result)
    print("Intake",list(result["tasks"]))


def receipt(identity):
    return read(OUT/"episodes"/(identity+".json"))


def response(identity):
    r=receipt(identity)
    return r.get("answer") or {"note":"","edits":[],"check":"","expected":""}


def receipt_ok(identity):
    return receipt(identity)["status"]=="answered"


def candidate(task):
    source=code(task,"base")
    return actors.edit(source,response(key(task)+".first")["edits"])


def ordinary(task,source):
    smoke=sandbox_task(task,source,False,["smoke",task["file"]])
    suite=sandbox_task(task,source,False,["suite",task["ordinary_test"]]) if task["ordinary_test"] else None
    return {"smoke":safe_log(smoke),"public_suite":safe_log(suite) if suite else None,
            "diagnostic":suite["tail"][-550:] if suite and suite["rc"] else ""}


def compact(value):
    return json.dumps(value,ensure_ascii=False,separators=(",",":"))


def evidence(task,stage):
    ident=key(task)
    loc=OUT/"public"/(ident+"."+stage+".json")
    if loc.exists(): return read(loc)
    source,edit_status=candidate(task)
    if stage=="review":
        data={"edit_status":edit_status,"first_editor_note":response(ident+".first")["note"],
              "ordinary":ordinary(task,source)}
    else:
        data={}
        for role in ("reader","review"):
            reply=response(ident+"."+role)
            data[role]={"note":reply["note"],"expected":reply["expected"],"check":reply["check"],
                        "observation":actors.execute_check(task,source,reply["check"])}
            if role=="review": data[role]["edits"]=reply["edits"]
    save(loc,data)
    return data


def prompts_for(task,stage):
    ident=key(task)
    base=code(task,"base")
    if stage=="first": return {ident+".first":actors.packet(task,base,"first")}
    source,_=candidate(task)
    log=compact(evidence(task,"review"))
    if stage=="review":
        return {ident+"."+r:actors.packet(task,source,r,log=log,base=base) for r in ROLES[stage]}
    records=evidence(task,"final")
    public=compact(records["reader"])
    inputs={"A":(log+"\n"+compact(records["review"]),""),
            "B":(log+"\n"+public,""),"C":(log,public)}
    result={}
    times={}
    for arm,(journal,highlight) in inputs.items():
        before=time.perf_counter_ns()
        result[ident+"."+arm]=actors.packet(task,source,"final",log=journal,focus=highlight,base=base)
        times[arm]=time.perf_counter_ns()-before
    save(OUT/"public"/(ident+".format.json"),times)
    return result


def packet_path(stage):
    return OUT/"packets"/(stage+".json.gz")


def packets(stage):
    path=packet_path(stage)
    if path.exists(): raise FileExistsError(path)
    tasks=read(OUT/"intake.json")["tasks"]
    with ThreadPoolExecutor(max_workers=3) as pool:
        sets=list(pool.map(lambda t:prompts_for(t,stage),tasks.values()))
    rows={k:v for group in sets for k,v in group.items()}
    order=sorted(rows)
    random.Random(SEED+list(ROLES).index(stage)).shuffle(order)
    pack={"order":order,"prompts":rows,"sha256":{k:sha(v.encode()) for k,v in rows.items()}}
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        stream.write(gzip.compress(json.dumps(pack,ensure_ascii=True).encode(),mtime=0))
    print(stage,len(order),sha(path.read_bytes()))


def dispatch(stage):
    frozen=read(OUT/"intake.json")
    if any(sha((PACKAGE/n).read_bytes())!=h for n,h in frozen["implementation"].items()): raise ValueError("implementation drift")
    exe,client=model_session.client()
    if client!=frozen["client"]: raise ValueError("client drift")
    model_session.SCHEMA=actors.SCHEMA
    path=packet_path(stage)
    pack=json.loads(gzip.decompress(path.read_bytes()))
    folder=OUT/"episodes";folder.mkdir(exist_ok=True)
    def one(ident):
        dest=folder/(ident+".json")
        if dest.exists(): return
        prompt=pack["prompts"][ident]
        if sha(prompt.encode())!=pack["sha256"][ident]: raise ValueError("packet digest drift")
        before=time.monotonic()
        with model_session.session(exe) as (server,thread,meta):
            record={"identity":ident,"stage":stage,"utc":utc(),"model":meta,"thread":thread,
                    "prompt_sha256":pack["sha256"][ident],"status":"admitted"}
            with dest.open("x",encoding="utf8") as f: json.dump(record,f)
            start=time.monotonic()
            try:
                msg=model_session.generate(server,thread,prompt)
                record.update(usage=msg["usage"],turn=msg["turn_id"])
                answer=json.loads(msg["text"])
                if set(answer)!={"note","edits","check","expected"}: raise ValueError("response shape")
                record.update(status="answered",answer=answer)
            except Exception as err:
                record.update(status="missing or invalid",error=type(err).__name__+": "+str(err)[:120])
            record.update(generation_seconds=round(time.monotonic()-start,6),seconds=round(time.monotonic()-before,6))
            save(dest,record)
        print(ident,record["status"],flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(one,pack["order"]))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=("freeze","packets","dispatch"))
    p.add_argument("phase",choices=ROLES,nargs="?")
    args=p.parse_args()
    if args.action=="freeze": freeze()
    elif args.action=="packets": packets(args.phase)
    else: dispatch(args.phase)

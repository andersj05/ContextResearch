"""Freeze, meter and grade a matched study of scoped handoff decisions."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
from time import perf_counter_ns

from . import cases, inputs, model_session, rule, study, worker

OUT = inputs.PACKAGE.parent/"results"/"handoff_model_2026-11-18"
SEED = 2026111817
ARMS = ("log","rule")
TIMINGS = ("early","late")
SCENARIOS = ("first-small","first-large","last-small","last-large","other-variant","other-context")
SLOTS = (4,2)


def token(value):
    return inputs.digest(worker.encode(value))[:16]


def line(scope,argv,outcome):
    # Independent equal budgets include newline delimiters, including unused slots.
    return f"{scope[0]} {scope[1]} {argv} {outcome}".ljust(40)+"\n"


def compact(rows, cap, known):
    pinned = [r for r in rows if r[:3]==known]
    other = [r for r in rows if r[:3]!=known]
    return (other[-(cap-len(pinned)):] if len(pinned)<cap else [])+pinned


def make_cases():
    local=json.loads((inputs.RESULT/"freeze.json").read_bytes())
    result={}
    values={}
    for project,(_,old,new) in inputs.RELEASES.items():
        prev=inputs.RESULT/"sessions"/(project+".repeat.1.jsonl")
        history=[json.loads(s) for s in prev.read_bytes().splitlines()][1]["checks"]
        for si,scenario in enumerate(SCENARIOS):
            pos=(0,1,4,5,5,5)[si]
            cmd=list(history[pos]["command"])
            version,offset=old,11
            if scenario=="other-variant":
                cmd[2]=1
            if scenario=="other-context":
                if project=="toolz": offset=23
                else: version=new
            config=study.setup_config(project,version,offset,local)
            gold,cost=study.execute("capture",config,[cmd])
            rng=random.Random(f"{SEED}-{project}-{si}")
            aliases=list(range(10,100)); rng.shuffle(aliases)
            names={worker.key(v["command"]):f"Q{aliases.pop()}" for v in history}
            if worker.key(cmd) not in names:
                names[worker.key(cmd)]=f"Q{aliases.pop()}"
            old_scope=("S"+str(aliases.pop()),"E"+str(aliases.pop()))
            target_scope=(old_scope[0] if version==old else "S"+str(aliases.pop()),
                          old_scope[1] if offset==11 else "E"+str(aliases.pop()))
            target=(*target_scope,names[worker.key(cmd)])
            expected=token(gold[0]["outcome"])
            for value in [v["outcome"] for v in history]+[gold[0]["outcome"]]:
                h=token(value)
                if h in values and values[h]!=value: raise ValueError("Outcome token collision")
                values[h]=value
            for arm in ARMS:
                rows=[(*old_scope,names[worker.key(v["command"])],token(v["outcome"])) for v in history
                      if arm=="log" or rule.retain(v["elapsed_ns"])]
                for timing in TIMINGS:
                    known=target if timing=="early" else None
                    a=compact(rows,SLOTS[0],known)
                    kept=compact(a,SLOTS[1],known)
                    notebook="".join(line(r[:2],r[2],r[3]) for r in kept)
                    notebook += (" "*40+"\n")*(SLOTS[1]-len(kept))
                    assert len(notebook.encode())==82
                    prompt=("A coding handoff records an exact result token for a source snapshot, "
                            "execution configuration and command including arguments. The three IDs "
                            "must all match. Return the recorded result token if verified for the request. "
                            "Otherwise return RERUN.\nRows (snapshot configuration command result):\n"
                            +notebook+"Requested snapshot, configuration and command: "+" ".join(target))
                    ident=f"{project}.{scenario}.{timing}.{arm}"
                    result[ident]=dict(identity=ident,project=project,scenario=scenario,arm=arm,timing=timing,
                        query=cmd,config=config,gold=expected,first_rows=a,final_rows=kept,target=target,
                        exact_available=any(r[:3]==target for r in kept),prompt=prompt,
                        prompt_sha256=inputs.digest(prompt.encode()),source_block_sha256=inputs.digest(prev.read_bytes()),
                        reference_ns=cost if arm=="log" and timing=="early" else 0)
    return result


def bind():
    if (OUT/"freeze.json").exists(): raise FileExistsError("Already frozen")
    all_cases=make_cases()
    order=list(all_cases); random.Random(SEED).shuffle(order)
    _,client=model_session.client()
    files=("ONLINE_PROTOCOL.md","online.py","model_session.py","rule.py","cases.py","worker.py","study.py")
    local_files={p:inputs.digest((inputs.PACKAGE/p).read_bytes()) for p in files}
    transport=Path(model_session.__file__).resolve().parents[1]/"rollback_pilot"/"subscription"/"process.py"
    inputs.write_json(OUT/"freeze.json",dict(created_utc=study.now(),seed=SEED,model=model_session.MODEL,
        client=client,bindings=local_files,transport_sha256=inputs.digest(transport.read_bytes()),
        offline_summary_sha256=inputs.digest((inputs.RESULT/"summary.json").read_bytes()),
        packet_order=order,cases=all_cases))


def verify_bindings(frozen):
    for name,sha in frozen["bindings"].items():
        if inputs.digest((inputs.PACKAGE/name).read_bytes())!=sha:
            raise ValueError("Online study code or contract changed: "+name)
    transport=Path(model_session.__file__).resolve().parents[1]/"rollback_pilot"/"subscription"/"process.py"
    if inputs.digest(transport.read_bytes())!=frozen["transport_sha256"]:
        raise ValueError("Changed protocol transport")
    if inputs.digest((inputs.RESULT/"summary.json").read_bytes())!=frozen["offline_summary_sha256"]:
        raise ValueError("Changed primary offline study")
    for case in frozen["cases"].values():
        if inputs.digest(case["prompt"].encode())!=case["prompt_sha256"]:
            raise ValueError("Changed prompt")


def admit(exe,case):
    episode_start=perf_counter_ns()
    folder=OUT/"observations"; folder.mkdir(exist_ok=True)
    path=folder/(case["identity"]+".jsonl")
    if path.exists(): raise ValueError("Identity already admitted")
    with model_session.session(exe) as (server,thread,meta):
        path.touch(exist_ok=False)
        study.append(path,dict(event="admitted",utc=study.now(),thread_id=thread,
                    prompt_sha256=case["prompt_sha256"],identity=case["identity"],**meta))
        before=perf_counter_ns()
        try:
            answer=model_session.generate(server,thread,case["prompt"])
        except Exception as error:
            study.append(path,dict(event="unknown",seconds=(perf_counter_ns()-before)/1e9,error=str(error)[:250]))
            raise
        model_ns=perf_counter_ns()-before
        study.append(path,dict(event="reply",model_ns=model_ns,**answer))
    try:
        obj=json.loads(answer["text"])
        act=obj["answer"] if isinstance(obj,dict) and set(obj)=={"answer"} else None
    except (ValueError,TypeError,KeyError):
        act=None
    rerun_ns=0
    if act=="RERUN":
        fresh,rerun_ns=study.execute("capture",case["config"],[case["query"]])
        outcome=token(fresh[0]["outcome"])
    else:
        outcome=act
    correct=(outcome==case["gold"] and (act=="RERUN" or case["exact_available"]))
    study.append(path,dict(event="grade",action=act,actual=outcome,rerun_ns=rerun_ns,correct=correct,
                           episode_ns=perf_counter_ns()-episode_start))


def preflight():
    exe,model=model_session.client()
    with model_session.session(exe) as (server,_,meta):
        entries=server.rpc("model/list",{"limit":100,"includeHidden":True})["data"]
        if not any(row.get("model")==model_session.MODEL or row.get("id")==model_session.MODEL for row in entries):
            raise ValueError("Model missing from service list")
        return dict(client=model,profile=meta,model_calls=0,utc=study.now())


def launch():
    frozen=json.loads((OUT/"freeze.json").read_bytes())
    verify_bindings(frozen)
    exe,current=model_session.client()
    if current!=frozen["client"]: raise ValueError("Client drift")
    check=json.loads((OUT/"preflight.json").read_bytes())
    if check["client"]!=current or check["model_calls"]!=0: raise ValueError("Preflight drift")
    targets=[]
    for key in frozen["packet_order"]:
        path=OUT/"observations"/(key+".jsonl")
        if not path.exists(): targets.append(frozen["cases"][key])
        elif json.loads(path.read_bytes().splitlines()[-1])["event"]!="grade":
            raise RuntimeError("Incomplete identity retained: "+key)
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i in range(0,len(targets),2):
            jobs=[pool.submit(admit,exe,c) for c in targets[i:i+2]]
            for job in jobs: job.result()
            print(f"{i+len(jobs)}/{len(targets)} new terminal records",flush=True)


def summarize():
    frozen=json.loads((OUT/"freeze.json").read_bytes()); verify_bindings(frozen)
    totals={}; threads=set(); cost_fields=("inputTokens","cachedInputTokens","outputTokens","reasoningOutputTokens")
    for ident in frozen["packet_order"]:
        case=frozen["cases"][ident]; k=case["arm"]+"-"+case["timing"]
        t=totals.setdefault(k,dict(scheduled=0,complete=0,correct=0,supported_reuse=0,
            reruns=0,unnecessary_reruns=0,wrong_verification=0,exact_matcher_reuse=0,model_ns=0,rerun_ns=0,episode_ns=0,
            **{f:0 for f in cost_fields}))
        t["scheduled"]+=1; t["exact_matcher_reuse"]+=case["exact_available"]
        p=OUT/"observations"/(ident+".jsonl")
        if not p.exists(): continue
        rows=[json.loads(s) for s in p.read_bytes().splitlines()]
        adm=rows[0]
        if adm["prompt_sha256"]!=case["prompt_sha256"] or adm["thread_id"] in threads:
            raise ValueError("Prompt or thread binding mismatch")
        threads.add(adm["thread_id"])
        if [v["event"] for v in rows]!=["admitted","reply","grade"]: continue
        _,a,g=rows
        rerun=g["action"]=="RERUN"
        verified=(not rerun and case["exact_available"] and g["action"]==case["gold"])
        okay=(rerun and g["actual"]==case["gold"]) or verified
        if g["correct"]!=okay: raise ValueError("Decision grade mismatch")
        t["complete"]+=1; t["reruns"]+=rerun; t["correct"]+=okay; t["supported_reuse"]+=verified
        t["wrong_verification"]+=not rerun and not verified
        t["unnecessary_reruns"]+=rerun and case["exact_available"]
        t["model_ns"]+=a["model_ns"]; t["rerun_ns"]+=g["rerun_ns"]
        t["episode_ns"]+=g["episode_ns"]
        for f in cost_fields: t[f]+=a["usage"][f]
    return dict(scheduled=len(frozen["packet_order"]),admitted_threads=len(threads),
                complete=sum(v["complete"] for v in totals.values()),groups=totals,
                gold_execution_ns=sum(c["reference_ns"] for c in frozen["cases"].values()))


if __name__=="__main__":
    import sys
    choice,=sys.argv[1:]
    if choice=="freeze": bind()
    elif choice=="preflight": inputs.write_json(OUT/"preflight.json",preflight())
    elif choice=="launch": launch()
    elif choice=="score": inputs.write_json(OUT/"summary.json",summarize())
    else: raise ValueError("Use freeze, preflight, launch or score")

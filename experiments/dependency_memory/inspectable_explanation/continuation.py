"""One administrative continuation; preserve all admitted original identities."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from pathlib import Path
import argparse
import json
import os
import re
import time

from . import study, tasks, analysis
from ..inspectable_repair import runner, client
from ..inspectable_math_batch.batch import recoverable
from ..rollback_pilot.records import digest, wire, strict_loads

PROTOCOL=Path(__file__).with_name("PROTOCOL_CONTINUATION.md")


def seal(parent):
    parent=Path(parent)
    m=runner.check_bundle(parent)
    events,calls=runner.journal(parent),runner.receipts(parent)
    admissions={e["call_id"]:e for e in events if e["type"]=="admitted"}
    settled={e["call_id"] for e in events if e["type"] in {"received","unknown"}}
    lost=sorted(set(admissions)-settled)
    if len(admissions)!=181 or len(calls)!=174 or len(lost)!=7 or set(calls)!=settled:
        raise ValueError("Original interruption boundary differs; do not guess outcomes")
    if events[-1]["type"] in {"completed","completed_with_gaps","stopped"}:
        raise ValueError("Original allocation is already sealed")
    cohort={t["id"]:t for t in m["tasks"]}
    replacements=[]
    for identity in lost:
        task_id,stage=identity.split("--")
        task=cohort[task_id]
        failed=calls[task_id+"--initial"]["text"] if stage!="initial" else None
        request=tasks.render(task,stage,failed)
        if digest(request)!=admissions[identity]["request_sha256"]:
            raise ValueError("Unknown reservation input mismatch")
        replacements.append(dict(call_id=identity,task_id=task_id,stage=stage,request=request,
            started_utc=admissions[identity]["at"],status="unknown",
            error={"error_type":"CoordinatorInterruption","reason_code":"progress_file_replacement_failure","observation":{}}))
    record={"at":runner.now(),"original_journal_before_seal_sha256":digest((parent/"events.jsonl").read_bytes()),
        "cause":"Windows PermissionError WinError 5 replacing progress.part with progress.json",
        "admissions":181,"saved_received":174,"lost_admitted_outcomes":lost,
        "interpretation":"Missing outcomes, not wrong responses. No usage or answer is reconstructed.",
        "discovery_summary_inspected":True,"new_model_calls":0}
    runner.write_new(parent/"interruption.json",record)
    if (parent/"progress.part").exists():
        runner.write_new(parent/"interruption_progress.json",runner.read(parent/"progress.part"))
    for receipt in replacements:
        path=parent/"calls"/(receipt["call_id"]+".json")
        runner.write_new(path,receipt)
        runner.append(parent/"events.jsonl",{"type":"unknown","call_id":receipt["call_id"],"at":runner.now(),"receipt_sha256":digest(path.read_bytes())})
    runner.append(parent/"events.jsonl",{"type":"stopped","reason":"progress_file_replacement_failure","at":runner.now()})
    runner.write_new(parent/"analysis.json",analysis.summarize(m,runner.receipts(parent),runner.journal(parent)))
    runner.write_new(parent/"verification.json",study.verify(parent))
    return record


def parent_calls(m):
    root=runner.ROOT
    for relative,expected in m["parent_bindings"].items():
        if digest((root/relative).read_bytes())!=expected:
            raise ValueError("Sealed parent changed")
    return runner.receipts(root/m["parent_directory"])


def prepare(folder,parent,checked,fixture=False):
    folder,parent=Path(folder).resolve(),Path(parent).resolve()
    if folder.exists():
        raise ValueError("New continuation directory required")
    original=runner.check_bundle(parent)
    study.verify(parent)
    if runner.journal(parent)[-1]["type"]!="stopped" or "parent_bindings" in original:
        raise ValueError("Only one stopped original allocation may continue")
    if not fixture and (not checked or checked.get("audit_passed") is not True or
            (checked.get("model"),checked.get("effort"),checked.get("model_listed"))!=(client.MODEL,client.EFFORT,True)):
        raise ValueError("Fresh matching preflight required")
    previous=runner.receipts(parent)
    paths=[parent/"manifest.json",parent/"events.jsonl",*(parent/"calls").glob("*.json")]
    bindings=runner.source_bindings(PROTOCOL)
    for path in Path(__file__).parent.glob("*.py"):
        bindings[path.relative_to(runner.ROOT).as_posix()]=digest(path.read_bytes())
    m={**original,"id":folder.name,"created_utc":runner.now(),"title":original["title"]+" · administrative continuation",
        "evidence_kind":"fixture" if fixture else "model","source_bindings":bindings,"preflight":checked,
        "protocol":PROTOCOL.read_text(encoding="utf-8"),"parent_directory":parent.relative_to(runner.ROOT).as_posix(),
        "parent_bindings":{p.relative_to(runner.ROOT).as_posix():digest(p.read_bytes()) for p in paths},
        "parent_admissions":len(previous),"max_calls":original["max_calls"]-len(previous),
        "original_max_calls":original["max_calls"],"historical_unknowns":sum(c["status"]=="unknown" for c in previous.values())}
    folder.mkdir(parents=True)
    for relative in bindings:
        destination=folder/"source"/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/"manifest.json",m)
    runner.write_new(folder/"manifest.sha256.json",{"sha256":digest((folder/"manifest.json").read_bytes())})
    return m


def next_work(m,calls):
    partials,initials=[],[]
    for task in m["tasks"]:
        initial=calls.get(task["id"]+"--initial")
        if initial is None:
            initials.append((task,"initial",None))
        elif initial.get("grade",{}).get("status")=="incorrect":
            remaining=[a for a in task["arm_order"] if task["id"]+"--"+a not in calls]
            if remaining:
                partials.append((task,remaining[0],initial["text"]))
    return partials+initials


def run(folder,transport=None):
    folder=Path(folder)
    m=runner.check_bundle(folder,current=True)
    previous=parent_calls(m)
    if (folder/"run.lock").exists() or runner.journal(folder):
        raise ValueError("Started continuation cannot restart")
    if m["max_calls"]+m["parent_admissions"]!=m["original_max_calls"]:
        raise ValueError("Cumulative cap changed")
    with (folder/"run.lock").open("x",encoding="utf-8") as f:
        f.write(str(os.getpid()))
    transport=transport or client.Transport(m["preflight"],runner.ROOT/"tmp"/"explanation-continuation-live")
    events=folder/"events.jsonl"
    runner.append(events,{"type":"started","at":runner.now()})
    calls={}
    all_calls=dict(previous)
    queue=deque(next_work(m,all_calls))
    admitted=errors=0
    halt=False
    wall=time.monotonic()
    with ThreadPoolExecutor(max_workers=m["workers"]) as pool:
        pending={}
        while queue or pending:
            while queue and len(pending)<m["workers"] and not halt:
                task,stage,failed=queue.popleft()
                identity=task["id"]+"--"+stage
                if identity in all_calls or admitted>=m["max_calls"]:
                    raise ValueError("Repeated identity or exhausted cumulative cap")
                runner.append(events,{"type":"admitted","call_id":identity,"request_sha256":digest(tasks.render(task,stage,failed)),"at":runner.now()})
                admitted+=1
                pending[pool.submit(study.receive,transport,task,stage,failed)]=(task,stage,failed)
            if not pending:
                break
            done,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in sorted(done,key=lambda f:pending[f][0]["id"]):
                task,stage,failed=pending.pop(future)
                receipt=future.result()
                path=folder/"calls"/(receipt["call_id"]+".json")
                runner.write_new(path,receipt)
                calls[receipt["call_id"]]=receipt
                all_calls[receipt["call_id"]]=receipt
                runner.append(events,{"type":receipt["status"],"call_id":receipt["call_id"],"at":runner.now(),"receipt_sha256":digest(path.read_bytes())})
                print(wire({"call":receipt["call_id"],"status":receipt["status"],"new_admissions":admitted,"new_received":sum(c["status"]=="received" for c in calls.values()),"new_unknown":errors}),flush=True)
                if receipt["status"]=="unknown":
                    errors+=1
                    halt |= not recoverable(receipt) or errors>=10
                if not halt:
                    initial=all_calls.get(task["id"]+"--initial")
                    if initial and initial.get("grade",{}).get("status")=="incorrect":
                        remaining=[a for a in task["arm_order"] if task["id"]+"--"+a not in all_calls]
                        if remaining:
                            queue.appendleft((task,remaining[0],initial["text"]))
    runner.append(events,{"type":"stopped" if halt else "completed_with_gaps" if errors or m["historical_unknowns"] else "completed","at":runner.now()})
    combined_events=runner.journal(runner.ROOT/m["parent_directory"])+runner.journal(folder)
    result=analysis.summarize(m,all_calls,combined_events)
    result.update(continuation_admissions=admitted,continuation_received=sum(c["status"]=="received" for c in calls.values()),
        continuation_unknown=errors,continuation_wall_seconds=round(time.monotonic()-wall,4),administrative_amendment=True)
    runner.write_new(folder/"analysis.json",result)
    runner.write_new(folder/"verification.json",verify(folder))
    return result


def verify(folder):
    folder=Path(folder)
    m=runner.check_bundle(folder)
    previous=parent_calls(m)
    calls,events=runner.receipts(folder),runner.journal(folder)
    if set(previous)&set(calls):
        raise ValueError("Repeated parent identity")
    admissions={e["call_id"]:e for e in events if e["type"]=="admitted"}
    completions={e["call_id"]:e for e in events if e["type"] in {"received","unknown"}}
    if len(admissions)!=sum(e["type"]=="admitted" for e in events) or set(admissions)!=set(calls) or set(completions)!=set(calls):
        raise ValueError("Continuation reconciliation failed")
    all_calls={**previous,**calls}
    cohort={t["id"]:t for t in m["tasks"]}
    queue=deque(next_work(m,previous))
    outstanding={}
    seen=dict(previous)
    peak=errors=0
    halt=False
    for e in events:
        if e["type"]=="admitted":
            if halt or not queue:
                raise ValueError("Admission violates frozen continuation scheduler")
            task,stage,failed=queue.popleft()
            identity=task["id"]+"--"+stage
            if identity!=e["call_id"] or identity in outstanding or identity in previous:
                raise ValueError("Continuation identity/order mismatch")
            request=tasks.render(task,stage,failed)
            if request!=calls[identity]["request"] or digest(request)!=e["request_sha256"]:
                raise ValueError("Actor request changed")
            outstanding[identity]=task
            peak=max(peak,len(outstanding))
        elif e["type"] in {"received","unknown"}:
            identity=e["call_id"]
            task=outstanding.pop(identity)
            c=calls[identity]
            seen[identity]=c
            if c["status"]!=e["type"] or digest((folder/"calls"/(identity+".json")).read_bytes())!=e["receipt_sha256"]:
                raise ValueError("Receipt integrity mismatch")
            if c["status"]=="unknown":
                errors+=1
                halt |= not recoverable(c) or errors>=10
            if not halt:
                # Reconstruct only completions already encountered, not future receipts.
                initial=seen.get(task["id"]+"--initial")
                if initial and initial.get("grade",{}).get("status")=="incorrect":
                    remaining=[a for a in task["arm_order"] if task["id"]+"--"+a not in seen]
                    if remaining:
                        queue.appendleft((task,remaining[0],initial["text"]))
    if outstanding or peak>m["workers"] or len(calls)+len(previous)>m["original_max_calls"]:
        raise ValueError("Outstanding calls or cap violation")
    if events[-1]["type"] in {"completed","completed_with_gaps"} and (halt or queue):
        raise ValueError("Incomplete work labeled completed")
    checked=0
    for identity,c in all_calls.items():
        if c["status"]!="received":
            continue
        task=cohort[c["task_id"]]
        expected,_=tasks.independent(task["prompt"])
        try:
            value=strict_loads(c["text"])
            valid=(type(value) is dict and set(value)=={"answer","explanation"} and all(type(v) is str for v in value.values())
                and len(c["text"].encode("utf-8"))<=8192 and re.fullmatch(r"(?:0|[1-9][0-9]{0,29})",value["answer"]) is not None)
            correct=bool(valid and value["answer"]==expected)
        except (ValueError,KeyError,TypeError):
            valid=correct=False
        if c["grade"]!=tasks.grade(task,c["text"]) or c["grade"]["expected"]!=expected or c["grade"]["status"]!=("correct" if correct else "incorrect" if valid else "invalid"):
            raise ValueError("Independent combined regrading mismatch")
        if m["evidence_kind"]=="model":
            meta=c["metadata"]
            inv=meta["mcp_inventory"]
            if (meta.get("requested_model"),meta.get("session_model"),meta.get("effort"))!=(m["model"],m["model"],m["effort"]):
                raise ValueError("Model metadata mismatch")
            if not inv.get("complete_inventory") or any(inv.get(k)!=0 for k in ("tool_count","resource_count","resource_template_count")):
                raise ValueError("Unexpected accessible tool/resource")
            items=meta.get("protocol_observation",{}).get("item_counts",{})
            if not items or set(items) - {"userMessage","reasoning","agentMessage"}:
                raise ValueError("Unexpected tool item")
        checked+=1
    return {"passed":True,"verified_utc":runner.now(),"new_model_calls":0,"continuation_admissions":len(calls),
        "cumulative_admissions":len(all_calls),"received_regraded":checked,"historical_unknowns":m["historical_unknowns"],
        "continuation_unknowns":errors,"peak_in_flight":peak,"parent_bindings_verified":True,"duplicate_identities":0}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=("seal","prepare","run","verify"))
    p.add_argument("--run",type=Path,required=True)
    p.add_argument("--parent",type=Path)
    p.add_argument("--preflight",type=Path)
    a=p.parse_args()
    if a.command=="seal": result=seal(a.run)
    elif a.command=="prepare":
        m=prepare(a.run,a.parent,runner.read(a.preflight))
        result={k:m[k] for k in ("id","parent_admissions","max_calls","original_max_calls","historical_unknowns")}
    elif a.command=="run": result=run(a.run)
    else: result=verify(a.run)
    print(json.dumps(result,indent=2))

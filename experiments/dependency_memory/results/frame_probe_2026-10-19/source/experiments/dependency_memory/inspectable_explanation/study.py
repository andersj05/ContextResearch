"""One-time frozen collection; offline verification never dispatches calls."""
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from pathlib import Path
import os
import re
import time

from ..inspectable_repair import runner, client
from ..inspectable_math_batch.batch import recoverable
from ..rollback_pilot.records import digest, strict_loads, wire
from . import tasks, analysis

PROTOCOL = Path(__file__).with_name("PROTOCOL.md")
PHASES = ("discovery", "confirmation")


def prepare(folder, checked=None, fixture=False):
    folder = Path(folder)
    if folder.exists():
        raise ValueError("A frozen allocation needs a new directory")
    if not fixture and (not checked or checked.get("audit_passed") is not True or
            (checked.get("model"),checked.get("effort"),checked.get("model_listed")) != (client.MODEL,client.EFFORT,True)):
        raise ValueError("Matching model/effort preflight required")
    excluded, exclusions = set(), {}
    for path in sorted((runner.ROOT/"experiments/dependency_memory/results").glob("inspectable_*/manifest.json")):
        m = runner.read(path)
        if m["evidence_kind"] == "model":
            excluded.update(t["prompt"] for t in m["tasks"])
            exclusions[path.relative_to(runner.ROOT).as_posix()] = digest(path.read_bytes())
    cohort = tasks.generate(excluded)
    certificates = []
    for task in cohort:
        expected, certificate = tasks.independent(task["prompt"])
        if expected != tasks.oracle(task)[0]:
            raise ValueError("Independent oracle mismatch")
        certificates.append({"task_id":task["id"],"expected":expected,**certificate})
    bindings = runner.source_bindings(PROTOCOL)
    for path in Path(__file__).parent.glob("*.py"):
        bindings[path.relative_to(runner.ROOT).as_posix()] = digest(path.read_bytes())
    m = dict(schema_version=1,suite=tasks.SUITE,id=folder.name,
        title="Failed explanation ablation · 240 fresh tasks · GPT-5.6 Luna low",
        created_utc=runner.now(),evidence_kind="fixture" if fixture else "model",model=client.MODEL,
        effort=client.EFFORT,immutable_model_revision=None,seed=tasks.SEED,task_count=len(cohort),
        max_calls=1200,workers=8,tasks=cohort,tasks_sha256=digest(wire(cohort)),source_bindings=bindings,
        exclusion_manifests=exclusions,preflight=checked,protocol=PROTOCOL.read_text(encoding="utf-8"),
        limitations=["One authored task family selected after prior results; prospectively reserved confirmation is not an external benchmark.",
            "Natural failed answers; explanation-only may itself contain a numeric answer.",
            "Visible field intervention, not private reasoning or native compaction.",
            "Provider revision, sampling seed, subscription debit and unknown-call usage unavailable."])
    folder.mkdir(parents=True)
    for relative in bindings:
        destination=folder/"source"/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/"manifest.json",m)
    runner.write_new(folder/"manifest.sha256.json",{"sha256":digest((folder/"manifest.json").read_bytes())})
    runner.write_new(folder/"pre_live_audit.json",{"passed":True,"tasks_checked":len(cohort),"real_model_calls":0,"tasks":certificates})
    return m


def receive(transport, task, stage, failed):
    text=tasks.render(task,stage,failed)
    receipt=dict(call_id=task["id"]+"--"+stage,task_id=task["id"],stage=stage,request=text,started_utc=runner.now())
    started=time.monotonic()
    try:
        response=transport.generate(text)
        receipt.update(response,status="received",grade=tasks.grade(task,response["text"]))
    except Exception as error:
        detail={"error_type":type(error).__name__}
        if isinstance(error,client.ProtocolError):
            try:
                safe=strict_loads(str(error))
                if type(safe) is dict and set(safe)<={"reason_code","rpc_method","rpc_numeric_code","observation"}:
                    detail.update(safe)
            except ValueError:
                pass
        receipt.update(status="unknown",error=detail)
    receipt["elapsed_seconds"]=round(time.monotonic()-started,4)
    return receipt


def run(folder, transport=None):
    folder=Path(folder)
    m=runner.check_bundle(folder,current=True)
    if m["suite"]!=tasks.SUITE or m["workers"]!=8 or m["max_calls"]!=1200:
        raise ValueError("Unexpected allocation")
    for relative,sha in m["exclusion_manifests"].items():
        if digest((runner.ROOT/relative).read_bytes())!=sha:
            raise ValueError("Exclusion evidence changed")
    if (folder/"run.lock").exists() or runner.journal(folder):
        raise ValueError("Started allocations cannot restart")
    if transport is None and m["evidence_kind"]!="model":
        raise ValueError("Synthetic transport must be explicitly supplied")
    with (folder/"run.lock").open("x",encoding="utf-8") as f:
        f.write(str(os.getpid()))
    transport=transport or client.Transport(m["preflight"],runner.ROOT/"tmp"/"explanation-live")
    events=folder/"events.jsonl"
    runner.append(events,{"type":"started","at":runner.now()})
    admitted=errors=0
    halt=False
    wall=time.monotonic()
    calls={}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for phase in PHASES:
            if halt:
                break
            queue=deque((t,"initial",None) for t in m["tasks"] if t["phase"]==phase)
            pending={}
            while queue or pending:
                while queue and len(pending)<8 and not halt:
                    task,stage,failed=queue.popleft()
                    if admitted>=m["max_calls"]:
                        raise ValueError("Admission ceiling reached")
                    runner.append(events,{"type":"admitted","call_id":task["id"]+"--"+stage,
                        "request_sha256":digest(tasks.render(task,stage,failed)),"at":runner.now()})
                    admitted+=1
                    pending[pool.submit(receive,transport,task,stage,failed)]=(task,stage,failed)
                if not pending:
                    break
                done,_=wait(pending,return_when=FIRST_COMPLETED)
                for future in sorted(done,key=lambda f:pending[f][0]["id"]):
                    task,stage,failed=pending.pop(future)
                    receipt=future.result()
                    path=folder/"calls"/(receipt["call_id"]+".json")
                    if path.exists():
                        raise ValueError("Receipt already exists")
                    path.parent.mkdir(exist_ok=True)
                    runner.snapshot(path,receipt)
                    calls[receipt["call_id"]]=receipt
                    runner.append(events,{"type":receipt["status"],"call_id":receipt["call_id"],"at":runner.now(),"receipt_sha256":digest(path.read_bytes())})
                    print(wire({"call":receipt["call_id"],"status":receipt["status"],"admissions":admitted}),flush=True)
                    if receipt["status"]=="unknown":
                        errors+=1
                        halt |= not recoverable(receipt) or errors>=10
                    if not halt:
                        if stage=="initial" and receipt.get("grade",{}).get("status")=="incorrect":
                            queue.appendleft((task,task["arm_order"][0],receipt["text"]))
                        elif stage in tasks.ARMS:
                            index=task["arm_order"].index(stage)+1
                            if index<len(tasks.ARMS):
                                queue.appendleft((task,task["arm_order"][index],failed))
                runner.snapshot(folder/"progress.json",{"phase":phase,"admissions":admitted,"received":sum(c["status"]=="received" for c in calls.values()),"unknown":errors,"at":runner.now()})
            runner.append(events,{"type":"phase_stopped" if halt else "phase_completed","phase":phase,"at":runner.now()})
    terminal="stopped" if halt else "completed_with_gaps" if errors else "completed"
    runner.append(events,{"type":terminal,"at":runner.now()})
    result=analysis.summarize(m,calls,runner.journal(folder))
    result["collection_wall_seconds"]=round(time.monotonic()-wall,4)
    runner.write_new(folder/"analysis.json",result)
    runner.write_new(folder/"verification.json",verify(folder))
    return result


def verify(folder):
    folder=Path(folder)
    m=runner.check_bundle(folder)
    calls,events=runner.receipts(folder),runner.journal(folder)
    admissions,completions={},{}
    active=peak=unknown=0
    halted=discovery_complete=False
    cohort={t["id"]:t for t in m["tasks"]}
    for index,e in enumerate(events):
        if e["type"]=="phase_completed" and e["phase"]=="discovery":
            if active:
                raise ValueError("Phase boundary with pending requests")
            discovery_complete=True
        if e["type"]=="admitted":
            identity=e["call_id"]
            if halted or identity in admissions:
                raise ValueError("Admission after halt or duplicate admission")
            if cohort[identity.split("--")[0]]["phase"]=="confirmation" and not discovery_complete:
                raise ValueError("Confirmation preceded completed discovery")
            admissions[identity]=(index,e)
            active+=1
            peak=max(peak,active)
            if peak>m["workers"]:
                raise ValueError("Concurrency ceiling exceeded")
        elif e["type"] in {"received","unknown"}:
            identity=e["call_id"]
            if identity not in admissions or identity in completions or active<=0:
                raise ValueError("Unmatched completion")
            completions[identity]=(index,e)
            active-=1
            if e["type"]=="unknown":
                unknown+=1
                halted |= not recoverable(calls[identity]) or unknown>=10
    if active or set(calls)!=set(admissions) or set(calls)!=set(completions) or len(admissions)>m["max_calls"]:
        raise ValueError("Receipt/admission reconciliation failure")
    complete=events and events[-1]["type"] in {"completed","completed_with_gaps"}
    if complete and halted:
        raise ValueError("Completion after global stopping condition")
    independent={}
    checked=0
    for task in m["tasks"]:
        expected,cert=tasks.independent(task["prompt"])
        if expected!=tasks.oracle(task)[0]:
            raise ValueError("Oracle mismatch")
        independent[task["id"]]={"expected":expected,**cert}
        initial=calls.get(task["id"]+"--initial")
        actual=[identity for identity in admissions if identity.startswith(task["id"]+"--")]
        stages=["initial"]+(task["arm_order"] if initial and initial.get("grade",{}).get("status")=="incorrect" else [])
        scheduled=[task["id"]+"--"+s for s in stages]
        if actual!=scheduled[:len(actual)] or (complete and actual!=scheduled):
            raise ValueError("Frozen task/arm schedule changed")
        for previous,following in zip(actual,actual[1:]):
            if completions[previous][0]>=admissions[following][0]:
                raise ValueError("Same-task requests overlapped")
        for identity in actual:
            c=calls[identity]
            stage=c["stage"]
            if c["task_id"]!=task["id"] or identity!=task["id"]+"--"+stage:
                raise ValueError("Receipt task/stage mismatch")
            request=tasks.render(task,stage,initial["text"] if stage!="initial" else None)
            if c["request"]!=request or digest(request)!=admissions[identity][1]["request_sha256"]:
                raise ValueError("Actor information boundary changed")
            if c["status"]!=completions[identity][1]["type"] or digest((folder/"calls"/(identity+".json")).read_bytes())!=completions[identity][1]["receipt_sha256"]:
                raise ValueError("Receipt integrity failed")
            if c["status"]!="received":
                continue
            try:
                value=strict_loads(c["text"])
                valid=(len(c["text"].encode("utf-8"))<=8192 and type(value) is dict and set(value)=={"answer","explanation"}
                    and all(type(v) is str for v in value.values()) and re.fullmatch(r"(?:0|[1-9][0-9]{0,29})",value["answer"]) is not None)
                correct=bool(valid and value["answer"]==expected)
            except (ValueError,KeyError,TypeError):
                valid=correct=False
            if c["grade"]!=tasks.grade(task,c["text"]) or c["grade"]["expected"]!=expected or c["grade"]["status"]!=("correct" if correct else "incorrect" if valid else "invalid"):
                raise ValueError("Independent response grade mismatch")
            if m["evidence_kind"]=="model":
                meta=c["metadata"]
                if (meta.get("requested_model"),meta.get("session_model"),meta.get("effort"))!=(m["model"],m["model"],m["effort"]):
                    raise ValueError("Model metadata mismatch")
                inv=meta["mcp_inventory"]
                if not inv.get("complete_inventory") or any(inv.get(k)!=0 for k in ("tool_count","resource_count","resource_template_count")):
                    raise ValueError("Usable tool or resource channel observed")
                items=meta.get("protocol_observation",{}).get("item_counts",{})
                if not items or set(items)-{"userMessage","reasoning","agentMessage"}:
                    raise ValueError("Unexpected observed tool item")
            checked+=1
    return {"passed":True,"verified_utc":runner.now(),"tasks_checked":len(cohort),"received_regraded":checked,
        "admissions_reconciled":len(admissions),"unknown":unknown,"peak_in_flight":peak,"new_model_calls":0,
        "scope":"Frozen source/receipt hashes, exact field interventions, independent prompt-derived grades, model metadata, phase/arm order, stopping and concurrency", "tasks":independent}

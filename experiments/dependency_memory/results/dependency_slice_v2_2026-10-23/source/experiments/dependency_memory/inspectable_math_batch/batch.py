"""Single-writer, bounded concurrent collection of a frozen paired batch."""
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from collections import deque
from pathlib import Path
import os
import time

from ..inspectable_repair import runner, client, math_audit
from ..rollback_pilot.records import digest, strict_loads, wire
from . import tasks, analysis

PROTOCOL = Path(__file__).with_name("PROTOCOL.md")


def prepare(folder,checked=None,fixture=False):
    folder = Path(folder)
    if folder.exists():
        raise ValueError("A frozen allocation needs a new directory")
    if not fixture and (not checked or checked.get("audit_passed") is not True or checked.get("model") != client.MODEL or checked.get("effort") != client.EFFORT or checked.get("model_listed") is not True):
        raise ValueError("Matching model and effort preflight required")
    cohort = tasks.generate()
    certificates = []
    for task in cohort:
        expected, certificate = math_audit.solve(task["family"],task["prompt"])
        if expected != tasks.oracle(task)[0]:
            raise ValueError("Independent prompt oracle mismatch")
        certificates.append({"task_id":task["id"],"expected":expected,**certificate})
    bindings = runner.source_bindings(PROTOCOL)
    manifest = dict(schema_version=1,suite=tasks.SUITE,id=folder.name,
        title="Math batch · 120 tasks · GPT-5.6 Luna · low"+(" · synthetic fixture" if fixture else ""),
        created_utc=runner.now(),evidence_kind="fixture" if fixture else "model",model=client.MODEL,
        effort=client.EFFORT,immutable_model_revision=None,seed=tasks.SEED,task_count=len(cohort),
        max_calls=360,workers=4,tasks=cohort,tasks_sha256=digest(wire(cohort)),source_bindings=bindings,
        preflight=checked,protocol=PROTOCOL.read_text(encoding="utf-8"),
        limitations=["Exploratory authored parameter draws after the pilot; prior results are not pooled.",
          "Repairs are conditional on valid wrong initials; related templates limit independence and generalization.",
          "The treatment removes both failed answer and explanation; full task facts survive.",
          "Provider revision, sampling seed, actual subscription debit and unknown-call usage are unavailable.",
          "Brief explanations are model outputs, not private reasoning."])
    folder.mkdir(parents=True)
    for relative in bindings:
        destination = folder/"source"/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/"manifest.json",manifest)
    runner.write_new(folder/"manifest.sha256.json",{"sha256":digest((folder/"manifest.json").read_bytes())})
    runner.write_new(folder/"pre_live_audit.json",{"passed":True,"tasks_checked":len(certificates),"real_model_calls":0,"tasks":certificates})
    runner.snapshot(folder/"run.json",runner.view(folder))
    return manifest


def receive(transport,task,stage,failed):
    text = tasks.render(task,stage,failed)
    result = dict(call_id=task["id"]+"--"+stage,task_id=task["id"],stage=stage,request=text,started_utc=runner.now())
    start = time.monotonic()
    try:
        response = transport.generate(text)
        result.update(response,status="received",grade=tasks.grade(task,response["text"]))
    except Exception as error:
        detail = {"error_type":type(error).__name__}
        if isinstance(error,client.ProtocolError):
            try:
                safe = strict_loads(str(error))
                if type(safe) is dict and set(safe) <= {"reason_code","rpc_method","rpc_numeric_code","observation"}:
                    detail.update(safe)
            except ValueError:
                pass
        result.update(status="unknown",error=detail)
    result["elapsed_seconds"] = round(time.monotonic()-start,4)
    return result


def recoverable(receipt):
    error = receipt.get("error",{})
    return (receipt["status"] == "unknown" and error.get("error_type") == "ProtocolError"
            and error.get("reason_code") == "rpc_error" and error.get("rpc_method") == "account/read"
            and error.get("rpc_numeric_code") == -32603 and error.get("observation") == {})


def run(folder,transport=None):
    folder = Path(folder)
    manifest = runner.check_bundle(folder,current=True)
    if manifest["suite"] != tasks.SUITE or manifest["workers"] != 4:
        raise ValueError("Unexpected batch allocation")
    if (folder/"run.lock").exists() or runner.journal(folder):
        raise ValueError("Allocation already started; never retry an admitted identity")
    with (folder/"run.lock").open("x",encoding="utf-8") as stream:
        stream.write(str(os.getpid()))
    transport = transport or (runner.FixtureTransport(manifest["tasks"]) if manifest["evidence_kind"] == "fixture"
                              else client.Transport(manifest["preflight"],runner.ROOT/"tmp"/"math-batch-live"))
    events = folder/"events.jsonl"
    runner.append(events,{"type":"started","at":runner.now()})
    queue = deque((t,"initial",None) for t in manifest["tasks"])
    pending, admitted, errors, halt = {},0,0,False
    with ThreadPoolExecutor(max_workers=4) as pool:
        while queue or pending:
            while queue and len(pending) < 4 and not halt:
                task,stage,failed = queue.popleft()
                if admitted >= manifest["max_calls"]:
                    raise ValueError("Allocation cap reached")
                runner.append(events,{"type":"admitted","call_id":task["id"]+"--"+stage,
                    "request_sha256":digest(tasks.render(task,stage,failed)),"at":runner.now()})
                admitted += 1
                pending[pool.submit(receive,transport,task,stage,failed)] = (task,stage,failed)
            runner.snapshot(folder/"run.json",runner.view(folder))
            if not pending:
                break
            done,_ = wait(pending,return_when=FIRST_COMPLETED)
            for future in sorted(done,key=lambda f:pending[f][0]["id"]):
                task,stage,failed = pending.pop(future)
                receipt = future.result()
                path = folder/"calls"/(receipt["call_id"]+".json")
                path.parent.mkdir(exist_ok=True)
                if path.exists():
                    raise ValueError("Receipt identity already exists")
                runner.snapshot(path,receipt)
                runner.append(events,{"type":receipt["status"],"call_id":receipt["call_id"],"at":runner.now(),"receipt_sha256":digest(path.read_bytes())})
                print(wire({"call":receipt["call_id"],"status":receipt["status"],"grade":receipt.get("grade",{}).get("status"),"admissions":admitted}),flush=True)
                if receipt["status"] == "unknown":
                    errors += 1
                    halt |= not recoverable(receipt) or errors >= 10
                if not halt:
                    if stage == "initial" and receipt.get("grade",{}).get("status") == "incorrect":
                        queue.appendleft((task,task["first_arm"],receipt["text"]))
                    elif stage == task["first_arm"]:
                        queue.appendleft((task,"remove" if stage == "keep" else "keep",failed))
    terminal = "stopped" if halt else "completed_with_gaps" if errors else "completed"
    runner.append(events,{"type":terminal,"at":runner.now()})
    runner.snapshot(folder/"run.json",runner.view(folder))
    runner.write_new(folder/"verification.json",verify(folder))
    result = analysis.summarize(manifest,runner.receipts(folder),runner.journal(folder))
    runner.write_new(folder/"analysis.json",result)
    return result


def verify(folder):
    result = runner.verify(folder)
    manifest,calls,events = runner.check_bundle(folder),runner.receipts(folder),runner.journal(folder)
    order = [e["call_id"] for e in events if e["type"] == "admitted"]
    completion = {e["call_id"]:i for i,e in enumerate(events) if e["type"] in {"received","unknown"}}
    admission = {e["call_id"]:i for i,e in enumerate(events) if e["type"] == "admitted"}
    active, peak, unknowns, halted = 0,0,0,False
    for event in events:
        if event["type"] == "admitted":
            if halted:
                raise ValueError("New admission after stopping condition")
            active += 1
            peak = max(peak,active)
            if active > manifest["workers"]:
                raise ValueError("Concurrency cap exceeded")
        elif event["type"] in {"received","unknown"}:
            active -= 1
            if event["type"] == "unknown":
                unknowns += 1
                halted |= not recoverable(calls[event["call_id"]]) or unknowns >= 10
    if events[-1]["type"] == "completed_with_gaps" and (not unknowns or halted):
        raise ValueError("Gap completion violates stopping policy")
    for task in manifest["tasks"]:
        prefix = calls.get(task["id"]+"--initial")
        arms = [task["first_arm"],"remove" if task["first_arm"] == "keep" else "keep"]
        expected = [task["id"]+"--"+s for s in ["initial"]+arms]
        actual = [i for i in order if i.startswith(task["id"]+"--")]
        if actual != expected[:len(actual)]:
            raise ValueError("Frozen arm order changed")
        if any(completion[a] >= admission[b] for a,b in zip(actual,actual[1:])):
            raise ValueError("Task requests overlap")
        if events[-1]["type"] in {"completed","completed_with_gaps"}:
            if prefix is None or (prefix.get("grade",{}).get("status") == "incorrect" and actual != expected):
                raise ValueError("Finished batch has unsent required work")
    return {**result,"frozen_arm_order_verified":True,"peak_in_flight":peak,"stop_policy_verified":True}

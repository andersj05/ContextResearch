"""Six fresh paired repairs per historical failure, with separate accounting."""
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from pathlib import Path
import os
import random

from ..inspectable_repair import runner, math_tasks, math_audit, client
from ..inspectable_math_batch import batch, analysis
from ..rollback_pilot.records import digest, wire, strict_loads

SUITE = "math-repeats-v1"
SEED = 2026101604
REPEATS = 6
PARENT = "inspectable_math_batch_2026-10-16"
PROTOCOL = Path(__file__).with_name("PROTOCOL.md")


def prepare(folder, parent, checked=None, fixture=False):
    folder, parent = Path(folder), Path(parent)
    if folder.exists():
        raise ValueError("A frozen allocation needs a new directory")
    if not fixture and (not checked or not checked.get("audit_passed") or
            checked.get("model") != client.MODEL or checked.get("effort") != client.EFFORT or
            checked.get("model_listed") is not True):
        raise ValueError("Matching model and effort preflight required")
    original = runner.check_bundle(parent)
    if original["id"] != PARENT or original["evidence_kind"] != "model":
        raise ValueError("Unexpected parent cohort")
    batch.verify(parent)
    calls = runner.receipts(parent)
    baselines, certificates = {}, []
    for task in sorted(original["tasks"], key=lambda t:t["id"]):
        initial = calls[task["id"]+"--initial"]
        if task["family"] not in {"subsets", "necklaces"} or initial["grade"]["status"] != "incorrect":
            continue
        expected, certificate = math_audit.solve(task["family"], task["prompt"])
        if expected != math_tasks.oracle(task)[0] or math_tasks.grade(task, initial["text"]) != initial["grade"]:
            raise ValueError("Historical oracle/grade mismatch")
        source = parent/"calls"/(initial["call_id"]+".json")
        baselines[task["id"]] = {"task":task, "initial":initial,
            "source_file":source.relative_to(runner.ROOT).as_posix(), "source_sha256":digest(source.read_bytes()),
            "original_repairs":{a:calls[task["id"]+"--"+a]["grade"]["correct"] for a in ("keep", "remove")}}
        certificates.append({"task_id":task["id"], "expected":expected, **certificate})
    if Counter(b["task"]["family"] for b in baselines.values()) != {"subsets":14, "necklaces":3}:
        raise ValueError("Historical eligibility changed")
    rng = random.Random(SEED)
    orders = {}
    for identity in baselines:
        orders[identity] = ["keep"]*3+["remove"]*3
        rng.shuffle(orders[identity])
    cohort = []
    for repetition in range(1, REPEATS+1):
        identities = list(baselines)
        rng.shuffle(identities)
        for identity in identities:
            task = baselines[identity]["task"]
            cohort.append({**task, "id":f"{identity}-R{repetition:02d}", "suite":SUITE,
                "original_task_id":identity, "repetition":repetition,
                "title":f"{task['title']} · Repeat {repetition}", "first_arm":orders[identity][repetition-1]})
    bindings = runner.source_bindings(PROTOCOL)
    manifest = dict(schema_version=1, suite=SUITE, id=folder.name,
        title="Math repair repeats · 17 tasks × 6 · GPT-5.6 Luna · low"+(" · fixture" if fixture else ""),
        created_utc=runner.now(), evidence_kind="fixture" if fixture else "model", model=client.MODEL,
        effort=client.EFFORT, immutable_model_revision=None, seed=SEED, task_count=len(cohort),
        unique_tasks=len(baselines), repeats=REPEATS, max_calls=2*len(cohort), workers=4,
        tasks=cohort, baselines=baselines, parent_id=original["id"],
        parent_manifest_file=(parent/"manifest.json").relative_to(runner.ROOT).as_posix(),
        parent_manifest_sha256=digest((parent/"manifest.json").read_bytes()),
        tasks_sha256=digest(wire(cohort)), source_bindings=bindings, preflight=checked,
        protocol=PROTOCOL.read_text(encoding="utf-8"), limitations=[
            "Six fresh paired repairs of each of 17 historical failures; no new initial answers.",
            "Family selection followed the original results; this is exploratory repeatability on fixed failures.",
            "Repeats share the same task and failed attempt; they are not independent new problems. No pooled p-value.",
            "Only three original rotational-coloring failures; no general family-effect or native-compaction claim.",
            "Provider revision, sampling seed and actual subscription debit are unavailable."])
    folder.mkdir(parents=True)
    for relative in bindings:
        destination = folder/"source"/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/"manifest.json", manifest)
    runner.write_new(folder/"manifest.sha256.json", {"sha256":digest((folder/"manifest.json").read_bytes())})
    runner.write_new(folder/"pre_live_audit.json", {"passed":True, "tasks_checked":17, "real_model_calls":0, "tasks":certificates})
    runner.snapshot(folder/"run.json", runner.view(folder))
    return manifest


def expanded_calls(manifest, calls):
    """Historical context for grading/replay, never persisted as new calls."""
    expanded = dict(calls)
    for task in manifest["tasks"]:
        base = manifest["baselines"][task["original_task_id"]]
        expanded[task["id"]+"--initial"] = {**base["initial"], "historical":True,
            "historical_source":base["source_file"], "usage":{}, "elapsed_seconds":0}
    return expanded


def compare(manifest, calls):
    result = analysis.comparison(manifest, calls)
    # Repeated generations are not independent task samples.
    result["exact_discordance_p"] = None
    result["interpretation"] = "Descriptive repeats of fixed historical failures; use original-task counts, not independent-pair inference."
    return result


def summarize(manifest, calls, events):
    expanded = expanded_calls(manifest, calls)
    result = runner.analyze(manifest, expanded, events)
    received = [c for c in calls.values() if c["status"] == "received"]
    result.update(unique_tasks=manifest["unique_tasks"], repeats=manifest["repeats"], initial_known=0,
        initial_correct=0, initial_invalid=0, historical_initials=manifest["unique_tasks"],
        known_calls=len(received), unknown_calls=result["admitted_calls"]-len(received),
        invalid_calls=sum(c["grade"]["status"]=="invalid" for c in received),
        elapsed_call_seconds=sum(c.get("elapsed_seconds",0) for c in calls.values()),
        usage={k:sum(c.get("usage",{}).get(k,0) for c in received)
               for k in ("input_tokens", "cached_input", "output", "reasoning")},
        comparison=compare(manifest,expanded))
    for key, values in (("family",("subsets","necklaces")), ("level",(1,2,3)),
                        ("repetition",range(1,REPEATS+1)), ("first_arm",("keep","remove")),
                        ("original_task_id",manifest["baselines"])):
        rows = {}
        for value in values:
            selected = [t for t in manifest["tasks"] if t[key] == value]
            subset = {**manifest,"tasks":selected,"task_count":len(selected)}
            row = compare(subset,expanded)
            selected_ids = {t["original_task_id"] for t in selected}
            row["unique_tasks"] = len(selected_ids)
            row["original_repairs"] = {arm:sum(manifest["baselines"][i]["original_repairs"][arm] for i in selected_ids) for arm in ("keep","remove")}
            # Received denominators include incomplete pairs, as well as complete ones.
            row["arms"] = runner.analyze(subset,expanded,[])["arms"]
            rows[str(value)] = row
        result["by_"+key] = rows
    return result


def run(folder, transport=None):
    folder = Path(folder)
    manifest = runner.check_bundle(folder, current=True)
    verify_baselines(manifest)
    if manifest["suite"] != SUITE or manifest["max_calls"] != 204 or manifest["workers"] != 4:
        raise ValueError("Unexpected repeated-repair allocation")
    if (folder/"run.lock").exists() or runner.journal(folder):
        raise ValueError("Allocation already started; never retry an admitted identity")
    with (folder/"run.lock").open("x",encoding="utf-8") as stream:
        stream.write(str(os.getpid()))
    if transport is None:
        if manifest["evidence_kind"] == "fixture":
            raise ValueError("Fixture requires an explicit synthetic transport")
        transport = client.Transport(manifest["preflight"],runner.ROOT/"tmp"/"math-repeats-live")
    events = folder/"events.jsonl"
    runner.append(events,{"type":"started","at":runner.now()})
    queue = deque((t,t["first_arm"]) for t in manifest["tasks"])
    pending, admitted, errors, halt = {},0,0,False
    with ThreadPoolExecutor(max_workers=4) as pool:
        while queue or pending:
            while queue and len(pending)<4 and not halt:
                task,stage = queue.popleft()
                failed = manifest["baselines"][task["original_task_id"]]["initial"]["text"]
                if admitted >= manifest["max_calls"]:
                    raise ValueError("Allocation cap reached")
                runner.append(events,{"type":"admitted","call_id":task["id"]+"--"+stage,
                    "request_sha256":digest(math_tasks.render(task,stage,failed)),"at":runner.now()})
                admitted += 1
                pending[pool.submit(batch.receive,transport,task,stage,failed)] = (task,stage)
            runner.snapshot(folder/"run.json",runner.view(folder))
            if not pending:
                break
            done,_ = wait(pending,return_when=FIRST_COMPLETED)
            for future in sorted(done,key=lambda f:pending[f][0]["id"]):
                task,stage = pending.pop(future)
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
                    halt |= not batch.recoverable(receipt) or errors >= 10
                if not halt and stage == task["first_arm"]:
                    queue.appendleft((task,"remove" if stage == "keep" else "keep"))
    terminal = "stopped" if halt else "completed_with_gaps" if errors else "completed"
    runner.append(events,{"type":terminal,"at":runner.now()})
    runner.snapshot(folder/"run.json",runner.view(folder))
    runner.write_new(folder/"verification.json",verify(folder))
    result = summarize(manifest,runner.receipts(folder),runner.journal(folder))
    runner.write_new(folder/"analysis.json",result)
    return result


def verify_baselines(manifest):
    if digest((runner.ROOT/manifest["parent_manifest_file"]).read_bytes()) != manifest["parent_manifest_sha256"]:
        raise ValueError("Parent manifest changed")
    for baseline in manifest["baselines"].values():
        path = runner.ROOT/baseline["source_file"]
        if digest(path.read_bytes()) != baseline["source_sha256"] or runner.read(path) != baseline["initial"]:
            raise ValueError("Historical initial changed")
        if math_tasks.grade(baseline["task"],baseline["initial"]["text"]) != baseline["initial"]["grade"]:
            raise ValueError("Historical initial grade changed")
    return True


def verify(folder):
    folder = Path(folder)
    m,calls,events = runner.check_bundle(folder),runner.receipts(folder),runner.journal(folder)
    verify_baselines(m)
    tasks = {t["id"]:t for t in m["tasks"]}
    allowed = {t["id"]+"--"+arm for t in tasks.values() for arm in ("keep","remove")}
    admitted, completed, active, peak, errors, halted = {},{},set(),0,0,False
    first_ids = []
    for index,event in enumerate(events):
        kind, identity = event["type"],event.get("call_id")
        if kind == "admitted":
            if halted or identity not in allowed or identity in admitted or len(admitted)>=m["max_calls"]:
                raise ValueError("Invalid admission or budget/stop violation")
            task_id,arm = identity.rsplit("--",1)
            task = tasks[task_id]
            if arm != task["first_arm"] and task_id+"--"+task["first_arm"] not in completed:
                raise ValueError("Arm order or overlap violation")
            if arm == task["first_arm"]:
                first_ids.append(task_id)
            admitted[identity] = event
            active.add(identity)
            peak = max(peak,len(active))
            if peak>m["workers"]:
                raise ValueError("Concurrency cap exceeded")
        elif kind in {"received","unknown"}:
            if identity not in active or identity in completed or identity not in calls:
                raise ValueError("Unmatched completion")
            active.remove(identity)
            completed[identity] = event
            receipt = calls[identity]
            if receipt["status"] != kind or digest((folder/"calls"/(identity+".json")).read_bytes()) != event["receipt_sha256"]:
                raise ValueError("Receipt integrity failed")
            if kind == "unknown":
                errors += 1
                halted |= not batch.recoverable(receipt) or errors>=10
    if active or set(calls)!=set(completed) or first_ids != list(tasks)[:len(first_ids)]:
        raise ValueError("Unsettled admissions, unmatched receipts or frozen order changed")
    for identity,receipt in calls.items():
        task = tasks[receipt["task_id"]]
        if identity != task["id"]+"--"+receipt["stage"]:
            raise ValueError("Call identity mismatch")
        failed = m["baselines"][task["original_task_id"]]["initial"]["text"]
        request = math_tasks.render(task,receipt["stage"],failed)
        if receipt["request"] != request or digest(request) != admitted[identity]["request_sha256"]:
            raise ValueError("Treatment request changed")
        if receipt["status"] == "received" and math_tasks.grade(task,receipt["text"]) != receipt["grade"]:
            raise ValueError("Regrading disagrees")
    if not events or events[-1]["type"] not in {"completed","completed_with_gaps","stopped"}:
        raise ValueError("Allocation lacks terminal disposition")
    terminal = events[-1]["type"]
    if terminal != ("stopped" if halted else "completed_with_gaps" if errors else "completed"):
        raise ValueError("Terminal status violates stop policy")
    if terminal != "stopped" and set(admitted)!=allowed:
        raise ValueError("Completed allocation has unsent work")
    return dict(passed=True,verified_utc=runner.now(),admissions_reconciled=len(admitted),
        received_regraded=sum(c["status"]=="received" for c in calls.values()),
        historical_initials_verified=len(m["baselines"]),peak_in_flight=peak,
        frozen_order_verified=True,stop_policy_verified=True,real_model_calls=0)


def audit(folder):
    """Independent prompt enumeration and parser, including safe metadata checks."""
    folder = Path(folder)
    m,calls = runner.check_bundle(folder),runner.receipts(folder)
    certificates = {}
    for identity,base in m["baselines"].items():
        answer,certificate = math_audit.solve(base["task"]["family"],base["task"]["prompt"])
        certificates[identity] = {"expected":answer,**certificate}
    task_map = {t["id"]:t for t in m["tasks"]}
    checked = 0
    for receipt in calls.values():
        if receipt["status"] != "received":
            continue
        task = task_map[receipt["task_id"]]
        expected = certificates[task["original_task_id"]]["expected"]
        import re
        try:
            parsed = strict_loads(receipt["text"])
            valid = (type(parsed) is dict and set(parsed)=={"answer","explanation"} and
                all(type(v) is str for v in parsed.values()) and len(receipt["text"].encode("utf-8"))<=8192 and
                re.fullmatch(r"(?:0|[1-9][0-9]{0,29})",parsed["answer"]) is not None)
            correct = bool(valid and parsed["answer"]==expected)
        except (ValueError,KeyError,TypeError):
            valid=correct=False
        if receipt["grade"]["status"] != ("correct" if correct else "incorrect" if valid else "invalid") or receipt["grade"]["expected"]!=expected:
            raise ValueError("Independent grade mismatch")
        meta = receipt.get("metadata",{})
        if m["evidence_kind"] == "model":
            if (meta.get("requested_model"),meta.get("session_model"),meta.get("effort")) != (client.MODEL,client.MODEL,client.EFFORT):
                raise ValueError("Model/effort metadata mismatch")
            inv = meta.get("mcp_inventory",{})
            if not inv.get("complete_inventory") or any(inv.get(k)!=0 for k in ("tool_count","resource_count","resource_template_count")):
                raise ValueError("Nonempty tool/resource inventory")
            observed = meta.get("protocol_observation",{}).get("item_counts",{})
            if not observed or set(observed)-{"userMessage","reasoning","agentMessage"}:
                raise ValueError("Unexpected observable item type")
        checked += 1
    return dict(passed=True,tasks_checked=len(certificates),received_grades_checked=checked,
        model_metadata_checked=checked if m["evidence_kind"]=="model" else 0,
        real_model_calls=0,tasks=certificates)

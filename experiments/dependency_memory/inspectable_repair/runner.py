"""Frozen allocations, durable admissions, saved responses and offline replay."""
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import sys
import time

from ..rollback_pilot.records import digest, strict_loads, wire
from . import client, tasks, math_tasks

ROOT = Path(__file__).resolve().parents[3]
PROTOCOL = Path(__file__).with_name("PROTOCOL_LUNA56.md")


def task_suite(name="repair-v1"):
    if name == "repair-v1":
        return tasks
    if name in {math_tasks.SUITE, "math-repeats-v1"}:
        return math_tasks
    if name == "math-batch-v1":
        from ..inspectable_math_batch import tasks as batch_tasks
        return batch_tasks
    raise ValueError("Unknown benchmark suite: " + str(name))


def now():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    return strict_loads(Path(path).read_text(encoding="utf-8"))


def write_new(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def snapshot(path, value):
    path = Path(path)
    temporary = path.with_suffix(".part")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def append(path, value):
    with Path(path).open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(wire(value) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def source_bindings(protocol=PROTOCOL):
    files = {Path(__file__).resolve(), protocol.resolve()}
    if protocol.name == "PROTOCOL_MATH.md":
        files.add(Path(__file__).with_name("math_audit.py").resolve())
    for name, module in list(sys.modules.items()):
        if name.startswith("experiments.dependency_memory") and getattr(module, "__file__", None):
            path = Path(module.__file__).resolve()
            if path.suffix == ".py" and path.is_relative_to(ROOT):
                files.add(path)
    return {path.relative_to(ROOT).as_posix(): digest(path.read_bytes()) for path in sorted(files)}


def prepare(folder, *, checked=None, fixture=False, seed=None, per_family=None, suite="repair-v1"):
    folder = Path(folder)
    if folder.exists():
        raise ValueError("A frozen allocation needs a new directory")
    if not fixture and (not checked or checked.get("audit_passed") is not True):
        raise ValueError("Live allocation requires preflight")
    if not fixture and (checked.get("model") != client.MODEL or checked.get("effort") != client.EFFORT or checked.get("model_listed") is not True):
        raise ValueError("Preflight must match the selected model and reasoning effort")
    engine = task_suite(suite)
    seed = seed if seed is not None else (math_tasks.SEED if suite == math_tasks.SUITE else 20261016)
    per_family = per_family if per_family is not None else (6 if suite == math_tasks.SUITE else 8)
    protocol = Path(__file__).with_name("PROTOCOL_MATH.md") if suite == math_tasks.SUITE else PROTOCOL
    cohort = engine.generate(seed, per_family)
    bindings = source_bindings(protocol)
    title = "Math & abstract reasoning" if suite == math_tasks.SUITE else "Inspectable repair"
    manifest = {"schema_version": 1, "suite": suite, "id": folder.name, "title": title + (" · GPT-5.6 Luna · low" if not fixture else " · synthetic fixture"),
                "created_utc": now(), "evidence_kind": "fixture" if fixture else "model", "model": client.MODEL,
                "effort": client.EFFORT, "immutable_model_revision": None, "seed": seed,
                "task_count": len(cohort), "max_calls": 3*len(cohort), "workers": 1, "tasks": cohort,
                "tasks_sha256": digest(wire(cohort)), "source_bindings": bindings, "preflight": checked,
                "protocol": protocol.read_text(encoding="utf-8"),
                "limitations": ["Small authored development cohort; no population-effect or equivalence claim.",
                                "Brief explanations are model outputs, not private reasoning.",
                                "Provider revision and sampling seed are unavailable; subscription dollars are unmeasured."]}
    folder.mkdir(parents=True)
    for relative in bindings:
        destination = folder / "source" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((ROOT / relative).read_bytes())
    write_new(folder / "manifest.json", manifest)
    write_new(folder / "manifest.sha256.json", {"sha256": digest((folder / "manifest.json").read_bytes())})
    snapshot(folder / "run.json", view(folder))
    return manifest


def check_bundle(folder, current=False):
    folder = Path(folder)
    manifest = read(folder / "manifest.json")
    if digest((folder / "manifest.json").read_bytes()) != read(folder / "manifest.sha256.json")["sha256"]:
        raise ValueError("Frozen manifest changed")
    if digest(wire(manifest["tasks"])) != manifest["tasks_sha256"]:
        raise ValueError("Frozen tasks changed")
    for relative, expected in manifest["source_bindings"].items():
        path = (folder / "source" / relative).resolve()
        if not path.is_relative_to((folder / "source").resolve()) or digest(path.read_bytes()) != expected:
            raise ValueError("Archived source changed")
        if current and digest((ROOT / relative).read_bytes()) != expected:
            raise ValueError("Current source differs from frozen allocation: " + relative)
    return manifest


def journal(folder):
    path = Path(folder) / "events.jsonl"
    if not path.exists():
        return []
    return [strict_loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def receipts(folder):
    return {p.stem: read(p) for p in sorted((Path(folder) / "calls").glob("*.json"))}


def analyze(manifest, calls, events):
    admitted = [e for e in events if e["type"] == "admitted"]
    initial = [calls.get(t["id"] + "--initial") for t in manifest["tasks"]]
    known_initial = [c for c in initial if c and c["status"] == "received"]
    eligible = [t for t, c in zip(manifest["tasks"], initial) if c and c.get("grade", {}).get("status") == "incorrect"]
    arms = {}
    for arm in ("keep", "remove"):
        selected = [calls.get(t["id"] + "--" + arm) for t in eligible]
        known = [c for c in selected if c and c["status"] == "received"]
        passed = sum(c["grade"]["correct"] for c in known)
        arms[arm] = {"correct": passed, "known": len(known), "missing": len(eligible)-len(known),
                     "success_fraction": passed/len(known) if known else None}
    paired = {"keep_wins": 0, "remove_wins": 0, "both_correct": 0, "both_wrong": 0, "incomplete": 0}
    lower = upper = 0
    for task in eligible:
        pair = [calls.get(task["id"] + "--" + arm) for arm in ("keep", "remove")]
        values = [int(c["grade"]["correct"]) if c and c["status"] == "received" else None for c in pair]
        lo = (values[1] if values[1] is not None else 0) - (values[0] if values[0] is not None else 1)
        hi = (values[1] if values[1] is not None else 1) - (values[0] if values[0] is not None else 0)
        lower += lo
        upper += hi
        key = "incomplete" if None in values else "both_correct" if values == [1, 1] else "both_wrong" if values == [0, 0] else "keep_wins" if values == [1, 0] else "remove_wins"
        paired[key] += 1
    known = [c for c in calls.values() if c["status"] == "received"]
    usage = {key: sum(c.get("usage", {}).get(key, 0) for c in known) for key in ("input_tokens", "cached_input", "output", "reasoning")}
    return {"tasks": manifest["task_count"], "initial_correct": sum(c["grade"]["correct"] for c in known_initial),
            "initial_known": len(known_initial), "initial_invalid": sum(c["grade"]["status"] == "invalid" for c in known_initial),
            "eligible": len(eligible), "admitted_calls": len(admitted), "known_calls": len(known),
            "unknown_calls": len(admitted)-len(known), "arms": arms, "paired": paired,
            "remove_minus_keep_bounds": [lower/len(eligible), upper/len(eligible)] if eligible else None,
            "usage": usage, "elapsed_call_seconds": sum(c.get("elapsed_seconds", 0) for c in calls.values())}


def view(folder):
    folder = Path(folder)
    manifest, calls, events = read(folder / "manifest.json"), receipts(folder), journal(folder)
    repeated = manifest.get("suite") == "math-repeats-v1"
    display_calls = calls
    if repeated:
        from ..inspectable_math_repeats import repeat
        display_calls = repeat.expanded_calls(manifest, calls)
    engine = task_suite(manifest.get("suite", "repair-v1"))
    status = "prepared"
    for event in events:
        if event["type"] == "started":
            status = "running"
        if event["type"] in {"completed", "stopped", "completed_with_gaps"}:
            status = event["type"]
    admitted_ids = {e["call_id"] for e in events if e["type"] == "admitted"}
    rows = []
    for task in manifest["tasks"]:
        steps = {}
        for stage in ("initial", "keep", "remove"):
            identity = task["id"] + "--" + stage
            steps[stage] = display_calls.get(identity) or {"status": "pending" if identity in admitted_ids else "not_run"}
        expected, checks = engine.oracle(task)
        rows.append({**task, "expected": expected, "checks": checks, "steps": steps})
    # Only safe client metadata is exposed to the browser, never account details.
    preflight = manifest.get("preflight") or {}
    summary = repeat.summarize(manifest,calls,events) if repeated else analyze(manifest,calls,events)
    if manifest.get("suite") == "math-batch-v1":
        from ..inspectable_math_batch.analysis import comparison
        summary["comparison"] = comparison(manifest,calls)
    return {**{key: manifest[key] for key in ("id", "title", "created_utc", "evidence_kind", "model", "effort", "seed", "max_calls", "limitations", "protocol")},
            "suite": manifest.get("suite", "repair-v1"), "status": status, "tasks": rows, "analysis": summary,
            "client": {k: preflight.get(k) for k in ("client_version", "executable_sha256", "model_listed", "audit_passed")},
            "source_sha256": digest(wire(manifest["source_bindings"])), "events": events}


class FixtureTransport:
    """A deliberately scripted mixture for testing replay, never model evidence."""
    def __init__(self, cohort):
        self.cohort = {t["prompt"]: t for t in cohort}

    def generate(self, text):
        payload = strict_loads(text)
        task = self.cohort[payload["task"]]
        repair = "feedback" in payload
        is_keep = payload.get("failed_attempt") is not None
        if task.get("suite") in {math_tasks.SUITE,"math-batch-v1"}:
            answer = math_tasks.fixture_answer(task, repair, is_keep)
            return {"text": wire({"answer": answer, "explanation": "Scripted math software fixture; not a model response."}),
                    "usage": {"input_tokens": 0, "cached_input": 0, "output": 0, "reasoning": 0}, "metadata": {"synthetic": True}}
        expected, _ = tasks.oracle(task)
        # Synthetic contrast exercises wins in both directions, ties and errors.
        correct = repair and (task["family"] == "dependencies" or (task["family"] == "ledger") == is_keep)
        wrong = {"ledger": str(int(expected)+1) if task["family"] == "ledger" else "0",
                 "schedule": "A" if expected != "A" else "B", "dependencies": "A1,B1,C1" if expected != "A1,B1,C1" else "A2,B1,C1"}[task["family"]]
        answer = expected if correct else wrong
        return {"text": wire({"answer": answer, "explanation": "Scripted software fixture; this was not generated by a model."}),
                "usage": {"input_tokens": 0, "cached_input": 0, "output": 0, "reasoning": 0}, "metadata": {"synthetic": True}}


def run(folder, transport=None):
    folder = Path(folder)
    manifest = check_bundle(folder, current=True)
    engine = task_suite(manifest.get("suite", "repair-v1"))
    if (folder / "run.lock").exists() or journal(folder):
        raise ValueError("Allocation already started; recorded replay only. Never retry an admitted identity.")
    with (folder / "run.lock").open("x", encoding="utf-8") as lock:
        lock.write(str(os.getpid()))
    transport = transport or (FixtureTransport(manifest["tasks"]) if manifest["evidence_kind"] == "fixture"
                              else client.Transport(manifest["preflight"], ROOT / "tmp" / "inspectable-live"))
    events_path = folder / "events.jsonl"
    append(events_path, {"type": "started", "at": now()})
    admitted = 0

    def call(task, stage, failed_text=None):
        nonlocal admitted
        identity, text = task["id"] + "--" + stage, engine.render(task, stage, failed_text)
        if admitted >= manifest["max_calls"]:
            raise ValueError("Allocation cap reached")
        append(events_path, {"type": "admitted", "call_id": identity, "request_sha256": digest(text), "at": now()})
        admitted += 1
        snapshot(folder / "run.json", view(folder))
        start = time.monotonic()
        result = {"call_id": identity, "task_id": task["id"], "stage": stage, "request": text, "started_utc": now()}
        try:
            response = transport.generate(text)
            result.update(response, status="received", grade=engine.grade(task, response["text"]))
        except Exception as error:
            # Error messages from transports are never copied into public logs.
            # The protocol wrapper emits allowlisted metadata only.
            detail = {"error_type": type(error).__name__}
            if isinstance(error, client.ProtocolError):
                try:
                    safe = strict_loads(str(error))
                    if type(safe) is dict and set(safe) <= {"reason_code", "rpc_method", "rpc_numeric_code", "observation"}:
                        detail.update(safe)
                except ValueError:
                    pass
            result.update(status="unknown", error=detail)
        result["elapsed_seconds"] = round(time.monotonic()-start, 4)
        write_new(folder / "calls" / (identity + ".json"), result)
        append(events_path, {"type": result["status"], "call_id": identity, "at": now(),
                             "receipt_sha256": digest((folder / "calls" / (identity + ".json")).read_bytes())})
        snapshot(folder / "run.json", view(folder))
        print(wire({"call": identity, "status": result["status"], "grade": result.get("grade", {}).get("status")}), flush=True)
        if result["status"] == "unknown":
            raise RuntimeError("Transport stopped; admission retained as unknown")
        return result

    try:
        for index, task in enumerate(manifest["tasks"]):
            initial = call(task, "initial")
            if initial["grade"]["status"] == "incorrect":
                for stage in (("keep", "remove") if index % 2 == 0 else ("remove", "keep")):
                    call(task, stage, initial["text"])
        append(events_path, {"type": "completed", "at": now()})
    except Exception as error:
        append(events_path, {"type": "stopped", "at": now(), "reason": type(error).__name__})
        snapshot(folder / "run.json", view(folder))
        raise
    result = view(folder)
    snapshot(folder / "run.json", result)
    write_new(folder / "verification.json", verify(folder))
    return result["analysis"]


def verify(folder):
    folder = Path(folder)
    manifest = check_bundle(folder)
    engine = task_suite(manifest.get("suite", "repair-v1"))
    calls, events = receipts(folder), journal(folder)
    admissions, completions = {}, {}
    for event in events:
        if event["type"] == "admitted":
            if event["call_id"] in admissions:
                raise ValueError("Duplicate admission")
            admissions[event["call_id"]] = event
        elif event["type"] in {"received", "unknown"}:
            if event["call_id"] not in admissions or event["call_id"] in completions:
                raise ValueError("Unmatched or duplicate completion")
            completions[event["call_id"]] = event
    if len(admissions) > manifest["max_calls"] or set(calls) != set(completions):
        raise ValueError("Budget or receipt reconciliation failed")
    if set(admissions) != set(completions):
        raise ValueError("Unsettled admissions remain unknown; run is interrupted")
    cohort = {t["id"]: t for t in manifest["tasks"]}
    for identity, receipt in calls.items():
        task = cohort[receipt["task_id"]]
        if identity != task["id"] + "--" + receipt["stage"]:
            raise ValueError("Call identity mismatch")
        prefix = calls.get(task["id"] + "--initial")
        if receipt["stage"] != "initial" and (not prefix or prefix.get("grade", {}).get("status") != "incorrect"):
            raise ValueError("Ineligible repair")
        expected_request = engine.render(task, receipt["stage"], prefix["text"] if receipt["stage"] != "initial" else None)
        if receipt["request"] != expected_request or digest(expected_request) != admissions[identity]["request_sha256"]:
            raise ValueError("Actor request differs from frozen treatment")
        if receipt["status"] != completions[identity]["type"] or digest((folder / "calls" / (identity + ".json")).read_bytes()) != completions[identity]["receipt_sha256"]:
            raise ValueError("Receipt integrity failed")
        if receipt["status"] == "received" and engine.grade(task, receipt["text"]) != receipt["grade"]:
            raise ValueError("Independent regrading disagrees")
    if events and events[-1]["type"] == "completed":
        for task in cohort.values():
            prefix = calls.get(task["id"] + "--initial")
            if not prefix or prefix["status"] != "received":
                raise ValueError("Completed allocation has an unfinished task")
            if prefix["grade"]["status"] == "incorrect" and any(task["id"]+"--"+arm not in calls for arm in ("keep", "remove")):
                raise ValueError("Completed allocation has an unfinished repair")
    return {"passed": True, "verified_utc": now(), "received_regraded": sum(c["status"] == "received" for c in calls.values()),
            "admissions_reconciled": len(admissions), "real_model_calls": 0, "scope": "saved source hashes, exact requests, receipt integrity and independent regrading"}

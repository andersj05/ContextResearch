"""Freeze one continuation containing only never-admitted math tasks."""
from pathlib import Path
import argparse
import json

from . import client, runner, math_tasks, math_audit
from ..rollback_pilot.records import digest, wire

PROTOCOL = Path(__file__).with_name("PROTOCOL_MATH_CONTINUATION.md")


def prepare(folder, parent, checked=None):
    folder, parent = Path(folder), Path(parent)
    if folder.exists():
        raise ValueError("A continuation needs a new directory")
    original = runner.check_bundle(parent, current=True)
    runner.verify(parent)
    calls, events = runner.receipts(parent), runner.journal(parent)
    if original.get("suite") != math_tasks.SUITE or original.get("parent") or original["task_count"] != 24:
        raise ValueError("Only one continuation of the original 24-task math cohort is allowed")
    if not events or events[-1]["type"] != "stopped":
        raise ValueError("Parent must be stopped")
    unknown = [c for c in calls.values() if c["status"] == "unknown"]
    if (len(unknown) != 1 or unknown[0]["stage"] != "initial"
            or unknown[0].get("error", {}).get("reason_code") != "rpc_error"
            or unknown[0]["error"].get("rpc_method") != "account/read"):
        raise ValueError("Continuation is limited to the documented initial account-read interruption")
    for task in original["tasks"]:
        initial = calls.get(task["id"]+"--initial")
        if initial and initial.get("grade", {}).get("status") == "incorrect":
            if any(calls.get(task["id"]+"--"+arm, {}).get("status") != "received" for arm in ("keep", "remove")):
                raise ValueError("Do not omit unfinished eligible repairs")
    fixture = original["evidence_kind"] == "fixture"
    if not fixture and (not checked or checked.get("audit_passed") is not True
                        or checked.get("model_listed") is not True or checked.get("model") != client.MODEL
                        or checked.get("effort") != client.EFFORT):
        raise ValueError("A fresh matching preflight is required")
    touched = {c["task_id"] for c in calls.values()}
    cohort = [t for t in original["tasks"] if t["id"] not in touched]
    if not cohort:
        raise ValueError("No never-admitted tasks remain")
    admissions = sum(e["type"] == "admitted" for e in events)
    if admissions+3*len(cohort) > original["max_calls"]:
        raise ValueError("Cumulative admission cap would be exceeded")
    # Bind the untouched parent evidence as well as this phase's source code.
    # These exact files are archived and checked by the ordinary runner.
    bindings = runner.source_bindings(PROTOCOL)
    extra = [Path(__file__).resolve(), Path(__file__).with_name("PROTOCOL_MATH.md").resolve(),
             parent/"manifest.json", parent/"manifest.sha256.json", parent/"events.jsonl", *sorted((parent/"calls").glob("*.json"))]
    for path in extra:
        path = path.resolve()
        bindings[path.relative_to(runner.ROOT).as_posix()] = digest(path.read_bytes())
    manifest = {**original, "id": folder.name, "created_utc": runner.now(),
                "title": "Math ladder · continuation · GPT-5.6 Luna low" if not fixture else "Math continuation · synthetic fixture",
                "tasks": cohort, "task_count": len(cohort), "tasks_sha256": digest(wire(cohort)), "max_calls": 3*len(cohort),
                "source_bindings": bindings, "preflight": checked, "protocol": PROTOCOL.read_text(encoding="utf-8"),
                "parent": {"id": original["id"], "manifest_sha256": digest((parent/"manifest.json").read_bytes()),
                           "admissions": admissions, "original_task_count": original["task_count"],
                           "cumulative_cap": original["max_calls"], "excluded_task_ids": sorted(touched)},
                "limitations": [f"Continuation: {len(cohort)} of the original 24 tasks. Earlier received and interrupted admissions remain in the separate parent phase.",
                                "This amendment follows an account-read interruption and three inspected model replies; task bytes and grading are unchanged.",
                                *original["limitations"]]}
    folder.mkdir(parents=True)
    for relative in bindings:
        destination = folder/"source"/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((runner.ROOT/relative).read_bytes())
    runner.write_new(folder/"manifest.json",manifest)
    runner.write_new(folder/"manifest.sha256.json",{"sha256":digest((folder/"manifest.json").read_bytes())})
    runner.snapshot(folder/"run.json",runner.view(folder))
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--preflight",type=Path,required=True)
    args = parser.parse_args()
    result = prepare(args.output,args.parent,runner.read(args.preflight))
    print(json.dumps({"id":result["id"],"tasks":result["task_count"],"max_calls":result["max_calls"],"parent_admissions":result["parent"]["admissions"]}))

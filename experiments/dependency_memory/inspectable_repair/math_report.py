"""Combine disjoint math phases after collection without dropping missing tasks."""
from pathlib import Path
import argparse
import json

from . import runner, math_tasks
from ..rollback_pilot.records import digest


def summarize(parent, continuation):
    parent, continuation = Path(parent), Path(continuation)
    original, child = [runner.check_bundle(p) for p in (parent,continuation)]
    verification = [runner.verify(p) for p in (parent,continuation)]
    if child.get("parent",{}).get("id") != original["id"]:
        raise ValueError("Continuation belongs to a different parent")
    if child["parent"]["manifest_sha256"] != digest((parent/"manifest.json").read_bytes()):
        raise ValueError("Parent binding changed")
    phases = [runner.receipts(p) for p in (parent,continuation)]
    if set(phases[0]) & set(phases[1]):
        raise ValueError("Repeated admission identity across phases")
    used_tasks = {c["task_id"] for c in phases[0].values()}
    remaining = [t for t in original["tasks"] if t["id"] not in used_tasks]
    if child["tasks"] != remaining:
        raise ValueError("Continuation changed or selected task content")
    calls = {**phases[0],**phases[1]}
    events = runner.journal(parent)+runner.journal(continuation)
    analysis = runner.analyze(original,calls,events)
    if analysis["admitted_calls"] > original["max_calls"]:
        raise ValueError("Cumulative budget exceeded")
    rows = []
    for task in original["tasks"]:
        initial = calls.get(task["id"]+"--initial")
        rows.append({"task_id":task["id"],"family":task["family"],"level":task["level"],"difficulty":task["difficulty"],
                     "initial_status":initial.get("grade",{}).get("status",initial["status"]) if initial else "not_run",
                     "initial_answer":initial.get("grade",{}).get("answer") if initial else None,
                     "expected":math_tasks.oracle(task)[0],
                     "keep":calls.get(task["id"]+"--keep",{}).get("grade",{}).get("status","not_run"),
                     "remove":calls.get(task["id"]+"--remove",{}).get("grade",{}).get("status","not_run")})
    def cell(selected):
        known = [r for r in selected if r["initial_status"] in {"correct","incorrect","invalid"}]
        return {"planned":len(selected),"known":len(known),"correct":sum(r["initial_status"] == "correct" for r in known)}
    breakdown = {f:{**{str(l):cell([r for r in rows if r["family"] == f and r["level"] == l]) for l in (1,2,3)},
                    "total":cell([r for r in rows if r["family"] == f])} for f in math_tasks.FAMILIES}
    levels = {str(l):cell([r for r in rows if r["level"] == l]) for l in (1,2,3)}
    repeated = {}
    for arm in ("keep","remove"):
        eligible = [t for t in original["tasks"] if calls.get(t["id"]+"--initial",{}).get("grade",{}).get("status") == "incorrect"]
        valid = [t for t in eligible if calls.get(t["id"]+"--"+arm,{}).get("grade",{}).get("answer") is not None]
        repeated[arm] = {"same_answer":sum(calls[t["id"]+"--initial"]["grade"]["answer"] == calls[t["id"]+"--"+arm]["grade"]["answer"] for t in valid), "valid_corrections":len(valid)}
    missing = original["task_count"]-analysis["initial_known"]
    return {"passed":True,"generated_utc":runner.now(),"analysis_source_sha256":digest(Path(__file__).read_bytes()),
            "phases":[original["id"],child["id"]],"verification":verification,"real_model_calls":0,
            "analysis":analysis,"initial_accuracy_completion_bounds":[analysis["initial_correct"]/original["task_count"],(analysis["initial_correct"]+missing)/original["task_count"]],
            "by_family_level":breakdown,"by_level":levels,"repeated_wrong_answers":repeated,"tasks":rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--continuation",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=summarize(args.parent,args.continuation)
    runner.write_new(args.output,result)
    print(json.dumps({k:v for k,v in result.items() if k not in {"tasks","by_family_level","verification"}},indent=2))

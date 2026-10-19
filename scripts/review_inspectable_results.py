"""Recheck and export saved inspectable results; the export makes zero model calls."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from html import escape
from itertools import combinations, combinations_with_replacement
import json
from pathlib import Path

from experiments.dependency_memory.inspectable_repair import audit_run, math_audit, runner
from experiments.dependency_memory.inspectable_math_batch import batch
from experiments.dependency_memory.inspectable_math_repeats import repeat
from experiments.dependency_memory.rollback_pilot.records import strict_loads


RUN_IDS = (
    "inspectable_gpt55_2026-10-16",
    "inspectable_luna56_low_2026-10-16",
    "inspectable_math_v1_2026-10-16",
    "inspectable_math_v1_continuation_2026-10-16",
    "inspectable_math_batch_2026-10-16",
    "inspectable_math_repeats_2026-10-16",
)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def historical_multiset_check(root):
    """A new offline count of a previously selected case; no new model outcome."""
    original = runner.read(root / RUN_IDS[4] / "calls/subsets-L1-01--initial.json")
    task = runner.read(root / RUN_IDS[4] / "manifest.json")
    d = next(t["data"] for t in task["tasks"] if t["id"] == "subsets-L1-01")
    n,k,m,r = (d[key] for key in ("n","k","modulus","residue"))
    direct = sum(all(b-a>1 for a,b in zip(s,s[1:])) and sum(s)%m==r for s in combinations(range(1,n+1),k))
    offset = k*(k-1)//2
    strict = sum((sum(s)+offset)%m==r for s in combinations(range(1,n-k+2),k))
    weak = sum((sum(s)+offset)%m==r for s in combinations_with_replacement(range(1,n-k+2),k))
    assert direct==strict==int(original["grade"]["expected"])
    observed = {arm:[strict_loads(runner.read(root / RUN_IDS[5] / f"calls/subsets-L1-01-R{i:02d}--{arm}.json")["text"])["answer"] for i in range(1,7)] for arm in ("keep","remove")}
    return {"scope":"Post hoc offline mathematical check of the historical selected example, not additional model observations or a causal-mechanism proof.",
            "correct_original_count":direct,"strict_compressed_subset_count":strict,"incorrect_weak_multiset_count":weak,
            "initial_answer":strict_loads(original["text"])["answer"],"saved_repeat_answers":observed,"new_model_calls":0}


def collect(include_explanation=False):
    root = runner.ROOT / "experiments/dependency_memory/results"
    runs = []
    identities = set()
    selected_ids = (("explanation_ablation_continuation_2026-10-19",) if include_explanation else ()) + RUN_IDS
    for identity in selected_ids:
        folder = root / identity
        manifest = runner.check_bundle(folder)
        if manifest["evidence_kind"] != "model":
            raise ValueError("Synthetic evidence must not enter this model review")
        suite = manifest.get("suite", "repair-v1")
        ablation = suite == "math-explanation-v1"
        if ablation:
            from experiments.dependency_memory.inspectable_explanation import continuation
            verification = continuation.verify(folder)
            independent = {"passed": True, "scope": "Independent oracle, response parser and grade checks are included in the study verification."}
        else:
            verifier = repeat.verify if suite == "math-repeats-v1" else batch.verify if suite == "math-batch-v1" else runner.verify
            auditor = repeat.audit if suite == "math-repeats-v1" else math_audit.audit if suite.startswith("math-") else audit_run.audit
            verification, independent = verifier(folder), auditor(folder)
        calls = runner.receipts(folder)
        receipt_paths = {name: folder / "calls" / (name + ".json") for name in calls}
        events = runner.journal(folder)
        if ablation:
            previous = continuation.parent_calls(manifest)
            if set(previous) & set(calls):
                raise ValueError("Repeated original/continuation admission")
            parent = runner.ROOT / manifest["parent_directory"]
            receipt_paths.update({name: parent / "calls" / (name + ".json") for name in previous})
            calls = {**previous, **calls}
            events = runner.journal(parent) + events
        admitted = [event["call_id"] for event in events if event["type"] == "admitted"]
        physical = Counter(call["status"] for call in calls.values())
        if len(admitted) != len(calls) or set(admitted) != set(calls):
            raise ValueError("Physical receipt/admission mismatch")
        for call_id in calls:
            key = (identity, call_id)
            if key in identities:
                raise ValueError("Duplicate phase/call identity")
            identities.add(key)
        view = None if ablation else runner.view(folder)
        analysis = runner.read(folder / "analysis.json") if ablation else view["analysis"]
        if (analysis["known_calls"], analysis["unknown_calls"]) != (physical["received"], physical["unknown"]):
            raise ValueError("Summary counted historical context or lost a physical call")
        relative = folder.relative_to(runner.ROOT).as_posix()
        runs.append({
            "id": identity, "model": manifest["model"], "effort": manifest["effort"],
            "suite": suite, "status": events[-1]["type"] if ablation else view["status"], "source_directory": relative,
            "manifest_sha256": sha256(folder / "manifest.json"),
            "events_sha256": sha256(folder / "events.jsonl"),
            "receipt_sha256": {name: sha256(receipt_paths[name]) for name in calls},
            "receipt_sources": {name: path.relative_to(runner.ROOT).as_posix() for name,path in receipt_paths.items()},
            "parent_bindings": manifest.get("parent_bindings", {}),
            "verification": verification, "independent_audit": independent,
            "analysis": analysis, "tasks": manifest["tasks"], "calls": calls,
            "historical_context": manifest.get("baselines", {}),
            "limitations": manifest["limitations"],
        })
    totals = Counter(call["status"] for run in runs for call in run["calls"].values())
    return {
        "reviewed_utc": runner.now(), "new_model_calls": 0,
        "scope": "Saved October 16 inspectable phases, plus the completed amended October 19 explanation study when selected. The original and its administrative continuation form one evidence group with disjoint physical calls. No synthetic fixtures. Counts are physical admissions, not independent trials; effects are never pooled across studies or analysis phases.",
        "script_sha256": sha256(Path(__file__)), "phase_count": len(runs),
        "admissions": sum(len(run["calls"]) for run in runs),
        "received": totals["received"], "unknown": totals["unknown"], "runs": runs,
        "historical_multiset_check": historical_multiset_check(root),
    }


def render_html(data):
    parts = ["<!doctype html><html lang='en'><meta charset='utf-8'>",
             "<meta name='viewport' content='width=device-width,initial-scale=1'>",
             "<title>Inspectable test results — October 19 review</title>",
             "<style>body{font:16px/1.55 system-ui;max-width:1100px;margin:36px auto;padding:0 22px;color:#172530;background:#fafbf9}h1,h2{line-height:1.2}table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid #ccd4d8;padding:9px;text-align:left}details{border:1px solid #ccd4d8;padding:10px;margin:9px 0}summary{cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f3f2;padding:12px}small{color:#4d5961}a{color:#165d8c}</style>",
             "<h1>All saved inspectable test results</h1>",
             f"<p>October 19, 2026 review: <b>{data['received']} received replies</b>, {data['unknown']} preserved unknowns, {data['phase_count']} evidence groups. Export and replay make zero model calls.</p>",
             "<p id='interpretation'>The GPT-5.5 phase has no usable response. The later studies use GPT-5.6 Luna low. Historical repeated initials are excluded from call counts. Each study and discovery/confirmation phase retains its own cohort and interpretation; effect estimates are not pooled. Corrections are conditional on valid wrong initial answers. Other corrections are not run. These tests do not establish native-compaction gains, an internal reasoning mechanism or broad task generalization.</p>",
             "<p><a href='all_results.json'>Complete JSON export</a> · <a href='#interpretation'>Reading these results</a></p>",
             "<table><thead><tr><th>Phase</th><th>Model</th><th>Replies / unknowns</th><th>Initial correct</th><th>Full attempt</th><th>Answer only</th><th>Explanation only</th><th>Remove</th></tr></thead><tbody>"]
    for run in data["runs"]:
        a = run["analysis"]
        if run["suite"] == "math-explanation-v1":
            for phase,p in a["phases"].items():
                identities = {t["id"] for t in run["tasks"] if t["phase"] == phase}
                selected = [c for c in run["calls"].values() if c["task_id"] in identities]
                counts = Counter(c["status"] for c in selected)
                fractions = "".join(f"<td>{p['arms'][arm]['correct']}/{p['arms'][arm]['received']}</td>" for arm in ("keep","answer_only","explanation_only","remove"))
                parts.append(f"<tr><td><a href='#{escape(run['id'])}'>{escape(phase)} · October 19</a></td><td>{escape(run['model'])} low</td><td>{counts['received']} / {counts['unknown']}</td><td>{p['initial_correct']}/{p['initial_known']}</td>{fractions}</tr>")
            continue
        arms = a["arms"]
        initial = f"{a['initial_correct']}/{a['initial_known']}" if a["initial_known"] else "Unavailable / no new initials"
        fractions = [f"{arms[arm]['correct']}/{arms[arm]['known']}" for arm in ("keep","remove")]
        parts.append(f"<tr><td><a href='#{escape(run['id'])}'>{escape(run['id'])}</a></td><td>{escape(run['model'])} {escape(run['effort'])}</td><td>{a['known_calls']} / {a['unknown_calls']}</td><td>{initial}</td><td>{fractions[0]}</td><td>—</td><td>—</td><td>{fractions[1]}</td></tr>")
    parts.append("</tbody></table><p>Fractions use received denominators. A 0/0 entry is unassessable. Repeated repairs share original tasks; no pooled effect estimate is implied.</p>")
    witness=data["historical_multiset_check"]
    parts.append(f"<h2>Historical motivation: repairing the wrong mathematical object</h2><p>For the previously selected task, the original question has {witness['correct_original_count']} solutions. A correct change of coordinates still counts strictly increasing subsets. Allowing equal transformed coordinates instead counts {witness['incorrect_weak_multiset_count']} multisets. The original answer was {escape(witness['initial_answer'])}; five of six kept repairs returned the exact count for the wrong multiset problem. This is an offline mathematical check of earlier model observations, separate from the fresh study and from a proof of internal mechanism.</p>")
    for run in data["runs"]:
        parts.append(f"<h2 id='{escape(run['id'])}'>{escape(run['id'])}</h2><p>Saved status: {escape(run['status'])}. Receipt integrity and independent prompt-derived grading pass.</p>")
        stages = ("initial","keep","answer_only","explanation_only","remove") if run["suite"] == "math-explanation-v1" else ("initial","keep","remove")
        if run["suite"] == "math-explanation-v1":
            parts.append("<p>The original phase stopped on a Windows progress-file replacement error. Its 174 replies and seven unknowns are preserved. A separately committed administrative continuation sent only never-admitted work, with the original tasks, analysis and cumulative cap. Two missing initials have unknown eligibility. This is an amended study, not uninterrupted confirmation.</p><p>The primary contrast is answer-only minus full retention. A candidate effect needs the frozen effect, sample, conservative Holm-adjusted p, missing-score bounds and discovery-direction criteria. Explanation-only may contain a numeric answer within its text. This is one authored template, not native compaction or private reasoning.</p>")
            for phase,p in run["analysis"]["phases"].items():
                parts.append(f"<h3>{escape(phase.title())}: all prespecified contrasts</h3><table><tr><th>Contrast</th><th>Complete pairs</th><th>Difference</th><th>Missing-score bounds</th><th>Conservative Holm p</th><th>Candidate criterion</th></tr>")
                for c in p["contrasts"]:
                    effect = f"{100*c['effect']:+.2f} pp" if c['effect'] is not None else "Unavailable"
                    bounds = " to ".join(f"{100*x:+.2f}" for x in c['completion_bounds']) + " pp" if c['completion_bounds'] else "Unavailable"
                    gate = "Pass" if c.get('candidate_confirmed') else "Fail" if phase=='confirmation' else "Discovery only"
                    parts.append(f"<tr><td>{escape(c['a'])} minus {escape(c['b'])}</td><td>{c['complete_pairs']}</td><td>{effect}</td><td>{bounds}</td><td>{c['holm_conservative_p']:.6g}</td><td>{gate}</td></tr>")
                parts.append("</table><p><small>Completion bounds are conditional on known eligible initial failures and are not confidence intervals. A failed criterion does not establish equivalence.</small></p>")
        for task in run["tasks"]:
            calls = [run["calls"].get(task["id"] + "--" + stage) for stage in stages]
            label = " · ".join(f"{stage}: {call.get('grade', {}).get('status', call['status']) if call else 'not run'}" for stage, call in zip(stages, calls))
            parts.append(f"<details><summary>{escape(task['id'])} — {escape(label)}</summary><h3>Complete task</h3><pre>{escape(task['prompt'])}</pre>")
            historical = run["historical_context"].get(task.get("original_task_id"))
            if historical:
                parts.append("<h3>Historical original failure — excluded from new-call accounting</h3><pre>" + escape(historical["initial"]["text"]) + "</pre>")
            for stage, call in zip(stages, calls):
                if not call:
                    continue
                parts.append(f"<h3>{stage}: {escape(call['status'])}</h3><pre>{escape(call.get('text', json.dumps(call.get('error', call.get('reason', {})), indent=2)))}</pre>")
                parts.append("<details><summary>Exact actor request, grade and metadata</summary><pre>" + escape(json.dumps(call, indent=2, ensure_ascii=False)) + "</pre></details>")
            parts.append("</details>")
    parts.append("</html>")
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--include-explanation", action="store_true", help="Include the completed October 19 four-arm allocation")
    args = parser.parse_args()
    data = collect(args.include_explanation)
    runner.write_new(args.output / "all_results.json", data)
    with (args.output / "all_results.html").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(render_html(data))
    summary = {key: data[key] for key in ("reviewed_utc", "new_model_calls", "phase_count", "admissions", "received", "unknown", "script_sha256")}
    runner.write_new(args.output / "audit.json", {"passed": True, **summary})
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

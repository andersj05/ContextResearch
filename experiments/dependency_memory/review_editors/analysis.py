"""Verify independent replays, join real receipts to patch grades and summarize the planned contrasts."""
import argparse
from collections import Counter
import gzip
import json
from math import comb
from statistics import median

from ..issue_checks.fetch import RESULT as PREVIOUS
from ..issue_checks.replay import load_record
from ..repair_check_pilot.intake import read, sha
from .design import ARMS, CUTOFF, FINAL, OUT, PACKAGE, SOURCE_SHA, START, apply_answer, method_lines, render, schedule, write_json
from .grade import HEAD_SOURCE, verdict
from .live import CALIBRATION, CLIENT, FIELDS, valid_usage


def contrast(rows, left, right, endpoint):
    values = {(r["block"], r["arm"]): r[endpoint] for r in rows}
    pairs = [(values[b, left], values[b, right]) for b in range(1, 9)]
    wins = pairs.count((True, False))
    losses = pairs.count((False, True))
    n = wins + losses
    return dict(left=left, right=right, endpoint=endpoint, wins=wins, losses=losses, ties=8-n,
                difference=(wins-losses)/8,
                one_sided_sign_p=sum(comb(n, j) for j in range(wins, n+1))/2**n if n else 1.0)


def analyze():
    manifest, public = read(OUT / "freeze.json"), read(OUT / "public.json")
    previous = read(PREVIOUS / "review-sources.json")
    eligible = {m["id"]: m for m in previous["messages"] if m["created"] <= CUTOFF}
    supplied = public["messages"]
    if ({m["id"] for m in supplied} != set(eligible) or len(supplied) != len(eligible)
            or supplied[-1]["id"] != FINAL or supplied[-1]["updated"] != CUTOFF
            or max((c["date"], c["sha"]) for c in previous["commits"] if c["date"] <= CUTOFF)[1] != START):
        raise ValueError("review cutoff disagrees with the historical PR")
    for m in supplied:
        source = eligible[m["id"]]
        if (sha(m["body"].encode()) != source["body_sha256"] or m["published"] > CUTOFF or
                any(m[k] != source[k] for k in ("author", "created", "updated", "url", "kind"))):
            raise ValueError("comment provenance mismatch")
    base = gzip.decompress((OUT / "source/planarity.py.gz").read_bytes())
    lo, hi = method_lines(base)
    if sha(base) != SOURCE_SHA or "\n".join(base.decode().splitlines()[lo:hi]) != public["method"]:
        raise ValueError("incumbent snapshot disagrees with the editor method")
    if schedule() != manifest["schedule"]:
        raise ValueError("schedule drift")
    for arm in ARMS:
        packet = (OUT / (arm + ".txt")).read_bytes()
        if packet != render(public, arm).encode() or sha(packet) != manifest["packets"][arm]["sha256"]:
            raise ValueError("input drift")
    first, repeat, controls = [load_record(OUT / (name+".json.gz")) for name in ("grades", "repeat", "controls")]
    wording = load_record(OUT / "wording.json.gz")
    if first["identities"] != repeat["identities"] or first["grades"].keys() != repeat["grades"].keys():
        raise ValueError("repeat coverage mismatch")
    if (first["grades"].keys() != wording["grades"].keys() or first["contract_sha256"] !=
            sha((PACKAGE / "contract_cases.py").read_bytes())):
        raise ValueError("wording or contract coverage mismatch")
    control_names = set(controls["grades"][SOURCE_SHA]["run"]["cases"])
    for key, result in first["grades"].items():
        run = result["run"]
        if (run["cases"] != repeat["grades"][key]["run"]["cases"] or verdict(run) != result["verdict"]
                or set(run["cases"]) != control_names):
            raise ValueError("named outcome mismatch on fresh trees")
        if key in controls["grades"] and run["cases"] != controls["grades"][key]["run"]["cases"]:
            raise ValueError("prelaunch controls disagree")
        pairs = wording["grades"][key]["cases"]
        expected = {n for n in run["cases"] if "invalid_parameters" in n}
        if set(pairs) != expected or any(run["cases"][n] == "passed" and pairs[n] != "passed" for n in pairs):
            raise ValueError("message-only regrade changed case membership or broke an existing pass")
    calibration = read(OUT / "episodes/calibration.json")
    if (calibration["prompt_sha256"] != sha(CALIBRATION.encode()) or not valid_usage(calibration["usage"])
            or calibration["status"] != "answered" or calibration["client"] != CLIENT
            or calibration["model"]["model"] != "gpt-5.6-luna" or calibration["effort"] != "low"
            or any(calibration["model"][k] != 0 for k in ("prior_turns", "active_mcp", "project_instructions"))):
        raise ValueError("incomplete calibration")
    expected_ids = {row["id"] for row in schedule()} | {"calibration"}
    if {path.stem for path in (OUT / "episodes").glob("*.json")} != expected_ids:
        raise ValueError("episode directory does not match the frozen allocation")
    sent, turns = {calibration["thread"]}, {calibration["turn"]}
    rows = []
    for job in schedule():
        ident = job["id"]
        record = read(OUT / "episodes" / (ident + ".json"))
        if (record["id"] != ident or record["thread"] in sent or record.get("turn") in turns
                or record["prompt_sha256"] != manifest["packets"][job["arm"]]["sha256"]
                or record["model"] != calibration["model"] or record["client"] != calibration["client"]
                or record["effort"] != calibration["effort"] or record["frozen_at"] != calibration["frozen_at"]):
            raise ValueError("mixed receipt provenance or repeated editor")
        if record.get("usage") and (not valid_usage(record["usage"]) or record["usage"] != record["usage_reported"]):
            raise ValueError("invalid token accounting")
        sent.add(record["thread"])
        if record.get("turn"):
            turns.add(record["turn"])
        grade = first["identities"][ident]
        source, disposition = base, record["status"]
        if record["status"] == "answered":
            if json.loads(record["final_text"]) != {"answer": record["answer"]} or not record["completed"]:
                raise ValueError("terminal text differs from the graded submission")
            try:
                source = apply_answer(base, record["answer"])
                disposition = "unchanged" if source == base else "patched"
            except (ValueError, SyntaxError, TypeError, RecursionError):
                disposition = "inapplicable"
        if grade != {"source": sha(source), "disposition": disposition}:
            raise ValueError("submitted method does not reproduce the graded module")
        summary = first["grades"][grade["source"]]["verdict"]
        loose = wording["grades"][grade["source"]]["cases"]
        rows.append({**job, **grade, **summary, "wording_relaxed": summary["preserved"] and
                     all(v == "passed" for v in loose.values()), "transport": record["status"],
                     "usage": record.get("usage"), "seconds": record["seconds"]})
    summaries = {}
    endpoints = ("public", "upstream", "value_error", "wording_relaxed", "preserved")
    for arm in ARMS:
        group = [r for r in rows if r["arm"] == arm]
        receipts = [r["usage"] for r in group if valid_usage(r.get("usage"))]
        summaries[arm] = dict(assigned=len(group), answered=sum(r["transport"] == "answered" for r in group),
            dispositions=dict(Counter(r["disposition"] for r in group)),
            distinct_sources=len({r["source"] for r in group}), receipts=len(receipts),
            **{e: sum(r[e] for r in group) for e in endpoints},
            usage={k: sum(u[k] for u in receipts) for k in FIELDS},
            median_seconds=median(r["seconds"] for r in group))
    return dict(frozen_at=calibration["frozen_at"], calibration_usage=calibration["usage"],
                model=calibration["model"], client=calibration["client"],
                arm_summaries=summaries, comparisons=[contrast(rows, l, r, endpoint)
                    for l, r in (("decision", "full"), ("full", "without"))
                    for endpoint in ("public", "upstream")],
                assigned=len(rows), distinct_graded_sources=len(first["grades"]),
                scopes=dict(upstream=39, additional_contract=6, type_diagnostic=3, wording_regrade=3),
                matching_replay_case_verdicts=len(control_names)*len(first["grades"]),
                incumbent=first["grades"][SOURCE_SHA]["verdict"],
                accepted=first["grades"][HEAD_SOURCE]["verdict"], rows=rows)


def verify():
    from .order_sensitivity import verify as verify_order_sensitivity
    summary = analyze()
    if summary != read(OUT / "summary.json"):
        raise ValueError("saved summary differs from replayed evidence")
    verify_order_sensitivity()
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true")
    modes.add_argument("--rerun", action="store_true", help="Rerun the saved cases on newly extracted checkouts")
    args = parser.parse_args()
    path = OUT / "summary.json"
    if args.write:
        if path.exists():
            raise FileExistsError(path)
        summary = analyze()
        write_json(path, summary)
    else:
        summary = verify()
    if args.rerun:
        from .grade import grade
        from .wording import run as regrade_wording
        fresh = grade(False)
        recorded = load_record(OUT / "grades.json.gz")
        if (recorded["identities"] != fresh["identities"] or
                {k: v["run"]["cases"] for k, v in fresh["grades"].items()} !=
                {k: v["run"]["cases"] for k, v in recorded["grades"].items()}):
            raise ValueError("fresh rerun disagrees with the saved case records")
        loose = regrade_wording()["grades"]
        saved = load_record(OUT / "wording.json.gz")["grades"]
        if {k: v["cases"] for k, v in loose.items()} != {k: v["cases"] for k, v in saved.items()}:
            raise ValueError("wording rerun disagrees with the saved case records")
    print(summary["arm_summaries"])
    print(summary["comparisons"])

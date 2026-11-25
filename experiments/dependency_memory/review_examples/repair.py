"""Freeze, dispatch and grade one bounded repair round on two fixed candidates."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import random
import subprocess

from ..handoff_reuse import model_session
from ..issue_checks.replay import runtime_check
from ..repair_check_pilot.intake import ROOT, read, sha
from ..review_editors import live as transport
from ..review_transfer.analysis import pairing
from ..review_transfer.design import submission
from ..trace_repair.transport import CLIENT
from .common import CASES, OUT, PACKAGE, PRIOR, save_once
from .design import schedule as first_schedule
from .restore import evaluate

DEST = OUT / "repair"
ARMS = ("reference", "measured")
SEEDS = {"click-2365": 236520261125, "sympy-28696": 2869620261125}


def schedule():
    rng = {case: random.Random(SEEDS[case]) for case in CASES}
    rows = []
    for block in range(1, 5):
        for case in CASES:
            order = list(ARMS)
            rng[case].shuffle(order)
            for arm in order:
                rows.append(dict(id=f"repair-{case}-{block:02}-{arm}", case=case, block=block, arm=arm))
    return rows


def candidates():
    original = read(PRIOR / "formatting-methods.json")
    grades = read(OUT / "editors.json")
    observations = read(OUT / "observations.json")
    result = {}
    for case in CASES:
        identity = next(r["id"] for r in first_schedule() if r["case"] == case and r["arm"] == "decision")
        receipt = read(OUT / "episodes" / (identity + ".json"))
        incumbent = original[case]["start"]["method"]
        method = submission(case, receipt["answer"], incumbent)
        digest = sha(method.encode())
        assert digest == grades[case]["labels"][identity]
        grade = grades[case]["runs"][digest]
        actual = grade["outputs"]["examples"][1]
        expected = observations[case]["values"][1]
        assert grade["public_status"] == "pass" and actual != expected
        result[case] = dict(id=identity, method=method, method_sha256=digest, actual=actual, expected=expected)
    return result


def packet(case, arm, candidate):
    material = read(PRIOR / "formatting-methods.json")[case]
    original = (OUT / "packets" / (case + "-targeted.txt")).read_bytes().decode()
    method = material["start"]["method"]
    assert original.count(method) == 1
    raw = original.replace(method, candidate["method"]).replace("Current method in ", "Proposed replacement method in ")
    before, after = raw.rsplit("\n\nReturn the complete replacement", 1)
    value = candidate["actual"] if arm == "measured" else "(not supplied)"
    return (before + "\n\nCheck the proposed replacement against this reference and the review. "
            "The review anchor describes the implementation before this proposal.\n"
            "Output of the proposed replacement on the same call: " + value
            + "\n\nReturn the complete replacement" + after)


def freeze():
    folder = DEST / "packets"
    folder.mkdir(parents=True, exist_ok=True)
    fixed, hashes = candidates(), {}
    for case in CASES:
        for arm in ARMS:
            key = case + "-" + arm
            raw = packet(case, arm, fixed[case]).encode()
            path = folder / (key + ".txt")
            if path.exists():
                assert path.read_bytes() == raw
            else:
                path.write_bytes(raw)
            hashes[key] = {"sha256": sha(raw), "bytes": len(raw)}
    save_once(DEST / "freeze.json", dict(seeds=SEEDS, schedule=schedule(), candidates=fixed, packets=hashes,
              calibration_sha256=sha((OUT / "episodes/calibration.json").read_bytes())))
    print({case: (c["id"], c["expected"], c["actual"]) for case, c in fixed.items()})


def launch():
    manifest = read(DEST / "freeze.json")
    name = (DEST / "freeze.json").relative_to(ROOT).as_posix()
    revision = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", name], text=True).strip()
    if not revision:
        raise ValueError("Repair assignment has not been frozen")
    for path in (DEST / "freeze.json", PACKAGE / "repair.py", PACKAGE / "REPAIR.md", PACKAGE / "restore.py",
                 PACKAGE / "checks.py", PACKAGE / "common.py", Path(transport.__file__), Path(model_session.__file__)):
        archived = subprocess.check_output(["git", "show", revision + ":" + path.relative_to(ROOT).as_posix()])
        assert archived.replace(b"\r\n", b"\n") == path.read_bytes().replace(b"\r\n", b"\n")
    calpath = OUT / "episodes/calibration.json"
    cal = read(calpath)
    exe, info = model_session.client()
    if (info != CLIENT or cal["client"] != info or cal["status"] != "answered" or not transport.valid_usage(cal["usage"])
            or sha(calpath.read_bytes()) != manifest["calibration_sha256"] or manifest["schedule"] != schedule()
            or manifest["candidates"] != candidates()):
        raise ValueError("Calibration, fixed candidate, client or schedule changed")
    transport.OUT = DEST
    model_session.BASE = "Use the supplied material to edit the requested Python method. Return your submission in the JSON answer string."
    tokens = misses = 0
    for row in schedule():
        if tokens >= 90_000 or misses >= 2:
            print("Reached a prespecified stop", flush=True)
            break
        key = row["case"] + "-" + row["arm"]
        raw = (DEST / "packets" / (key + ".txt")).read_bytes()
        assert sha(raw) == manifest["packets"][key]["sha256"] and len(raw) <= 22_000
        rec = transport.episode(exe, info, row["id"], raw.decode(), revision)
        if any(s in rec.get("error", "") for s in ("unexpected tool", "external information", "routing or provider")):
            raise ValueError("Routing or information-access drift")
        misses = 0 if rec["status"] == "answered" and transport.valid_usage(rec.get("usage")) else misses + 1
        tokens += (rec.get("usage") or {}).get("totalTokens", 0)
    print("Reported repair editor tokens", tokens)


def grade():
    runtime_check()
    fixed = candidates()
    sources = read(PRIOR / "formatting-sources.json")
    result, jobs = {}, []
    for case in CASES:
        candidate = fixed[case]["method"]
        methods = {sha(candidate.encode()): candidate}
        labels, invalid = {"candidate": fixed[case]["method_sha256"]}, {}
        for row in (r for r in schedule() if r["case"] == case):
            identity = row["id"]
            path = DEST / "episodes" / (identity + ".json")
            ep = read(path) if path.exists() else {"status": "not dispatched"}
            if ep["status"] != "answered":
                invalid[identity] = ep["status"]
                continue
            try:
                method = submission(case, ep["answer"], candidate)
            except (ValueError, SyntaxError, TypeError) as error:
                invalid[identity] = type(error).__name__
                continue
            digest = sha(method.encode())
            labels[identity] = digest
            methods[digest] = method
        result[case] = dict(labels=labels, invalid=invalid, runs={})
        jobs.extend((case, digest, method) for digest, method in methods.items())

    def measure(job):
        case, digest, method = job
        return case, digest, evaluate(case, dict(method=method, start=sources[case]["pins"]["start"]["commit"]))

    with ThreadPoolExecutor(max_workers=3) as pool:
        for case, digest, run in pool.map(measure, jobs):
            result[case]["runs"][digest] = run
    save_once(DEST / "grades.json", result)
    print("Graded", len(jobs), "distinct candidate and repair methods")


def summarize():
    frozen = read(DEST / "freeze.json")
    fixed, grades = candidates(), read(DEST / "grades.json")
    assert frozen["schedule"] == schedule() and frozen["candidates"] == fixed
    previous = read(OUT / "editors.json")
    unavailable_threads = {read(p)["thread"] for p in (OUT / "episodes").glob("*.json")}
    threads, study, usage_total = set(), {}, Counter()
    for case in CASES:
        data = grades[case]
        source_grade = previous[case]["runs"][fixed[case]["method_sha256"]]
        first = data["runs"][data["labels"]["candidate"]]
        for key in ("outputs", "revised", "mismatch_indices", "module_sha256", "public_status"):
            assert source_grade[key] == first[key]
        reference = previous[case]["runs"][previous[case]["labels"]["next"]]["outputs"]
        arms, binary = {}, {}
        for arm in ARMS:
            raw = packet(case, arm, fixed[case]).encode()
            key = case + "-" + arm
            assert frozen["packets"][key] == {"sha256": sha(raw), "bytes": len(raw)}
            assert (DEST / "packets" / (key + ".txt")).read_bytes() == raw
            counts, usage, wins = Counter(), Counter(), []
            seconds = 0.
            for row in (r for r in schedule() if r["case"] == case and r["arm"] == arm):
                name = row["id"]
                counts["assigned"] += 1
                path = DEST / "episodes" / (name + ".json")
                if path.exists():
                    ep = read(path)
                    assert ep["id"] == name and ep["prompt_sha256"] == sha(raw) and ep["client"] == CLIENT
                    assert ep["thread"] not in threads | unavailable_threads
                    assert ep["model"] == read(OUT / "episodes/calibration.json")["model"] and ep["effort"] == "low"
                    threads.add(ep["thread"])
                    counts["attempted"] += 1
                    counts["answered"] += ep["status"] == "answered"
                    seconds += ep.get("seconds", 0)
                    if transport.valid_usage(ep.get("usage")):
                        usage.update(ep["usage"])
                        counts["with_usage"] += 1
                if name in data["invalid"]:
                    wins.append(False)
                    continue
                assert path.is_file() and ep["status"] == "answered"
                digest = data["labels"][name]
                assert digest == sha(submission(case, ep["answer"], fixed[case]["method"]).encode())
                run = data["runs"][digest]
                mismatch = {g: [i for i, (a, b) in enumerate(zip(ref, run["outputs"][g], strict=True)) if a != b]
                            for g, ref in reference.items()}
                assert mismatch == run["mismatch_indices"]
                primary = run["public"] and not mismatch["primary"]
                counts.update(dict(applicable=1, public=int(run["public"]), primary=int(primary),
                                   joint=int(primary and not mismatch["extension"]), shown=int(1 not in mismatch["examples"]),
                                   revised=int(all(x == "passed" for x in run["revised"].values()))))
                wins.append(primary)
            arms[arm] = dict(counts=dict(counts), usage=dict(usage), summed_editor_seconds=round(seconds, 4))
            usage_total.update(usage)
            binary[arm] = wins
        study[case] = dict(arms=arms, measured_vs_reference=pairing(binary["measured"], binary["reference"]))
    return dict(cases=study, distinct_editors=len(threads), usage=dict(usage_total))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("freeze", "live", "grade", "summary"))
    stage = p.parse_args().stage
    if stage == "summary":
        result = summarize()
        save_once(DEST / "summary.json", result)
        print(result)
    else:
        {"freeze": freeze, "live": launch, "grade": grade}[stage]()

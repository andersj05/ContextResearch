"""Replay paired arm costs from the frozen November 18 journals (stdlib only).

In the checkout, run: python paper/harness-design/handoff_analysis.py
Outside it, pass --data PATH to the archived handoff_reuse_2026-11-18 folder.
Add --blocks for every assigned arm, recorded cost, and calibration split.
All costs in the JSON output are integer nanoseconds unless explicitly labeled.
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path


ARMS = ("direct", "log", "rule")
CANDIDATES = ("direct", "log")
WORKLOADS = {"repeat", "partial", "new-arguments", "new-release", "new-config", "short", "long"}
PROJECTS = {"more-itertools", "sortedcontainers", "toolz"}
DEFAULT_DATA = (Path(__file__).resolve().parent / "../../experiments/dependency_memory/results"
                / "handoff_reuse_2026-11-18")


@dataclass
class Block:
    number: int
    name: str
    project: str
    version: str
    release: str
    workload: str
    order: tuple
    costs: dict
    requests: int


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_blocks(data):
    freeze = json.loads((data / "freeze.json").read_bytes())
    source_bytes = (data / "sources.json").read_bytes()
    require(sha256(source_bytes).hexdigest() == freeze["sources_sha256"], "Changed source manifest")
    versions = defaultdict(list)
    for record in json.loads(source_bytes)["releases"]:
        versions[record["project"]].append((record["uploaded"], record["version"]))
    require(set(versions) == PROJECTS and all(len(v) == 2 for v in versions.values()),
            "Expected two source releases for each of three packages")
    # Both releases and their upstream upload dates were public before the study.
    age = {(project, version): band for project, records in versions.items()
           for (_, version), band in zip(sorted(records), ("older", "newer"))}
    blocks, starts = [], []
    for number, scheduled in enumerate(freeze["schedule"], 1):
        name = scheduled["block"]
        base = data / "sessions"
        payload = (base / (name + ".jsonl")).read_bytes()
        done = json.loads((base / (name + ".done.json")).read_bytes())
        require(done == {"block": name, "sha256": sha256(payload).hexdigest()}, name)
        journal = [json.loads(line) for line in payload.splitlines()]
        require([entry["event"] for entry in journal] ==
                ["admitted", "prior", *["prediction"] * 3, *["response"] * 3, "independent"], name)
        admitted, prior, *_, independent = journal
        require(all(admitted[k] == v for k, v in scheduled.items()), name)
        config = prior["config"]
        project, version = config["project"], config["version"]
        require((project, version) == (scheduled["project"], scheduled["send"]), name)
        order = tuple(scheduled["order"])
        gold = [answer["outcome"] for answer in independent["gold"]]
        require([answer["command"] for answer in independent["gold"]] == independent["commands"], name)
        costs = {}
        for arm, storage, response in zip(order, journal[2:5], journal[5:8]):
            require(arm == storage["arm"] == response["arm"] and response["answers"] == gold, name)
            cost = response["primary_ns"]
            require(cost == storage["store_ns"] + response["wall_ns"] and cost > 0, name)
            costs[arm] = cost
        starts.append(admitted["utc"])
        blocks.append(Block(number, name, project, version, age[project, version],
                            scheduled["workload"], order, costs, len(gold)))
    require(starts == sorted(starts) and len(set(starts)) == len(starts), "Timing order changed")
    names = {b.name for b in blocks}
    require(len(names) == len(blocks) == 126 and names == {p.stem for p in base.glob("*.jsonl")},
            "Schedule and block journals disagree")
    strata = Counter((b.project, b.workload, b.order) for b in blocks)
    expected = {(p, w, o) for p in PROJECTS for w in WORKLOADS for o in permutations(ARMS)}
    require(set(strata) == expected and set(strata.values()) == {1}, "Incomplete counterbalance")
    require(sum(b.requests for b in blocks) == 648, "Incomplete requests")
    return blocks


def train(blocks, key, arms=CANDIDATES):
    calibration = {}
    for block in blocks:
        totals = calibration.setdefault(key(block), {"count": 0, **dict.fromkeys(arms, 0)})
        totals["count"] += 1
        for arm in arms:
            totals[arm] += block.costs[arm]
    for totals in calibration.values():
        totals["chosen"] = min(arms, key=totals.get)  # Candidate order breaks ties.
    return calibration


def evaluate(blocks, assigned):
    costs = {arm: sum(b.costs[arm] for b in blocks) for arm in ARMS}
    selected = sum(b.costs[assigned[b.name]] for b in blocks)
    hindsight_cells = train(blocks, lambda b: (b.project, b.version))
    hindsight_cost = sum(cell[cell["chosen"]] for cell in hindsight_cells.values())
    return {
        "count": len(blocks), **costs, "selected": selected,
        "log_minus_selected": costs["log"] - selected,
        "hindsight_package_release_cost": hindsight_cost,
        "hindsight_gain_over_log": costs["log"] - hindsight_cost,
        "selection_shortfall": selected - hindsight_cost,
    }


def estimate(blocks, include_blocks):
    # Only sender identifiers enter the fitted policies.
    def sender(b):
        return b.project + "/" + b.release

    first, last = blocks[:63], blocks[63:]
    temporal_fit = train(first, sender)
    three_arm_fit = train(first, sender, ARMS)
    temporal = {b.name: temporal_fit[sender(b)]["chosen"] for b in last}
    transfer, folds = {}, {}
    for project in sorted(PROJECTS):
        calibration = [b for b in blocks if b.project != project]
        held_out = [b for b in blocks if b.project == project]
        fit = train(calibration, lambda b: b.release)
        three_arm_transfer = train(calibration, lambda b: b.release, ARMS)
        assigned = {b.name: fit[b.release]["chosen"] for b in held_out}
        transfer.update(assigned)
        folds[project] = {"calibration": fit, "calibration_with_frozen_rule": three_arm_transfer,
                          "evaluation": evaluate(held_out, assigned)}
    projects = {p: evaluate([b for b in last if b.project == p], temporal) for p in sorted(PROJECTS)}
    orders = {}
    for order in permutations(ARMS):
        cell = [b for b in last if b.order == order]
        target = evaluate(cell, temporal)
        orders["/".join(order)] = target
    delta = [b.costs["log"] - b.costs[temporal[b.name]] for b in last if temporal[b.name] != "log"]
    # These are within-sample lower bounds for a choice constant in each cell.
    oracle = {}
    for name, key in [("sender_project_release", sender),
                      ("project_future_workload", lambda b: b.project + "/" + b.workload)]:
        fit = train(blocks, key)
        oracle[name] = evaluate(blocks, {b.name: fit[key(b)]["chosen"] for b in blocks})["selected"]
    report = {"units": "ns", "blocks": len(blocks), "requests_per_arm": sum(b.requests for b in blocks),
              "chronological": {"calibration": temporal_fit, "calibration_with_frozen_rule": three_arm_fit,
                                "evaluation": evaluate(last, temporal),
                                "by_project": projects, "by_order": orders, "nonlog_block_savings": delta},
              "held_out_project": {"folds": folds, "evaluation": evaluate(blocks, transfer)},
              "in_sample_oracle": oracle}
    if include_blocks:
        report["block_assignment"] = [
            {"index": b.number, "id": b.name, "sender_version": b.version, "sender_band": b.release,
             "execution_order": b.order, "costs": b.costs,
             "chronological_test_arm": temporal.get(b.name), "held_out_project_arm": transfer[b.name]}
            for b in blocks]
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--blocks", action="store_true")
    args = parser.parse_args()
    print(json.dumps(estimate(load_blocks(args.data), args.blocks), indent=2))

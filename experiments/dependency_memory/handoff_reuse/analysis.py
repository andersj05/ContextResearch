"""Reconstruct paired costs, answer validity and the frozen decision from receipts."""

import json
from statistics import median

from . import cases, inputs, rule, worker


def totals(rows):
    out = {}
    for arm in ("direct", "log", "rule"):
        subset = [r for r in rows if r["arm"] == arm]
        out[arm] = {k:sum(r[k] for r in subset) for k in
                    ("primary_ns", "wall_ns", "work_ns", "store_ns", "common_ns", "log_bytes",
                     "hits", "reruns", "wrong", "false_verified", "unpredicted")}
        out[arm]["inclusive_ns"] = out[arm]["primary_ns"] + out[arm]["common_ns"]
        out[arm]["median_block_ms"] = median(r["primary_ns"] for r in subset)/1e6
    return out


def analyze(result=inputs.RESULT):
    from .study import schedule, code_hashes
    freeze = json.loads((result/"freeze.json").read_bytes())
    if freeze["bindings"] != code_hashes() or freeze["schedule"] != schedule():
        raise ValueError("Schedule or implementation differs from freeze")
    if inputs.digest((result/"sources.json").read_bytes()) != freeze["sources_sha256"]:
        raise ValueError("Changed release manifest")
    for r in json.loads((result/"sources.json").read_bytes())["releases"]:
        if inputs.digest((result/"source_archives"/r["filename"]).read_bytes()) != r["sha256"]:
            raise ValueError("Changed source distribution")
    rows = []
    all_blocks = set()
    for b in freeze["schedule"]:
        name = b["block"]
        base = result/"sessions"
        path = base/(name+".jsonl")
        auth = json.loads((base/(name+".done.json")).read_bytes())
        if auth != dict(block=name, sha256=inputs.digest(path.read_bytes())):
            raise ValueError(f"Block binding mismatch: {name}")
        x = [json.loads(v) for v in path.read_bytes().splitlines()]
        expected = ["admitted","prior"]+["prediction"]*3+["response"]*3+["independent"]
        if [v["event"] for v in x] != expected or any(x[0][k] != val for k,val in b.items()):
            raise ValueError(f"Block shape: {name}")
        for group in (x[2:5],x[5:8]):
            if [v["arm"] for v in group] != b["order"]:
                raise ValueError("Counterbalancing mismatch")
        src = x[1]
        gold = x[-1]
        query = cases.request(b["project"], b["workload"])
        if (gold["commands"] != query or [v["command"] for v in gold["gold"]] != query
                or [v["command"] for v in src["checks"]] != cases.commands(b["project"])):
            raise ValueError("Wrong public command list")
        answers = [v["outcome"] for v in gold["gold"]]
        for pred,resp in zip(x[2:5],x[5:8]):
            arm = resp["arm"]
            kept = [worker.key(v["command"]) for v in src["checks"]
                    if arm=="log" or (arm=="rule" and rule.retain(v["elapsed_ns"]))]
            forecast = [src["config"] == gold["config"] and worker.key(cmd) in kept for cmd in query]
            if (pred["kept"] != kept or pred["predicted"] != forecast
                    or resp["primary_ns"] != pred["store_ns"]+resp["wall_ns"]
                    or len(resp["answers"]) != len(query) or len(resp["hits"]) != len(query)):
                raise ValueError("Receipt policy, count or timing mismatch")
            bad = [a != g for a,g in zip(resp["answers"],answers)]
            hits = resp["hits"]
            rows.append(dict(block=name, project=b["project"], workload=b["workload"],arm=arm,
                             primary_ns=resp["primary_ns"],wall_ns=resp["wall_ns"],work_ns=resp["work_ns"],
                             store_ns=pred["store_ns"],common_ns=src["capture_ns"],log_bytes=pred["log_bytes"],
                             hits=sum(hits),reruns=len(hits)-sum(hits),wrong=sum(bad),
                             false_verified=sum(h and err for h,err in zip(hits,bad)),
                             unpredicted=sum(f != h for f,h in zip(forecast,hits))))
        all_blocks.add(name)
    if {p.stem for p in (result/"sessions").glob("*.jsonl")} != all_blocks:
        raise ValueError("Unexpected extra block")
    overall = totals(rows)
    repos = {p:totals([r for r in rows if r["project"]==p]) for p in inputs.RELEASES}
    workloads = {w:totals([r for r in rows if r["workload"]==w]) for w in cases.WORKLOADS}
    times = {a:r["primary_ns"] for a,r in overall.items()}
    winning_repos = [p for p,t in repos.items() if t["rule"]["primary_ns"] <
                    min(t[a]["primary_ns"] for a in ("log","direct"))]
    correct = all(r["wrong"] == 0 for r in overall.values())
    margin = all(10*times["rule"] <= 9*times[a] for a in ("log","direct"))
    return dict(blocks=len(all_blocks), responses=len(rows), totals=overall, repositories=repos,
                workloads=workloads, correct=correct, ten_percent_against_both=margin,
                lower_than_both_repositories=winning_repos,
                practical_win=correct and margin and len(winning_repos)>=2,
                pooled_fastest=min(times,key=times.get),
                ratios={a:times["rule"]/times[a] for a in ("direct","log")})


if __name__ == "__main__":
    value = analyze()
    inputs.write_json(inputs.RESULT/"summary.json",value)
    print(json.dumps({k:v for k,v in value.items() if k not in ("totals","repositories","workloads")}, indent=2))

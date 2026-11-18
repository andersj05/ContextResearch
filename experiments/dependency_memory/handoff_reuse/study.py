"""Bind an installation, then run the predeclared single-worker timing blocks."""

import argparse
from datetime import datetime, timezone
import itertools
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
from time import perf_counter_ns

from . import cases, inputs, rule, worker

ARMS = ("direct", "log", "rule")
SEED = 2026111805
FILES = ("PROTOCOL.md", "rule.py", "cases.py", "worker.py", "inputs.py", "study.py", "analysis.py")


def now():
    return datetime.now(timezone.utc).isoformat()


def code_hashes():
    return {name: inputs.digest((inputs.PACKAGE / name).read_bytes()) for name in FILES}


def installation():
    return dict(python=sys.version, executable_sha256=inputs.digest(Path(sys.executable).read_bytes()),
                platform=platform.platform(), isolated_flags=["-I", "-S", "-B"])


def schedule():
    rng = random.Random(SEED)
    rows = []
    for project, (_, older, newer) in inputs.RELEASES.items():
        for name in cases.WORKLOADS:
            orders = list(itertools.permutations(ARMS))
            rng.shuffle(orders)
            first = newer if name in ("new-config", "short", "long") else older
            second = newer if name == "new-release" else first
            for i, order in enumerate(orders):
                rows.append(dict(block=f"{project}.{name}.{i+1}", project=project, workload=name,
                                 send=first, receive=second, offset=23 if name=="new-config" else 11,
                                 order=list(order)))
    rng.shuffle(rows)
    return rows


def bind():
    out = inputs.RESULT / "freeze.json"
    if out.exists():
        raise FileExistsError(out)
    prep = inputs.materialize()
    freeze = dict(created_utc=now(), protocol_commit="3fe14fa7", seed=SEED, bindings=code_hashes(),
                  installation=installation(), preparation=prep,
                  sources_sha256=inputs.digest((inputs.RESULT/"sources.json").read_bytes()),
                  schedule=schedule())
    inputs.write_json(out, freeze)


def setup_config(project, version, offset, freeze):
    runtime = inputs.digest(worker.encode(freeze["installation"]))
    return dict(project=project, version=version, offset=offset, runtime=runtime,
                implementation=freeze["bindings"]["cases.py"], worker=freeze["bindings"]["worker.py"])


def execute(action, config, commands, log_path=None):
    root = inputs.BUILD / "sources" / config["project"] / config["version"]
    q = dict(action=action, config=config, root=str(root), commands=commands,
             log=str(log_path) if log_path else None)
    env = {k:os.environ[k] for k in ("SystemRoot","WINDIR","SYSTEMDRIVE","TEMP","TMP","COMSPEC","PATH")
           if k in os.environ}
    argv = [sys.executable, "-I", "-S", "-B", str(inputs.PACKAGE / "worker.py")]
    start = perf_counter_ns()
    proc = subprocess.run(argv, input=worker.encode(q), capture_output=True, cwd=inputs.BUILD,
                          env=env, timeout=45)
    elapsed = perf_counter_ns()-start
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode(errors="replace")[-3000:])
    return json.loads(proc.stdout), elapsed


def write_log(arm, capture, config, path):
    if arm == "direct":
        return None, [], 0, 0
    start = perf_counter_ns()
    entries = {worker.key(v["command"]):v["outcome"] for v in capture
               if arm == "log" or rule.retain(v["elapsed_ns"])}
    data = b""
    if entries:
        root = inputs.BUILD / "sources" / config["project"] / config["version"]
        data = worker.encode(dict(config=config, tree=worker.tree_id(root), entries=entries))
        path.write_bytes(data)
    return path if entries else None, list(entries), len(data), perf_counter_ns()-start


def append(path, row):
    with path.open("ab") as out:
        out.write(worker.encode(row)+b"\n")


def run():
    freeze = json.loads((inputs.RESULT/"freeze.json").read_bytes())
    if (installation() != freeze["installation"] or code_hashes() != freeze["bindings"]
            or inputs.digest((inputs.RESULT/"sources.json").read_bytes()) != freeze["sources_sha256"]
            or schedule() != freeze["schedule"]):
        raise ValueError("Frozen inputs drifted")
    inputs.materialize()
    logbook = inputs.RESULT / "sessions"
    logbook.mkdir(exist_ok=True)
    # An existing ledger is immutable. Resume only blocks without a terminal receipt.
    done = {json.loads(p.read_bytes())["block"] for p in logbook.glob("*.done.json")}
    scratch = inputs.BUILD / "logs"
    scratch.mkdir(exist_ok=True)
    for b in freeze["schedule"]:
        if b["block"] in done:
            continue
        path = logbook / (b["block"]+".jsonl")
        if path.exists():
            raise RuntimeError(f"Partial block requires a documented disposition: {path.name}")
        path.touch(exist_ok=False)
        try:
            append(path, dict(event="admitted", utc=now(), **b))
            src = setup_config(b["project"], b["send"], 11, freeze)
            dest = setup_config(b["project"], b["receive"], b["offset"], freeze)
            query = cases.request(b["project"], b["workload"])
            sender, capture_ns = execute("capture", src, cases.commands(b["project"]))
            append(path, dict(event="prior", config=src, checks=sender, capture_ns=capture_ns))
            logs = {}
            for arm in b["order"]:
                log, ids, nbytes, cost = write_log(arm, sender, src, scratch/(b["block"]+"."+arm+".json"))
                logs[arm] = (log, cost)
                append(path, dict(event="prediction", arm=arm, kept=ids, log_bytes=nbytes, store_ns=cost,
                                  predicted=[src==dest and worker.key(q) in ids for q in query]))
            for arm in b["order"]:
                log, store_ns = logs[arm]
                receipt, wall = execute("receive", dest, query, log)
                append(path, dict(event="response", arm=arm, wall_ns=wall,
                                  primary_ns=wall+store_ns, **receipt))
            gold, gold_ns = execute("capture", dest, query)
            append(path, dict(event="independent", config=dest, commands=query, gold=gold, wall_ns=gold_ns))
            inputs.write_json(logbook/(b["block"]+".done.json"), dict(block=b["block"], sha256=inputs.digest(path.read_bytes())))
        except Exception as error:
            append(path, dict(event="failure", utc=now(), error=str(error)))
            raise
        if (len(done)+1) % 12 == 0:
            print(f"{len(done)+1}/{len(freeze['schedule'])} blocks complete", flush=True)
        done.add(b["block"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=("freeze", "run"))
    if p.parse_args().action == "freeze":
        bind()
    else:
        run()

"""Isolated receiver or sender capture. Only the query and its arm's log enter."""

import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter_ns

if __package__:
    from . import cases
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cases


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def key(command):
    return encode(command).decode("ascii")


def tree_id(root):
    h = hashlib.sha256()
    for path in sorted(root.rglob("*.py")):
        raw = path.read_bytes()
        h.update(encode([path.relative_to(root).as_posix(), len(raw)]))
        h.update(raw)
    return h.hexdigest()


def collect(config, root, commands):
    lib = cases.library(config["project"], root)
    records = []
    for cmd in commands:
        start = perf_counter_ns()
        result = cases.observe(lib, cmd, config["offset"])
        records.append(dict(command=cmd, outcome=result, elapsed_ns=perf_counter_ns()-start))
    return records


def consume(config, root, commands, log_path):
    start = perf_counter_ns()
    entries = {}
    if log_path:
        log = json.loads(Path(log_path).read_bytes())
        if log["config"] == config and any(key(cmd) in log["entries"] for cmd in commands):
            if log["tree"] == tree_id(root):
                entries = log["entries"]
    lib = None
    answers = []
    hits = []
    for cmd in commands:
        k = key(cmd)
        if k in entries:
            answers.append(entries[k])
            hits.append(True)
        else:
            if lib is None:
                lib = cases.library(config["project"], root)
            answers.append(cases.observe(lib, cmd, config["offset"]))
            hits.append(False)
    return dict(answers=answers, hits=hits, work_ns=perf_counter_ns()-start)


def main():
    q = json.loads(sys.stdin.buffer.read())
    config, root, commands = q["config"], Path(q["root"]), q["commands"]
    if q["action"] == "capture":
        out = collect(config, root, commands)
    else:
        out = consume(config, root, commands, q.get("log"))
    sys.stdout.buffer.write(encode(out))


if __name__ == "__main__":
    main()

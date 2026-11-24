"""Read the public PR commit lists and selected module blobs. Does not execute upstream code."""
import argparse
import base64
import hashlib
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess

from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.frame import OUT as TRACE
from ..trace_repair.sources import checkout
from .candidates import apply_edits, edits

RESULT = Path(__file__).resolve().parents[1] / "results/issue_checks_2026-11-24"
UPSTREAMS = {"sympy/sympy", "networkx/networkx", "pallets/click"}


def api(endpoint, jq=None):
    args = ["gh", "api", "--method", "GET", endpoint]
    if jq:
        args.extend(["--jq", jq])
    return json.loads(subprocess.check_output(args, timeout=90))


def blob(task, commit):
    if not re.fullmatch("[a-f0-9]{40}", commit):
        raise ValueError("Invalid commit ID")
    reply = api(f"repos/{task['repo']}/contents/{task['file']}?ref={commit}")
    content = base64.b64decode(reply["content"])
    git_id = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
    if reply["encoding"] != "base64" or len(content) != reply["size"] or git_id != reply["sha"]:
        raise ValueError("Incomplete or inconsistent Git blob")
    return content, {"commit": commit, "blob": git_id, "sha256": sha(content), "bytes": len(content)}


def fetch(task, pins):
    repo = task["repo"]
    if repo not in UPSTREAMS or not re.fullmatch(r"[a-zA-Z0-9_/]+\.py", task["file"]):
        raise ValueError("Unexpected module or upstream")
    pr = f"repos/{repo}/pulls/{int(task['pr'])}"
    meta = api(pr, "{total: .commits, merge: .merge_commit_sha}")
    row = {"issue": task["id"], "repo": repo, "pr": task["pr"], **meta, "versions": []}
    if meta["total"] > 100:
        return dict(row, state="over 100 commits")
    if meta["merge"] != task["head"]:
        raise ValueError("Pinned merge commit changed")
    commits = api(pr + "/commits?per_page=100", "[.[] | {sha, parents: [.parents[].sha]}]")
    if not commits or len(commits) != meta["total"]:
        raise ValueError("Incomplete commit list")
    _, parent = blob(task, commits[0]["parents"][0])
    row["parent"] = parent
    contents = {}
    for commit in commits:
        data, entry = blob(task, commit["sha"])
        entry["parents"] = commit["parents"]
        row["versions"].append(entry)
        contents[entry["sha256"]] = data
    if parent["sha256"] != pins["base"]["source_sha256"] or row["versions"][-1]["sha256"] != pins["head"]["source_sha256"]:
        return dict(row, state="endpoint module mismatch")
    base = (checkout(task) / task["file"]).read_bytes()
    if sha(base) != parent["sha256"]:
        raise ValueError("Original checkout differs from the PR parent")
    seen = {sha(base): "base", pins["head"]["source_sha256"]: "accepted"}
    used = 0
    for entry in row["versions"]:
        digest = entry["sha256"]
        if digest in seen:
            entry["disposition"] = "same as " + seen[digest]
            continue
        seen[digest] = entry["commit"]
        if used >= 12:
            entry["disposition"] = "over cap"
            continue
        entry["disposition"] = "admitted"
        entry["edits"] = edits(base, contents[digest])
        if sha(apply_edits(base, entry["edits"])) != digest:
            raise ValueError("Historical source delta did not round-trip")
        used += 1
    return dict(row, state="aligned")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new output path")
    tasks = read(TRACE / "tasks.json")
    pins = {r["task"]["id"]: r["provenance"] for r in read(TRACE / "attempts.json")}
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda t: fetch(t, pins[t["id"]]), tasks))
    save(args.output, rows)
    for row in rows:
        print(row["issue"], row["state"], row["total"],
              sum(v.get("disposition") == "admitted" for v in row["versions"]))


if __name__ == "__main__":
    main()

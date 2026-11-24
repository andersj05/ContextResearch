"""Retrieve the selected PR discussion and pinned full-source archives without executing upstream code."""
import argparse
import hashlib
from pathlib import Path
import re
from urllib.request import urlopen

from ..repair_check_pilot.intake import ROOT, read, save, sha
from ..trace_repair.frame import OUT as TRACE
from ..trace_repair.sources import archive
from .fetch import RESULT, api

PR = "repos/networkx/networkx/pulls/7750"
WORK = ROOT / "build/issue-checks"


def planar_task():
    return next(t for t in read(TRACE/"tasks.json") if t["id"] == "networkx-7750")


def source_path(task, oid):
    for revision in ("base", "head"):
        if oid == task[revision]:
            return archive(task, revision)
    if not re.fullmatch("[a-f0-9]{40}", oid):
        raise ValueError("Invalid source pin")
    return WORK / "archives" / (oid + ".zip")


def pinned_source(task, oid):
    dest = source_path(task, oid)
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(f"https://codeload.github.com/networkx/networkx/zip/{oid}", timeout=90) as src:
            data = src.read(50_000_001)
        if len(data) > 50_000_000:
            raise ValueError("Archive size limit")
        with dest.open("xb") as out:
            out.write(data)
    with dest.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def discussion(repo="networkx/networkx", number=7750):
    pull = f"repos/{repo}/pulls/{int(number)}"
    owner = api(pull, "{author: .user.login, merged: .merged_at}")
    rows = []
    truncated = False
    for kind, endpoint in (("review", pull + "/reviews"), ("inline", pull + "/comments"),
                           ("conversation", f"repos/{repo}/issues/{number}/comments")):
        entries = api(endpoint + "?per_page=100")
        if len(entries) == 100:
            truncated = True
        for entry in entries:
            submitted = entry.get("submitted_at") or entry["created_at"]
            body = entry["body"] or ""
            rows.append({
                "kind": kind, "id": entry["id"], "url": entry["html_url"],
                "author": entry["user"]["login"], "account_type": entry["user"]["type"],
                "created": submitted, "updated": entry.get("updated_at"),
                "review_commit": entry.get("original_commit_id") or entry.get("commit_id"),
                "body_sha256": sha(body.encode()), "body": body,
            })
    return {**owner, "truncated": truncated, "messages": sorted(rows, key=lambda r: (r["created"], r["id"]))}


def collect(discussion_path):
    task = planar_task()
    frame = next(r for r in read(RESULT/"history.json") if r["issue"] == task["id"])
    old = read(discussion_path)
    if old.get("truncated"):
        raise ValueError("Incomplete calibration discussion")
    messages = []
    for m in old["messages"]:
        if m["author"] == old["author"] or m["account_type"] == "Bot":
            label = "author or automated account"
        elif m["id"] == 2509756625:
            label = "selected: ordinary directed graph"
        elif m["id"] == 2479991421:
            label = "selected: live view (first named optional behavior)"
        elif m["id"] == 1870331062:
            label = "consolidation of existing tests"
        else:
            label = "after two requests"
        messages.append({k: v for k, v in m.items() if k != "body"} | {"disposition": label})
    by_id = {m["id"]: m for m in messages}
    commits = api(PR + "/commits?per_page=100", "[.[] | {sha, date: .commit.committer.date}]")
    if [c["sha"] for c in commits] != [v["commit"] for v in frame["versions"]]:
        raise ValueError("PR history changed")
    cutoff = by_id[2509756625]["created"]
    before = max((c for c in commits if c["date"] < cutoff), key=lambda c: c["date"])
    after = min((c for c in commits if c["date"] >= cutoff), key=lambda c: c["date"])
    roles = {"parent": frame["parent"]["commit"], "pre_comment": before["sha"], "next_commit": after["sha"],
             "anchored_review": by_id[2479991421]["review_commit"], "accepted": task["head"]}
    return {"selection_commit": "4329b61e", "checks_commit": "08541abc", "author": old["author"],
            "merged": old["merged"], "messages": messages, "commits": commits, "roles": roles,
            "archives": {oid: pinned_source(task, oid) for oid in dict.fromkeys(roles.values())}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--fetch-discussion", type=Path)
    group.add_argument("--collect-from", type=Path, help="Previously saved discussion")
    parser.add_argument("--output", type=Path, help="New manifest for selected complete sources")
    args = parser.parse_args()
    path = args.fetch_discussion or args.output
    if path is None or path.exists():
        parser.error("Use a new output path")
    save(path, discussion() if args.fetch_discussion else collect(args.collect_from))


if __name__ == "__main__":
    main()

"""Render the three editor packets from timestamped public material."""
import argparse
import ast
import hashlib
import itertools
import json
from pathlib import Path
import random
from textwrap import dedent, indent
from zipfile import ZipFile

from ..issue_checks.fetch import RESULT as PREVIOUS
from ..issue_checks.review import WORK, planar_task, source_path
from ..repair_check_pilot.intake import read, sha
from ..trace_repair.sources import members

PACKAGE = Path(__file__).resolve().parent
OUT = PACKAGE.parent / "results/review_editors_2026-11-24"
START = "fee3140b7dada53e0aeef5bf48b1eb7538d4a5ad"
ARCHIVE_SHA = "b2d09c6b35613a24bfccb754c31cda5747ea51319bcec408b5a6d9d4d89b6193"
SOURCE_SHA = "a4727b779b0cf56fba98d8555178c7d4d4f95df13d5b4887aaae0b2310623085"
CUTOFF = "2024-12-07T08:34:33Z"
FINAL = 2525006679
SEED = 77507645
ARMS = ("decision", "full", "without")


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")


def archived(task, oid, rel):
    with ZipFile(source_path(task, oid)) as packed:
        return packed.read(members(packed)[rel])


def method_lines(source):
    cls = next(n for n in ast.parse(source).body if isinstance(n, ast.ClassDef) and n.name == "PlanarEmbedding")
    method, = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "to_undirected"]
    return method.lineno - 1, method.end_lineno


def apply_answer(source, answer):
    if answer.strip() == "UNCHANGED":
        return source
    if len(answer.encode()) > 16_000:
        raise ValueError("replacement too large")
    func = dedent(answer.strip("\n")).rstrip()
    parsed = ast.parse(func)
    if (len(parsed.body) != 1 or not isinstance(parsed.body[0], ast.FunctionDef)
            or parsed.body[0].name != "to_undirected" or parsed.body[0].decorator_list):
        raise ValueError("expected one undecorated to_undirected method")
    lo, hi = method_lines(source)
    lines = source.decode("utf8").splitlines(keepends=True)
    changed = "".join(lines[:lo]) + indent(func, "    ") + "\n" + "".join(lines[hi:])
    compile(changed, "<submitted method>", "exec")
    return changed.encode()


def public_inputs():
    discussion = read(WORK / "discussion.json")
    recorded = read(PREVIOUS / "review-sources.json")
    by_id = {row["id"]: row for row in recorded["messages"]}
    anchors = {a["id"]: a for a in json.loads((WORK / "dec7-anchors.json").read_text(encoding="utf-8-sig"))}
    reviews = {m["id"]: m["created"] for m in discussion["messages"] if m["kind"] == "review"}
    commits = {c["sha"]: c["date"] for c in recorded["commits"]}
    task = planar_task()
    with source_path(task, START).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != ARCHIVE_SHA:
            raise ValueError("incorrect checkout")
    if max((date, oid) for oid, date in commits.items() if date <= CUTOFF)[1] != START:
        raise ValueError("unexpected pre-decision revision")
    selected = []
    for m in discussion["messages"]:
        if m["created"] > CUTOFF:
            continue
        if m["updated"] and m["updated"] > CUTOFF:
            raise ValueError("later edit inside the historical transcript")
        if sha(m["body"].encode()) != by_id[m["id"]]["body_sha256"]:
            raise ValueError("public comment body drift")
        entry = {k: m[k] for k in ("id", "created", "updated", "kind", "author", "url", "body", "body_sha256")}
        entry["published"] = m["created"]
        if m["kind"] == "inline":
            a = anchors[m["id"]]
            entry["published"] = reviews[a["pull_request_review_id"]]
            oid = a["original_commit_id"]
            if (entry["published"] > CUTOFF or commits[oid] > CUTOFF or
                    oid != m["review_commit"] or a["side"] != "RIGHT"):
                raise ValueError("unverified inline source or publication")
            lo, hi = a["original_start_line"] or a["original_line"], a["original_line"]
            lines = archived(task, oid, a["path"]).decode().splitlines()
            entry["anchor"] = dict(commit=oid, path=a["path"], first=lo, last=hi,
                                   review_id=a["pull_request_review_id"], text="\n".join(lines[lo-1:hi]))
        selected.append(entry)
    selected.sort(key=lambda m: (m["published"], m["created"], m["id"]))
    if len(discussion["messages"]) != len(by_id) or len(selected) != 14 or selected[-1]["id"] != FINAL:
        raise ValueError("historical transcript mismatch")
    source = archived(task, START, task["file"])
    if sha(source) != SOURCE_SHA:
        raise ValueError("incorrect incumbent module")
    lo, hi = method_lines(source)
    return dict(issue=task["issue"], title=task["title"], body=task["body"], path=task["file"],
                method="\n".join(source.decode().splitlines()[lo:hi]), messages=selected)


def render(public, arm):
    all_messages = public["messages"]
    selected = {"full": all_messages, "decision": all_messages[-1:], "without": all_messages[:-1]}[arm]
    messages = []
    for m in selected:
        header = f"{m['published']}  {m['author']}  ({m['kind']})"
        if m["updated"] and m["updated"] > m["published"]:
            header += f"  edited {m['updated']}"
        if a := m.get("anchor"):
            header += f"\nOn {a['path']} lines {a['first']}–{a['last']} at {a['commit'][:12]}:\n{a['text']}"
        messages.append(header + "\n" + m["body"].replace("\r\n", "\n").strip())
    thread = "\n\n---\n\n".join(messages)
    return (
        "You are the next editor on this NetworkX pull request. Submit the production-method "
        "change you would make at this handoff, taking the issue, current implementation and "
        "review into account. You have one submission. Preserve the rest of the module.\n\n"
        f"Issue #{public['issue']}: {public['title']}\n{public['body']}\n\n"
        f"Current method in {public['path']}, class PlanarEmbedding(DiGraph). "
        "The module imports deepcopy from copy and networkx as nx.\n\n"
        + public["method"] + "\n\nReview at handoff (chronological)\n\n" + thread
        + "\n\nReturn the complete replacement def to_undirected in the JSON answer string, "
        "including its docstring and body, without Markdown fences. You can return UNCHANGED "
        "if this method should stay as written."
    ).replace("\r\n", "\n")


def schedule():
    rng = random.Random(SEED)
    orders = list(itertools.permutations(ARMS))
    rng.shuffle(orders)
    extra = rng.sample(orders, 2)
    orders.extend(extra)
    rng.shuffle(orders)
    return [dict(id=f"b{block:02}-{arm}", block=block, arm=arm)
            for block, order in enumerate(orders, 1) for arm in order]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    if args.freeze and (OUT / "freeze.json").exists():
        parser.error("freeze already exists")
    public = public_inputs() if args.freeze else read(OUT / "public.json")
    packets = {arm: render(public, arm) for arm in ARMS}
    freeze = dict(start=START, archive_sha256=ARCHIVE_SHA, module_sha256=SOURCE_SHA, cutoff=CUTOFF,
                  schedule_seed=SEED, schedule=schedule(), packets={
                      arm: dict(sha256=sha(prompt.encode()), bytes=len(prompt.encode()))
                      for arm, prompt in packets.items()})
    if args.freeze:
        write_json(OUT / "public.json", public)
        for arm, prompt in packets.items():
            (OUT / (arm + ".txt")).write_bytes(prompt.encode())
        write_json(OUT / "freeze.json", freeze)
    elif freeze != read(OUT / "freeze.json") or any(
            (OUT / (arm + ".txt")).read_bytes() != prompt.encode() for arm, prompt in packets.items()):
        raise ValueError("sealed inputs differ")
    print(freeze["packets"])


if __name__ == "__main__":
    main()

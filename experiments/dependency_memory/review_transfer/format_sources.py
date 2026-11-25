"""Fetch only the public historical sources needed for the formatting comparisons."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from zipfile import ZipFile

from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.sources import members, pinned
from .blobs import fetch
from .capture import public_text, unpack
from .frame import OUT

CASES = {
    "click-2365": ("Choice", "get_metavar", 1614987153),
    "sympy-28696": ("LatexPrinter", "_print_Pow", 2598421170),
}


def selected():
    return {r["task"]["id"]:r for r in unpack(OUT/"discussions.json.gz") if r["task"]["id"] in CASES}


def revisions(case, row):
    final = CASES[case][2]
    decision, = [m for m in row["messages"] if m["id"] == final]
    cutoff = max(decision["published"], decision["edited"] or decision["published"])
    if case == "click-2365":
        history = read(OUT/"original-click.json")["nodes"]
        change, = [c for c in history if c["messageHeadline"] == "Revert inconsistent choice metavar formatting"]
        start, = change["parents"]["nodes"]
        assert start["committedDate"] < cutoff < change["committedDate"]
        return cutoff, start["oid"], change["oid"]
    events = read(OUT/"formatting-history.json")[case]["pushes"]
    before = max((e for e in events if e["createdAt"] < cutoff), key=lambda e:e["createdAt"])
    after = min((e for e in events if e["createdAt"] > cutoff), key=lambda e:e["createdAt"])
    assert before["afterCommit"]["oid"] == decision["commit"] == after["beforeCommit"]["oid"]
    return cutoff, decision["commit"], after["afterCommit"]["oid"]


def prepare(item):
    case, row = item
    task = row["task"]
    cutoff, start, after = revisions(case, row)
    issue = row["issue_text"]
    assert issue["createdAt"] <= cutoff and (not issue["lastEditedAt"] or issue["lastEditedAt"] <= cutoff)
    messages = [dict(m) for m in row["messages"] if public_text(m, cutoff)]
    assert messages[-1]["id"] == CASES[case][2]
    pins = {}
    for label, rev in (("start",start),("next",after)):
        path = pinned(dict(task, revision=rev), "revision")
        with ZipFile(path) as archive:
            entries = members(archive)
            source = archive.read(entries[task["file"]])
            test = archive.read(entries[task["tests"][0]])
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream,"sha256").hexdigest()
        pins[label] = dict(commit=rev, archive_sha256=digest, source_sha256=sha(source), test_sha256=sha(test))
    pairs = list(dict.fromkeys((m["commit"],m["path"]) for m in messages if m["kind"] == "inline"))
    blobs = dict(zip(pairs, fetch(task["repo"], pairs))) if pairs else {}
    for m in messages:
        if m["kind"] == "inline":
            blob = blobs[m["commit"],m["path"]]
            lo, hi = m["start"] or m["line"], m["line"]
            assert lo and hi and lo <= hi
            m["anchor"] = {"commit":m["commit"], "path":m["path"], "line":hi, "start":lo, "oid":blob["oid"],
                           "text":"\n".join(blob["text"].splitlines()[lo-1:hi])}
    return case, dict(cutoff=cutoff, pins=pins, messages=messages, issue=issue, repo=task["repo"],
                      path=task["file"], test=task["tests"][0])


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=2) as pool:
        data = dict(pool.map(prepare, selected().items()))
    target = OUT/"formatting-sources.json"
    if target.exists():
        assert read(target) == data
    else:
        save(target, data)
    print([(k,len(v["messages"])) for k,v in data.items()])

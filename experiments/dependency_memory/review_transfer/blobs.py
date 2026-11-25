"""Fetch immutable Git blobs and retain their Git identity, byte length and content digest."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json

from ..repair_check_pilot.intake import query, read, save, sha
from .capture import pack, unpack
from .frame import OUT, WORK


def fetch(repo_name, requests):
    owner, repo = repo_name.split("/")
    fields = []
    for i, (rev, path) in enumerate(requests):
        expr = json.dumps(rev + ":" + path)
        fields.append(f"b{i}:object(expression:{expr}){{... on Blob{{oid byteSize isTruncated text}}}}")
    doc = "query($owner:String!,$repo:String!){repository(owner:$owner,name:$repo){"+" ".join(fields)+"}}"
    data = query(doc, owner=owner, repo=repo)["repository"]
    output = []
    for i, (rev, path) in enumerate(requests):
        blob = data[f"b{i}"]
        if blob is None:
            output.append(None)
            continue
        raw = blob["text"].encode("utf8")
        oid = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if blob["isTruncated"] or len(raw) != blob["byteSize"] or oid != blob["oid"]:
            raise ValueError(f"truncated or nonliteral blob: {repo_name} {rev} {path}")
        output.append(dict(commit=rev, path=path, oid=oid, sha256=sha(raw), text=blob["text"]))
    return output


def test_sources(row):
    task = row["task"]
    target = WORK/"test-blobs"/(task["id"]+".json.gz")
    if target.exists():
        return
    pairs = [(task[revision], p) for p in task["tests"] for revision in ("base", "head")]
    blobs = fetch(task["repo"], pairs)
    files = {p: {"base": blobs[2*i], "head": blobs[2*i+1]} for i,p in enumerate(task["tests"])}
    target.parent.mkdir(exist_ok=True, parents=True)
    pack(target, files)


def original_click():
    # Walk the original head's ancestry with a path/date filter. The pre-rebase
    # PR head contains unrelated mainline merges sorted ahead of these commits.
    old = read(OUT/"formatting-history.json")["click-2365"]["pushes"][-1]["beforeCommit"]["oid"]
    doc = """query($rev:GitObjectID!){repository(owner:"pallets",name:"click"){
      object(oid:$rev){... on Commit{history(first:100,path:"src/click/types.py",
      since:"2023-06-30T17:54:14Z",until:"2023-07-12T00:00:00Z"){pageInfo{hasNextPage}
      nodes{oid committedDate messageHeadline parents(first:2){nodes{oid committedDate messageHeadline}}}}}}}}"""
    data = query(doc, rev=old)["repository"]["object"]["history"]
    if data["pageInfo"]["hasNextPage"]:
        raise ValueError("incomplete original Click history")
    path = OUT/"original-click.json"
    if path.exists() and read(path) != data:
        raise ValueError("original Click history changed")
    if not path.exists():
        save(path, data)
    print("original Click commits", [(r["committedDate"], r["messageHeadline"]) for r in data["nodes"]], flush=True)


if __name__ == "__main__":
    original_click()
    rows = unpack(OUT/"discussions.json.gz")
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(test_sources, rows))
    print("verified immutable test files for", len(rows), "PRs")

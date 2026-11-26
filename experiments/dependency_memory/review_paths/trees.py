"""Check a fixed subset of Gerrit file deltas using the underlying Git tree objects."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1
from urllib.parse import quote

from .capture import public_json
from .records import CACHE, OUT, PROJECTS, read, save


def tree_hash(entries):
    def sortkey(row):
        return row[0].encode() + (b"/" if row[1] == 0o40000 else b"")
    payload = b"".join(format(mode,"o").encode() + b" " + name.encode() + b"\0" + bytes.fromhex(digest)
                       for name, mode, digest in sorted(entries,key=sortkey))
    return sha1(b"tree " + str(len(payload)).encode() + b"\0" + payload).hexdigest()


def differences(old, new, lookup):
    changed = set()
    def walk(prefix, left, right):
        if left == right:
            return
        a = {name:(mode,oid) for name,mode,oid in lookup(prefix,left,0)} if left else {}
        b = {name:(mode,oid) for name,mode,oid in lookup(prefix,right,1)} if right else {}
        for name in a.keys() | b.keys():
            before, after = a.get(name), b.get(name)
            if before == after:
                continue
            path = prefix + name
            old_tree = before is not None and before[0] == 0o40000
            new_tree = after is not None and after[0] == 0o40000
            if old_tree or new_tree:
                walk(path+"/", before[1] if old_tree else None, after[1] if new_tree else None)
            if (before is not None and not old_tree) or (after is not None and not new_tree):
                changed.add(path)
    walk("",old,new)
    return sorted(changed)


def expected_changes(files):
    paths = {p for p in files if not p.startswith("/")}
    paths.update(row["old_path"] for row in files.values() if row.get("status") == "R")
    return sorted(paths)


def chosen(out):
    frames, outcomes, preds = (read(out/(stage+".json.gz")) for stage in ("frame","after","predictions"))
    for p, fr in frames.items():
        picked = [c for c in fr["changes"] if outcomes[p][str(c["change"])]["disposition"]=="scored"][:2]
        for c in picked:
            key = str(c["change"])
            rev = preds[p][key]["revision"]
            revs = {r["number"]:r for r in c["revisions"]}
            yield p, c["change"], [revs[rev],revs[rev+1]], outcomes[p][key]["files"]


def fetch_case(job, cache):
    project, number, revisions, files = job
    dest = cache / project / f"tree-{number}.json.gz"
    if dest.exists():
        return read(dest)
    host, repo = PROJECTS[project]
    url = f"https://{host}.googlesource.com/{repo}/+/"
    roots, commits, objects, receipts = [], [], {}, []
    for r in revisions:
        body, receipt = public_json(url+r["sha"]+"?format=JSON")
        assert body["commit"] == r["sha"] and body["parents"] == r["parents"]
        roots.append(body["tree"])
        commits.append({"sha":body["commit"],"parents":body["parents"],"tree":body["tree"]})
        receipts.append(receipt)
    def lookup(prefix, oid, side):
        if oid not in objects:
            endpoint = url+revisions[side]["sha"]+"/"+quote(prefix, safe="/")+"?format=JSON"
            body, rec = public_json(endpoint)
            entries = [[e["name"],e["mode"],e["id"]] for e in body["entries"]]
            if body["id"] != oid or tree_hash(entries) != oid:
                raise ValueError(f"Git tree hash mismatch at {endpoint}")
            objects[oid] = entries
            receipts.append(rec)
        return objects[oid]
    observed = differences(*roots,lookup)
    data = {"project":project,"change":number,"commits":commits,"trees":objects,"changed":observed,
            "matches_gerrit":observed==expected_changes(files),"receipts":receipts}
    save(dest,data)
    return data


def verify(out):
    saved = read(out/"trees.json.gz")
    jobs = list(chosen(out))
    assert len(saved) == len(jobs)
    matches = 0
    for row,(proj,num,revs,files) in zip(saved,jobs,strict=True):
        assert (row["project"],row["change"]) == (proj,num)
        assert [(c["sha"],c["parents"]) for c in row["commits"]] == [(r["sha"],r["parents"]) for r in revs]
        assert all(tree_hash(entries)==key for key,entries in row["trees"].items())
        changes = differences(*(c["tree"] for c in row["commits"]),lambda prefix,oid,side:row["trees"][oid])
        assert changes == row["changed"]
        match = changes == expected_changes(files)
        assert match == row["matches_gerrit"]
        matches += int(match)
    return {"inspected":len(jobs),"matching":matches}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch",action="store_true")
    p.add_argument("--period",choices=["february","june"],default="february")
    args = p.parse_args()
    out = OUT if args.period == "february" else OUT/"june"
    if args.fetch:
        with ThreadPoolExecutor(max_workers=2) as pool:
            records = list(pool.map(lambda j:fetch_case(j,CACHE/"gitiles"/args.period),chosen(out)))
        save(out/"trees.json.gz",records)
    print(verify(out))

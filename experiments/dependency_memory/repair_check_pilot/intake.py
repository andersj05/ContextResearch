"""Read public issue metadata and immutable source archives. No code is executed."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import time
from urllib.request import Request, urlopen
import zipfile

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[2]
WORK = ROOT / "build/repair-check-pilot"
OUT = PACKAGE.parent / "results/repair_check_pilot_2026-11-23"
PROJECTS = {"arrow-py/arrow": "arrow", "lepture/mistune": "mistune",
            "pyparsing/pyparsing": "pyparsing", "Textualize/rich": "rich",
            "PyCQA/isort": "isort", "tqdm/tqdm": "tqdm"}
ISSUE_FIELDS = "number title body createdAt lastEditedAt repository{nameWithOwner}"
FIND = """query($q:String!, $after:String){search(query:$q,type:ISSUE,first:25,after:$after){
pageInfo{endCursor hasNextPage} nodes{... on PullRequest{number title body createdAt mergedAt
mergeCommit{oid parents(first:1){nodes{oid}}} files(first:100){totalCount nodes{path additions deletions changeType}}
closingIssuesReferences(first:10){nodes{ISSUE_FIELDS}}}}}}""".replace("ISSUE_FIELDS", ISSUE_FIELDS)
GET_ISSUE = ("query($owner:String!,$repo:String!,$num:Int!){repository(owner:$owner,name:$repo)"
             "{issueOrPullRequest(number:$num){... on Issue{"+ISSUE_FIELDS+"}}}}")
RISK = re.compile(r"\b(?:cve[- ]?\d+|security|exploit(?:ation)?|vulnerabilit\w*|redos|denial.of.service|malicious|attack(?:er)?|xss|injection attack|catastrophic backtracking|infinite loop|out.of.memory|memory exhaustion|hangs?(?: indefinitely| forever))\b", re.I)
LINK = re.compile(r"\b(?:fix(?:es|ed)?|clos(?:e|es|ed)|resolv(?:e|es|ed))\s*:?\s*(?:https://github\.com/([\w.-]+/[\w.-]+)/issues/|([\w.-]+/[\w.-]+))?#(\d+)", re.I)


def read(path):
    return json.loads(Path(path).read_bytes())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".writing")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=True)+"\n", encoding="utf8", newline="\n")
    temp.replace(path)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def query(document, **values):
    args = ["gh", "api", "graphql", "-f", "query="+document]
    for key, value in values.items():
        if value is not None:
            args.extend(["-F" if isinstance(value, int) else "-f", f"{key}={value}"])
    for n in range(3):
        p = subprocess.run(args, capture_output=True, timeout=90)
        if p.returncode == 0:
            return json.loads(p.stdout)["data"]
        if n < 2:
            time.sleep(2 ** n)
    raise RuntimeError(p.stderr.decode(errors="replace")[:450])


def collect(repo):
    package = PROJECTS[repo]
    folder = WORK / "metadata" / package
    folder.mkdir(parents=True, exist_ok=True)
    cursor = None
    all_rows = []
    for page in range(8):
        path = folder / f"{page}.json"
        if not path.exists():
            reply = query(FIND, q=f"repo:{repo} is:pr is:merged merged:2018-01-01..2024-12-31 sort:created-desc", after=cursor)
            save(path, reply["search"])
        data = read(path)
        all_rows.extend(data["nodes"])
        cursor = data["pageInfo"]["endCursor"]
        if not data["pageInfo"]["hasNextPage"]:
            break
    rows = sorted(all_rows, key=lambda x: (x["createdAt"],x["number"]), reverse=True)
    seen = set()
    audit = []
    for pr in rows:
        files = pr["files"]["nodes"]
        paths = [f["path"] for f in files]
        def test_path(p):
            return any(s in ("tests","test","testing") for s in PurePosixPath(p).parts[:-1])
        prod = [f for f in files if f["path"].endswith(".py") and not test_path(f["path"])
                and (f["path"].startswith((package+"/", "src/"+package+"/")) or f["path"]==package+".py")]
        tests = [p for p in paths if test_path(p) and p.endswith(".py") and
                 (PurePosixPath(p).name.startswith("test") or PurePosixPath(p).name.endswith("_test.py"))]
        entry = {"pr":pr["number"], "created":pr["createdAt"]}
        audit.append(entry)
        reason = None
        if pr["files"]["totalCount"]!=len(files) or len(prod)!=1 or prod[0]["changeType"]!="MODIFIED":
            reason = "production scope"
        elif prod[0]["additions"]+prod[0]["deletions"]>80 or not tests:
            reason = "patch size or Python tests"
        elif RISK.search(pr["title"]+" "+(pr["body"] or "")):
            reason = "outside ordinary functional repair"
        if reason:
            entry["reason"] = reason
            continue
        issues = {i["number"]:i for i in pr["closingIssuesReferences"]["nodes"] if i["repository"]["nameWithOwner"].lower()==repo.lower()}
        text = re.sub(rf"https://github\.com/{re.escape(repo)}/issues/(\d+)",r"#\1",pr["title"]+"\n"+(pr["body"] or ""), flags=re.I)
        for owner1, owner2, num in LINK.findall(text):
            if (owner1 or owner2 or repo).lower()!=repo.lower() or int(num) in issues:
                continue
            ip = folder / f"issue-{num}.json"
            if not ip.exists():
                owner,name = repo.split("/")
                try:
                    value=query(GET_ISSUE,owner=owner,repo=name,num=int(num))["repository"]["issueOrPullRequest"]
                except RuntimeError as error:
                    if "Could not resolve" not in str(error): raise
                    value=None
                save(ip,value)
            issue = read(ip)
            if issue:
                issues[int(num)] = issue
        if len(issues)!=1:
            entry["reason"]="requires one linked issue"
            continue
        issue = next(iter(issues.values()))
        if (not (issue["body"] or "").strip() or issue["createdAt"] >= pr["createdAt"] or
                (issue["lastEditedAt"] and issue["lastEditedAt"] >= pr["createdAt"]) or issue["number"] in seen):
            entry["reason"]="issue chronology, duplicate or empty"
            continue
        if (RISK.search(issue["title"]+" "+issue["body"]) or
                re.search(r"control codes|terminal escape injection",issue["title"],re.I) or
                re.search(r"(?m)^diff --git |^@@ -\d",issue["body"])):
            entry["reason"]="outside ordinary functional report or contains patch"
            continue
        seen.add(issue["number"])
        entry.update(reason="metadata eligible", repo=repo, package=package, issue=issue["number"],
                     title=issue["title"], body=issue["body"], issue_created=issue["createdAt"], issue_edited=issue["lastEditedAt"],
                     base=pr["mergeCommit"]["parents"]["nodes"][0]["oid"], head=pr["mergeCommit"]["oid"],
                     file=prod[0]["path"], tests=tests, assets=[p for p in paths if test_path(p)])
    save(folder/"pool.json",audit)
    return package,len(rows),sum(e["reason"]=="metadata eligible" for e in audit)


def sources(task):
    for rev in ("base","head"):
        oid = task[rev]
        folder = WORK/"sources"/oid
        marker = folder/".study-ready"
        if marker.is_file():
            continue
        dest = WORK/"zips"/(oid+".zip")
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.is_file():
            url=f"https://codeload.github.com/{task['repo']}/zip/{oid}"
            for attempt in range(3):
                try:
                    with urlopen(Request(url,headers={"User-Agent":"ContextResearch-pilot"}),timeout=90) as response:
                        payload=response.read(80_000_001)
                    if len(payload)>80_000_000:
                        raise ValueError("archive too large")
                    dest.write_bytes(payload)
                    break
                except OSError:
                    if attempt==2: raise
                    time.sleep(2**attempt)
        with zipfile.ZipFile(dest) as archive:
            for item in archive.infolist():
                parts=PurePosixPath(item.filename).parts[1:]
                if not parts or item.is_dir(): continue
                target=folder.joinpath(*parts).resolve()
                if not target.is_relative_to(folder.resolve()) or any(":" in part or "\\" in part for part in parts):
                    raise ValueError("archive path")
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(archive.read(item))
        marker.write_text(sha(dest.read_bytes()),encoding="ascii")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=("pool","sources"))
    parser.add_argument("--count",type=int,default=5)
    opts=parser.parse_args()
    if opts.action=="pool":
        with ThreadPoolExecutor(max_workers=3) as pool:
            for item in pool.map(collect,PROJECTS): print(*item,flush=True)
    else:
        for mod in PROJECTS.values():
            pool=read(WORK/"metadata"/mod/"pool.json")
            for row in [r for r in pool if r["reason"]=="metadata eligible"][:opts.count]:
                sources(row)
                print(mod,row["pr"],flush=True)

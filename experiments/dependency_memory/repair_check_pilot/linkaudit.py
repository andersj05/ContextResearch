"""Assess raw, visible, and native PR issue references on predeclared samples."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import re

from .intake import OUT, PROJECTS, WORK, LINK, query, read, save, sha

ADDED=("psf/black","pallets/flask","pandas-dev/pandas","python-attrs/attrs")
FIELDS="""query($q:String!,$after:String){search(query:$q,type:ISSUE,first:50,after:$after){
 pageInfo{endCursor hasNextPage} nodes{... on PullRequest{number title body createdAt mergedAt
 closingIssuesReferences(first:100){totalCount nodes{number repository{nameWithOwner}}}}}}}"""
COMMENT=re.compile(r"<!--.*?(?:-->|\Z)",re.S)


def mentions(text,repo):
    normalized=re.sub(rf"https://github\.com/{re.escape(repo)}/issues/(\d+)",r"#\1",text,flags=re.I)
    return [{"number":int(m.group(3)),"example":m.group(0)[:120]} for m in LINK.finditer(normalized)
            if (m.group(1) or m.group(2) or repo).lower()==repo.lower()]


def evidence(pr,repo):
    text=pr["title"]+"\n"+(pr["body"] or "")
    visible={v["number"] for v in mentions(COMMENT.sub(" ",text),repo)}
    raw={v["number"] for v in mentions(text,repo)}
    n=pr["closingIssuesReferences"]
    if ("totalCount" in n and n["totalCount"]!=len(n["nodes"])) or ("totalCount" not in n and len(n["nodes"])==10):
        raise ValueError("Native references need pagination")
    native={i["number"] for i in n["nodes"] if i["repository"]["nameWithOwner"].lower()==repo.lower()}
    # Store only matching clauses, preserving whether they were inside a comment.
    excerpts=[]
    last=0
    for block in COMMENT.finditer(text):
        excerpts.extend([False,v["example"]] for v in mentions(text[last:block.start()],repo))
        excerpts.extend([True,v["example"]] for v in mentions(block.group(),repo))
        last=block.end()
    excerpts.extend([False,v["example"]] for v in mentions(text[last:],repo))
    return {"pr":pr["number"],"created":pr["createdAt"],"merged":pr["mergedAt"],"text_sha256":sha(text.encode()),
            "native":sorted(native),"raw":sorted(raw),"visible":sorted(visible),"clauses":excerpts}


def temporal(repo):
    folder=WORK/"link-transfer"/repo.replace("/","__")
    cursor=None
    rows=[]
    for page in range(2):
        p=folder/f"{page}.json"
        if not p.exists():
            result=query(FIELDS,q=f"repo:{repo} is:pr is:merged merged:2025-01-01..2025-12-31 sort:created-desc",after=cursor)
            save(p,result["search"])
        batch=read(p)
        rows.extend(batch["nodes"])
        cursor=batch["pageInfo"]["endCursor"]
        if not batch["pageInfo"]["hasNextPage"]: break
    return repo,[evidence(pr,repo) for pr in rows]


def build():
    initial={}
    for repo,mod in PROJECTS.items():
        folder=WORK/"metadata"/mod
        raw=[p for f in sorted(folder.glob("[0-9]*.json")) for p in read(f)["nodes"]]
        initial[repo]=[evidence(pr,repo) for pr in raw]
    with ThreadPoolExecutor(max_workers=3) as pool: transfer=dict(pool.map(temporal,[*PROJECTS,*ADDED]))
    groups={"development":initial,"same_repos_2025":{r:transfer[r] for r in PROJECTS},
            "new_repos_2025":{r:transfer[r] for r in ADDED}}
    path=OUT/"link-evidence.json.gz"
    with path.open("xb") as stream: stream.write(gzip.compress(json.dumps(groups,ensure_ascii=True).encode(),mtime=0))


def summarize():
    groups=json.loads(gzip.decompress((OUT/"link-evidence.json.gz").read_bytes()))
    report={}
    for group,repos in groups.items():
        totals=Counter()
        targets=Counter()
        per_repo={}
        for repo,rows in repos.items():
            counts=Counter()
            local=set()
            for r in rows:
                raw,visible,native=(set(r[k]) for k in ("raw","visible","native"))
                projected=[(hidden,v["number"]) for hidden,clause in r["clauses"] for v in mentions(clause,repo)]
                if (set(n for _,n in projected)!=raw or set(n for hidden,n in projected if not hidden)!=visible):
                    raise ValueError("Projection mismatch "+repo+str(r["pr"]))
                lost=(raw|native)-(visible|native)
                counts.update(prs=1,raw_native_pairs=len(raw|native),visible_native_pairs=len(visible|native),
                              lost_pairs=len(lost),affected_prs=int(bool(lost)),native_pairs=len(native),
                              raw_text_pairs=len(raw),raw_text_native_pairs=len(raw&native),
                              comment_only_native_pairs=len((raw-visible)&native))
                for n in lost:
                    local.add(n)
                    targets[repo+"#"+str(n)]+=1
            per_repo[repo]={**counts,"unique_lost_targets":len(local)}
            totals.update(counts)
        report[group]={"total":{**totals,"unique_lost_targets":len(targets)},"repositories":per_repo,
                       "lost_target_frequency":dict(targets)}
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["fetch","score"])
    arg=p.parse_args()
    if arg.action=="fetch": build()
    else:
        result=summarize()
        save(OUT/"link-audit.json",result)
        print({g:r["total"] for g,r in result.items()})

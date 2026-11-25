"""Read pinned public PR metadata and discussions. Do not retrieve test diffs in this pass."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import json

from ..repair_check_pilot.intake import query, read, save, sha
from .frame import OUT, WORK, tasks

QUERY = """
query($owner:String!,$repo:String!,$num:Int!,$issue:Int!){repository(owner:$owner,name:$repo){
 issue(number:$issue){number title body createdAt lastEditedAt url comments(first:100){totalCount nodes{
  databaseId url createdAt lastEditedAt body author{login __typename}}}}
 pullRequest(number:$num){number url mergedAt createdAt lastEditedAt title body author{login}
  mergeCommit{oid} comments(first:100){totalCount nodes{databaseId url createdAt lastEditedAt body author{login __typename}}}
  commits(first:100){totalCount nodes{commit{oid committedDate parents(first:1){nodes{oid}}}}}
  reviews(first:100){totalCount nodes{databaseId url submittedAt lastEditedAt body author{login __typename} commit{oid}
   comments(first:100){totalCount nodes{databaseId url createdAt lastEditedAt body author{login __typename}
     originalCommit{oid} path originalLine originalStartLine}}}}}}}
"""


def pack(path, data):
    raw = json.dumps(data, ensure_ascii=True, separators=(",", ":")).encode()
    with path.open("xb") as out:
        out.write(gzip.compress(raw, mtime=0))


def unpack(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def nodes(group):
    if len(group["nodes"]) != group["totalCount"]:
        raise ValueError("incomplete public connection")
    return group["nodes"]


def message(m, kind, published, **extra):
    author = m.get("author") or {}
    body = m["body"] or ""
    return dict(kind=kind, id=m["databaseId"], author=author.get("login"), account=author.get("__typename"),
                published=published, created=m.get("createdAt", published), edited=m["lastEditedAt"],
                body=body, sha256=sha(body.encode()), url=m["url"], **extra)


def public_text(m, cutoff):
    return (m["author"] and m["account"] != "Bot" and m["author"] != "sympy-bot"
            and not m["author"].endswith("[bot]") and m["published"] and m["published"] <= cutoff
            and (not m["edited"] or m["edited"] <= cutoff) and m["body"].strip())


def capture(task):
    path = WORK/"metadata"/(task["id"]+".json")
    if not path.exists():
        owner, repo = task["repo"].split("/")
        save(path, query(QUERY, owner=owner, repo=repo, num=task["pr"], issue=task["issue"])["repository"])
    raw=read(path)
    pr, issue = raw["pullRequest"], raw["issue"]
    if pr["mergeCommit"]["oid"] != task["head"] or issue["number"] != task["issue"]:
        raise ValueError("source pin or linked issue changed")
    discussion = [message(m,"conversation",m["createdAt"]) for m in nodes(pr["comments"])]
    for rev in nodes(pr["reviews"]):
        if not rev["submittedAt"]:
            continue
        discussion.append(message(rev,"review",rev["submittedAt"],commit=(rev["commit"] or {}).get("oid")))
        for m in nodes(rev["comments"]):
            # Replies to already published comments can be posted after the review.
            discussion.append(message(m,"inline",max(rev["submittedAt"],m["createdAt"]),review=rev["databaseId"],
                commit=(m["originalCommit"] or {}).get("oid"),path=m["path"],line=m["originalLine"],start=m["originalStartLine"]))
    chronology=lambda m:(m["published"],m["created"],m["id"])
    discussion.sort(key=chronology)
    issue_comments = [message(m,"issue",m["createdAt"]) for m in nodes(issue["comments"])]
    commits=[dict(sha=c["commit"]["oid"], date=c["commit"]["committedDate"],
                  parent=c["commit"]["parents"]["nodes"][0]["oid"]) for c in nodes(pr["commits"])]
    return dict(task=task, author=pr["author"]["login"], merged=pr["mergedAt"], url=pr["url"],
                pr_text={k:pr[k] for k in ("title","body","createdAt","lastEditedAt")},
                issue_text={k:issue[k] for k in ("title","body","createdAt","lastEditedAt","url")},
                issue_comments=issue_comments, messages=discussion, commits=commits)


if __name__ == "__main__":
    path=OUT/"discussions.json.gz"
    if path.exists():
        raise FileExistsError(path)
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(capture,tasks()))
    pack(path,rows)
    print(len(rows),"complete PR histories")

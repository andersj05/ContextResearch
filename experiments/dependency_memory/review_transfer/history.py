"""Resolve review anchors and pre-rebase histories for the two observed formatting decisions."""
from ..repair_check_pilot.intake import query, read, save
from .capture import nodes, unpack
from .frame import OUT

COMMIT = "oid authoredDate committedDate messageHeadline parents(first:1){nodes{oid}}"
HISTORY = "oid history(first:16){nodes{" + COMMIT + "}}"
EVENTS = """
query($owner:String!,$repo:String!,$num:Int!){repository(owner:$owner,name:$repo){
 pullRequest(number:$num){timelineItems(first:100,itemTypes:[HEAD_REF_FORCE_PUSHED_EVENT]){
 totalCount pageInfo{hasNextPage} nodes{__typename ... on HeadRefForcePushedEvent{createdAt beforeCommit{HISTORY} afterCommit{oid}}}}
 commits(first:100){totalCount nodes{commit{COMMIT}}}}}}
""".replace("HISTORY", HISTORY).replace("COMMIT", COMMIT)


def main():
    rows = unpack(OUT / "discussions.json.gz")
    output = {}
    for row in rows:
        task = row["task"]
        if task["id"] not in ("click-2365", "sympy-28696"):
            continue
        owner, repo = task["repo"].split("/")
        pr = query(EVENTS, owner=owner, repo=repo, num=task["pr"])["repository"]["pullRequest"]
        timeline = pr["timelineItems"]
        if timeline["pageInfo"]["hasNextPage"] or any(
                n["__typename"] != "HeadRefForcePushedEvent" for n in timeline["nodes"]):
            raise ValueError("incomplete force-push timeline")
        output[task["id"]] = {"pushes": timeline["nodes"], "timeline_reported_count": timeline["totalCount"],
                              "final_commits": [n["commit"] for n in nodes(pr["commits"])]}
    path = OUT / "formatting-history.json"
    if path.exists() and read(path) != output:
        raise ValueError("historical response differs from the archived response")
    if not path.exists():
        save(path, output)
    for name, row in output.items():
        print(name, len(row["pushes"]), "force pushes,", len(row["final_commits"]), "final commits")


if __name__ == "__main__":
    main()

"""Read the frozen public GitHub frame and screen issue identities before dispatch."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import PurePosixPath
import re

from ..repair_check_pilot import intake
from ..repair_check_pilot.linkaudit import COMMENT, evidence

PACKAGE = intake.PACKAGE.parent / "trace_repair"
WORK = intake.ROOT / "build/trace-repair-20261124"
OUT = PACKAGE.parent / "results/trace_repair_2026-11-24"
PROJECTS = {"sympy/sympy": "sympy", "networkx/networkx": "networkx", "pallets/click": "click",
            "python-babel/babel": "babel", "more-itertools/more-itertools": "more_itertools",
            "pypa/packaging": "packaging", "dateutil/dateutil": "dateutil", "lark-parser/lark": "lark"}
OUTSIDE = re.compile(r"\b(security|vulnerab\w*|exploit\w*|CVE|injection|XSS|ReDoS|DoS|"
                     r"malicious|untrusted|credential\w*|sandbox escape|path traversal|symlink|"
                     r"segfault|infinite (recursion|loop)|out.of.memory|arbitrary code|"
                     r"subprocess|shell completion|command injection|network request|traceback spoofing)\b", re.I)


def previous():
    base = PACKAGE.parent
    paths = [base / folder / "tasks.json" for folder in ("codex_workflow", "context_controller", "context_controller_v2")]
    for folder in ("decision_tools_fresh_2026-11-06", "native_tool_transfer_2026-11-08",
                   "mcp_policy_transfer_launch_2026-11-16"):
        paths.extend(p for p in (base / "results" / folder).glob("*tasks*.json"))
        paths.extend(p for p in (base / "results" / folder).glob("qualification/accepted.json"))
    old = base / "results/repair_check_pilot_2026-11-23"
    paths.extend((old / "intake.json", old / "corrected-row/intake.json"))
    exclusions = set()
    def scan(value):
        if isinstance(value, list):
            for item in value:
                scan(item)
        if not isinstance(value, dict):
            return
        repo = value.get("repo")
        if isinstance(repo, str):
            for k in ("pr", "issue", "base", "head", "merge"):
                if isinstance(value.get(k), (str, int)):
                    exclusions.add((repo.lower(), str(value[k])))
            for url in re.findall(r"github\.com/([\w.-]+/[\w.-]+)/(?:pull|issues)/(\d+)", str(value.get("url", ""))):
                exclusions.add((url[0].lower(), url[1]))
        for child in value.values():
            if isinstance(child, (list, dict)):
                scan(child)
    for path in paths:
        scan(intake.read(path))
    return exclusions


def tests(path):
    return bool({"test", "tests", "testing"} & set(PurePosixPath(path).parts[:-1]))


def screened(pr, repo, package, folder, excluded):
    files = pr["files"]
    paths = [f["path"] for f in files["nodes"]]
    production = [f for f in files["nodes"] if f["path"].endswith(".py") and not tests(f["path"])
                  and f["path"].startswith((package + "/", "src/" + package + "/"))]
    changed_tests = [p for p in paths if tests(p) and p.endswith(".py")
                     and (PurePosixPath(p).name.startswith("test") or PurePosixPath(p).name.endswith("_test.py"))]
    if files["totalCount"] != len(paths) or len(production) != 1 or not changed_tests:
        return "production or test scope", None
    f = production[0]
    if f["changeType"] != "MODIFIED" or f["additions"] + f["deletions"] > 100:
        return "production change", None
    visible = COMMENT.sub(" ", pr["title"] + "\n" + (pr["body"] or ""))
    if OUTSIDE.search(visible) or intake.RISK.search(visible):
        return "outside functional scope", None
    linked = evidence(pr, repo)
    ids = set(linked["native"]) | set(linked["visible"])
    if len(ids) != 1:
        return "requires one linked issue", None
    number, = ids
    matches = [i for i in pr["closingIssuesReferences"]["nodes"] if i["number"] == number
               and i["repository"]["nameWithOwner"].lower() == repo.lower()]
    if not matches:
        dest = folder / f"issue-{number}.json"
        if not dest.exists():
            owner, name = repo.split("/")
            response = intake.query(intake.GET_ISSUE, owner=owner, repo=name, num=number)
            intake.save(dest, response["repository"]["issueOrPullRequest"])
        issue = intake.read(dest)
    else:
        issue = matches[0]
    if not issue or not issue.get("body") or issue["createdAt"] >= pr["createdAt"] or (
        issue["lastEditedAt"] and issue["lastEditedAt"] >= pr["createdAt"]
    ):
        return "missing or late issue text", None
    body = COMMENT.sub(" ", issue["body"]).strip()
    content = issue["title"] + "\n" + body
    if (OUTSIDE.search(content) or intake.RISK.search(content) or re.search(r"(?m)^diff --git |^@@ -\d", body)
            or not body or len(content.encode()) > 18000):
        return "out of scope or unfit public report", None
    ref = pr["mergeCommit"]
    if not ref or not ref["parents"]["nodes"]:
        return "missing source pins", None
    pins = [ref["parents"]["nodes"][0]["oid"], ref["oid"]]
    if any((repo.lower(), str(v)) in excluded for v in (number, pr["number"], *pins)):
        return "previously allocated issue or pin", None
    return "candidate", {"id": f"{package}-{pr['number']}", "repo": repo, "package": package,
            "pr": pr["number"], "issue": number, "title": issue["title"], "body": body,
            "created": pr["createdAt"], "issue_created": issue["createdAt"], "issue_edited": issue["lastEditedAt"],
            "base": pins[0], "head": pins[1], "file": f["path"], "tests": changed_tests,
            "assets": [p for p in paths if tests(p)], "changed_paths": paths,
            "link": "native" if number in linked["native"] else "visible closing reference"}


def collect(repo):
    package = PROJECTS[repo]
    folder = WORK / "metadata" / package
    dest = folder / "screen.json"
    if dest.exists():
        return
    cursor = None
    frame = []
    query = f"repo:{repo} is:pr is:merged fix in:title merged:2024-01-01..2025-12-31 sort:created-desc"
    for page in range(4):
        path = folder / f"page-{page}.json"
        if not path.exists():
            intake.save(path, intake.query(intake.FIND, q=query, after=cursor)["search"])
        data = intake.read(path)
        frame.extend(data["nodes"])
        cursor = data["pageInfo"]["endCursor"]
        if not data["pageInfo"]["hasNextPage"]:
            break
    excluded = previous()
    rows = []
    for pr in sorted(frame, key=lambda p: (p["createdAt"], p["number"]), reverse=True):
        reason, task = screened(pr, repo, package, folder, excluded)
        if task:
            excluded.add((repo.lower(), str(task["issue"])))
        rows.append({"pr": pr["number"], "created": pr["createdAt"], "reason": reason, "task": task})
    intake.save(dest, {"repo": repo, "query": query, "rows": rows})
    print(package, len(rows), sum(r["task"] is not None for r in rows), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", choices=PROJECTS)
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(collect, [args.repo] if args.repo else PROJECTS))

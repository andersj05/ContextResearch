"""Verify submitted review text and its edit time against GitHub's GraphQL record."""
import argparse
from pathlib import Path

from ..repair_check_pilot.intake import query, read, save, sha
from .fetch import RESULT


def collect():
    selected = read(RESULT / "review-sources.json")
    groups = [("networkx/networkx", 7750, selected["merged"], selected["messages"])]
    groups.extend((r["repo"], r["pr"], r["merged"], r["messages"])
                  for r in read(RESULT / "transfer-screen.json")["rows"])
    fields = "reviews(first:100){totalCount nodes{databaseId submittedAt lastEditedAt body}}"
    aliases = []
    for i, (repo, number, _, _) in enumerate(groups):
        owner, name = repo.split("/")
        aliases.append(f'p{i}:repository(owner:"{owner}",name:"{name}")'
                       + "{pullRequest(number:" + str(number) + "){" + fields + "}}")
    data = query("query{" + "\n".join(aliases) + "}")
    results = []
    for i, (repo, number, merge, messages) in enumerate(groups):
        response = data[f"p{i}"]["pullRequest"]["reviews"]
        rows = {r["databaseId"]:r for r in response["nodes"]}
        expected = [m for m in messages if m["kind"] == "review"]
        if len(rows) != response["totalCount"] or set(rows) != {m["id"] for m in expected}:
            raise ValueError("Review ID coverage changed for " + repo + " " + str(number))
        for m in expected:
            item = rows[m["id"]]
            body = sha((item["body"] or "").encode())
            if body != m["body_sha256"] or item["submittedAt"] != m["created"]:
                raise ValueError(f"Review changed since retrieval: {m['url']}")
            results.append({"repo": repo, "pr": number, "id": m["id"], "body_sha256": body,
                            "submitted": item["submittedAt"], "last_edit": item["lastEditedAt"], "merged": merge})
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new output path")
    results = collect()
    save(args.output, results)
    print(len(results), "review body hashes and submission dates matched")
    print("Edits after merge:", [r["id"] for r in results if r["last_edit"] and r["last_edit"] > r["merged"]])

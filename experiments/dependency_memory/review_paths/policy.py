"""File-opening policies. Their only inputs are available at the handoff."""
from __future__ import annotations


def rankings(files: dict, comments: list[dict]) -> dict[str, list[str]]:
    churn = {path: row.get("lines_inserted", 0) + row.get("lines_deleted", 0)
             for path, row in files.items() if not path.startswith("/") and row.get("status") != "D"}
    diff = sorted(churn, key=lambda path: (-churn[path], path))
    latest = {}
    for row in comments:
        path = row["path"]
        if path in churn:
            latest[path] = max(latest.get(path, ""), row["updated"])
    # A review batch can publish several file comments at the same timestamp.
    anchors = sorted(latest)
    anchors.sort(key=latest.get, reverse=True)
    def fill(prefix):
        seen = set(prefix)
        return prefix + [path for path in diff if path not in seen]
    return {"diff": diff, "latest": fill(anchors[:1]), "review": fill(anchors), "anchors": anchors}


def split_misses(candidates, selected, target, budget):
    """Count missed target paths by what would be needed to recover them."""
    candidates, selected, target = map(set, (candidates, selected, target))
    if not selected <= candidates or len(selected) > budget or budget < 0:
        raise ValueError("selection violates its candidate set or budget")
    available = len(candidates & target)
    ceiling = min(budget, available)
    hits = len(selected & target)
    return {"outside_diff": len(target) - available, "over_budget": available - ceiling,
            "ordering": ceiling - hits, "hits": hits}

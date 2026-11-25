"""Frozen human adjudication of prospective exception requests in the 38-PR frame."""
from ..repair_check_pilot.intake import read, save
from .capture import public_text, unpack
from .frame import OUT

# The unit is an adopted review request. Issue reports and PR descriptions have
# separate timestamps and frequently describe a change that was already made.
BOUNDARY = {
    "sympy-27931": ("declined alternative", [2799939376, 2799940972],
                    "The author suggests changing Mul, explicitly declines that work, and the reviewer asks which operation actually raised."),
    "sympy-28157": ("implementation example", [2152028046],
                    "The proposed diff retains a domain failure while changing how supported inputs are constructed."),
    "sympy-28185": ("unresolved alternative", [3026425613, 2415594848, 2416153984],
                    "The author shows existing validation and later lists a point-load check as one of two interface options. The reviewer questions changing the interface."),
    "sympy-28227": ("validation mechanism", [2195731377, 2195766092],
                    "The issue suggests failure at construction. The PR description already reports ValueError. Review asks to replace attribute checks with a sympified class check."),
    "sympy-28231": ("PR description only", [3060451321, 3061906884],
                    "The description already reports TypeError for a small complex number. Both public discussion messages concern approval."),
    "sympy-28382": ("incidental error", [2327197075],
                    "A reviewer is surprised a redundant line works and asks to remove it."),
    "sympy-28405": ("avoid existing failure", [2352592579],
                    "The requested fix permits a previously failing empty-matrix operation."),
    "sympy-28664": ("non-error fallback", [],
                    "The discussion concerns recognizing a missing solution result and avoiding existing failure."),
    "sympy-28714": ("internal input conversion", [2599970920, 2600029538],
                    "The conversation concerns equation preprocessing and stricter internal coercion. It gives no adopted public exception requirement."),
}


def adjudications():
    rows = unpack(OUT / "discussions.json.gz")
    if [r["task"]["pr"] for r in rows] != [r["pr"] for r in read(OUT/"frame.json")["frame"]]:
        raise ValueError("review rows differ from frozen frame order")
    results = []
    for row in rows:
        task = row["task"]
        items = [m for m in row["messages"] if public_text(m, row["merged"])]
        reason, ids, note = BOUNDARY.get(task["id"], (
            "no prospective exception request" if items else "no eligible discussion", [],
            "No adopted request to raise for an identified public input in eligible review text."))
        assert set(ids) <= {m["id"] for m in items}
        results.append(dict(id=task["id"], n_messages=len(items), eligible=False, disposition=reason,
                            cited_message_ids=ids, note=note))
    return results


if __name__ == "__main__":
    result = adjudications()
    path = OUT/"review-judgments.json"
    if path.exists():
        assert read(path) == result
    else:
        save(path, result)
    print(len(result), "PRs,", sum(r["n_messages"] for r in result), "eligible discussion messages")

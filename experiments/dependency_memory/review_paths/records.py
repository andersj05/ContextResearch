"""Stable artifact encoding and the recorded review clock."""
import calendar
import gzip
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "experiments/dependency_memory/results/review_paths_2026-11-26"
CACHE = ROOT / "build/review-paths/capture"
PROJECTS = {"go": ("go", "go"), "dart": ("dart", "sdk"),
            "chromium": ("chromium", "chromium/src"), "gerrit": ("gerrit", "gerrit")}


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if read(path) != json.loads(json.dumps(data)):
            raise ValueError(f"Record already exists with different contents: {path}")
        return
    raw = (json.dumps(data, ensure_ascii=False, indent=None if path.suffix == ".gz" else 2,
                      sort_keys=True) + "\n").encode("utf-8")
    if path.suffix == ".gz":
        raw = gzip.compress(raw, mtime=0)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_bytes(raw)
    temp.replace(path)


def nano(value):
    whole, _, fraction = value.partition(".")
    seconds = calendar.timegm(datetime.strptime(whole, "%Y-%m-%d %H:%M:%S").timetuple())
    return seconds * 10**9 + int(fraction.ljust(9, "0"))


def handoff(change, comments):
    revs = sorted(change["revisions"], key=lambda r: r["number"])
    epochs = {r["number"]: (nano(r["created"]), nano(revs[i+1]["created"]) if i+1<len(revs) else None)
              for i, r in enumerate(revs)}
    eligible = []
    for row in comments:
        if (row["revision"] not in epochs or row["author"] in (None, change["owner"])
                or row["side"] != "REVISION" or row["auto"] or row["path"].startswith("/")):
            continue
        start, end = epochs[row["revision"]]
        t = nano(row["updated"])
        if start <= t and (end is None or t < end):
            eligible.append((t, row))
    if not eligible:
        return {"disposition": "no_external_inline"}
    t0, first = min(eligible, key=lambda v: (v[0], v[1]["id"]))
    number = first["revision"]
    cutoff = t0 + 300 * 10**9
    _, end = epochs[number]
    if end is not None and end <= cutoff:
        return {"disposition": "rapid_revision", "revision": number, "cutoff_ns": cutoff}
    visible = sorted((r for t, r in eligible if t <= cutoff and r["revision"] == number),
                     key=lambda r: (r["updated"], r["path"], r["id"]))
    return {"disposition": "selected", "revision": number, "cutoff_ns": cutoff,
            "comments": [{"path": r["path"], "updated": r["updated"], "id": r["id"]} for r in visible]}

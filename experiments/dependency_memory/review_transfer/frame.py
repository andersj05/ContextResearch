from pathlib import Path

from ..issue_checks.transfer_screen import selection as prior_reviews
from ..repair_check_pilot.intake import ROOT, read, save, sha
from ..trace_repair.frame import OUT as TRACE, WORK as OLD_WORK, PROJECTS

PACKAGE = Path(__file__).resolve().parent
OUT = PACKAGE.parent / "results/review_transfer_2026-11-24"
WORK = ROOT / "build/review-transfer"


def frame():
    attempts = {(r["task"]["repo"], r["task"]["pr"]) for r in read(TRACE/"attempts.json")}
    previous = {(r["repo"], r["pr"]) for r in prior_reviews()}
    candidates = [r for r in read(TRACE/"screening.json") if r["reason"] == "candidate"]
    ids = [{k: r[k] for k in ("repo", "pr", "issue", "created")} for r in candidates
           if (r["repo"], r["pr"]) not in attempts | previous]
    if len({(r["repo"], r["pr"]) for r in ids}) != len(ids) or len(ids) != 38:
        raise ValueError("frozen source frame changed")
    return sorted(ids, key=lambda r: (r["repo"], r["pr"]))


def tasks():
    wanted = {(r["repo"], r["pr"]): r for r in frame()}
    selected = {}
    for repo in sorted({repo for repo, _ in wanted}):
        for r in read(OLD_WORK/"metadata"/PROJECTS[repo]/"screen.json")["rows"]:
            key = (repo, r["pr"])
            if key in wanted:
                task = r["task"]
                if task["issue"] != wanted[key]["issue"] or task["created"] != wanted[key]["created"]:
                    raise ValueError("cached source metadata differs from frozen frame")
                selected[key] = task
    if set(selected) != set(wanted):
        raise ValueError("source metadata incomplete")
    return [selected[k] for k in wanted]


if __name__ == "__main__":
    data = {"screen_sha256": sha((TRACE/"screening.json").read_bytes()), "frame": frame()}
    path = OUT/"frame.json"
    if path.exists():
        if read(path) != data:
            raise ValueError("previously frozen frame differs")
    else:
        save(path, data)
    print(len(data["frame"]), "PRs")

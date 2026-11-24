"""Allocate issue-only reproducer work in chronological waves, without repair outcomes."""
import argparse
from ..repair_check_pilot import actors
from ..repair_check_pilot.intake import read, save
from .frame import OUT, PROJECTS, WORK
from .transport import WRITER_PROMPT, prepare

PUBLIC_EXCLUSIONS = {
    "networkx-8048": "Flakiness of a probabilistic test, no deterministic user-observable result.",
    "networkx-7588": "Requires external Graphviz execution.",
    "click-3013": "Fish shell completion.",
    "click-2940": "Filesystem and Click file/stdio integration.",
    "click-2607": "Requires redirected file output.",
    "networkx-7804": "Reporter supplies the precise replacement expression at the source line.",
}


def qualification(name):
    return OUT / "intake" / (name + ".json")


def batches():
    return sorted((WORK / "batches").glob("wave-*.tasks.json"))


def next_wave():
    earlier = [t for p in batches() for t in read(p)]
    unresolved = [t["id"] for t in earlier if not qualification(t["id"]).exists()]
    if unresolved:
        raise ValueError("Finish previously allocated intake: " + ", ".join(unresolved))
    known = {t["id"]: read(qualification(t["id"]))["state"] for t in earlier}
    count = sum(v == "qualified" for v in known.values())
    if count == 12:
        print("Intake complete")
        return
    selected = []
    for mod in PROJECTS.values():
        if len(selected) + count >= 12:
            break
        previous = [t for t in earlier if t["package"] == mod]
        admitted = sum(known[t["id"]] == "qualified" for t in previous)
        limit = min(3 - admitted, 12 - len(previous), 12 - count - len(selected))
        if limit <= 0:
            continue
        group = [r["task"] for r in read(WORK / "metadata" / mod / "screen.json")["rows"] if r["task"]]
        options = [t for t in group if t["id"] not in known and t["id"] not in PUBLIC_EXCLUSIONS]
        selected.extend(options[:limit])
        # Preserve repository priority. With untested candidates outstanding,
        # reserve enough places for earlier projects to reach their quotas.
        if len(selected) + count >= 12:
            break
    if not selected:
        print("Frozen frame exhausted")
        return
    number = len(batches()) + 1
    writer_ids = []
    for t in selected:
        literal = actors.literal(t)
        if literal:
            save(OUT / "intake" / "literal" / (t["id"] + ".json"), {"check": literal})
        else:
            prepare("writer", t["id"], WRITER_PROMPT + "\nPackage: " + t["package"] +
                    "\nOriginal issue\n" + t["title"] + "\n" + t["body"])
            writer_ids.append(t["id"])
    save(WORK / "batches" / f"wave-{number:02}.tasks.json", selected)
    save(OUT / "queues" / f"writer-{number:02}.json", writer_ids)
    print("Wave", number, [t["id"] for t in selected], "writer calls", len(writer_ids))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["next"])
    p.parse_args()
    next_wave()

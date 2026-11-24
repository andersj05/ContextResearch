"""Run the final-time behavioral check on each distinct intermediate planar module."""
import argparse
from pathlib import Path
import tempfile

from ..repair_check_pilot.intake import read, sha
from ..trace_repair.frame import OUT as TRACE
from ..trace_repair.runtime import replace
from .candidates import historical_modules
from .fetch import RESULT
from .replay import PACKAGE, example_run, runtime_check, source_material, store_record
from .review import WORK, planar_task


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new output path")
    runtime_check()
    task = planar_task()
    pins = next(r["provenance"] for r in read(TRACE/"attempts.json") if r["task"]["id"] == task["id"])
    history = next(r for r in read(RESULT/"history.json") if r["issue"] == task["id"])
    check = (PACKAGE/"decision/unsupported_view.py").read_text(encoding="utf8")
    observed = {}
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK, prefix="decision-") as tmp:
        root = Path(tmp)
        base, head, _ = source_material(task, pins, root)
        versions = {"base": base, "accepted": head, **historical_modules(base, history)}
        for label, data in versions.items():
            replace(root/task["file"], data)
            observed[label] = {"sha256": sha(data), "run": example_run(task, root, check)}
    store_record(args.output, {"program_sha256": sha(check.encode()), "versions": observed})


if __name__ == "__main__":
    main()

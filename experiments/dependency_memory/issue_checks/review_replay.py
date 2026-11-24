"""Compare the two timed review checks on module transplants and complete revision trees."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path, PurePosixPath
import tempfile
from zipfile import ZipFile

from ..repair_check_pilot.intake import read, sha
from ..trace_repair.frame import OUT as TRACE
from ..trace_repair.runtime import replace
from ..trace_repair.sources import archive, members
from .candidates import historical_modules
from .fetch import RESULT
from .replay import (PACKAGE, check_text, example_run, extract_checkout, install_assets,
                     runtime_check, source_material, store_record, suite_run)
from .review import WORK, planar_task, source_path

SUPERCLASS = "networkx/classes/digraph.py"


def production_hashes(packed, entries):
    return {rel: sha(packed.read(info)) for rel, info in entries.items()
            if rel.startswith("networkx/") and rel.endswith(".py")
            and not {"tests", "testing"}.intersection(PurePosixPath(rel).parts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--full-only", action="store_true", help="Repeat the complete-revision controls")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new output path")
    runtime_check()
    task = planar_task()
    name = task["id"]
    sources = read(RESULT / "review-sources.json")
    roles = sources["roles"]
    q = read(TRACE / "intake" / f"{name}.json")
    checks = {p.stem: p.read_text(encoding="utf8") for p in sorted((PACKAGE/"review_checks").glob("*.py"))}
    if set(checks) != {"ordinary_graph", "live_view"}:
        raise ValueError("Expected the two frozen review checks")
    for oid, expected in sources["archives"].items():
        with source_path(task, oid).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError("Source archive mismatch: " + oid)
    with ZipFile(source_path(task, roles["parent"])) as packed:
        entries = members(packed)
        parent_module = packed.read(entries[SUPERCLASS])
        parent_hashes = production_hashes(packed, entries)
    with ZipFile(source_path(task, roles["pre_comment"])) as packed:
        pre_hashes = production_hashes(packed, members(packed))
    changed = sorted(f for f in parent_hashes.keys() | pre_hashes.keys() if parent_hashes.get(f) != pre_hashes.get(f))
    with ZipFile(archive(task, "head")) as packed:
        entries = members(packed)
        assets = {p: packed.read(entries[p]) if p in entries else None for p in task["assets"]}
    programs = {"original": q["check"], "second": check_text(task, q["check"]), **checks}
    WORK.mkdir(parents=True, exist_ok=True)
    jobs = {oid: (oid, False) for oid in roles.values()}
    if SUPERCLASS in changed:
        jobs["pre_comment_with_parent_digraph"] = (roles["pre_comment"], True)

    def evaluate(pair):
        label, (oid, restore) = pair
        with tempfile.TemporaryDirectory(dir=WORK, prefix="review-") as tmp:
            root = Path(tmp)
            with ZipFile(source_path(task, oid)) as packed:
                extract_checkout(packed, members(packed), root)
            if restore:
                replace(root / SUPERCLASS, parent_module)
            record = {k: example_run(task, root, program) for k, program in programs.items()}
            install_assets(root, assets)
            record["upstream"] = suite_run(task, root, q["scope"])
            return label, record

    with ThreadPoolExecutor(max_workers=2) as pool:
        full = dict(pool.map(evaluate, jobs.items()))
    module = {}
    if not args.full_only:
        pins = next(r["provenance"] for r in read(TRACE/"attempts.json") if r["task"]["id"] == name)
        history = next(h for h in read(RESULT/"history.json") if h["issue"] == name)
        with tempfile.TemporaryDirectory(dir=WORK, prefix="transplant-") as tmp:
            root = Path(tmp)
            base, head, _ = source_material(task, pins, root)
            versions = {"base": base, "accepted": head, **historical_modules(base, history)}
            for label, content in versions.items():
                replace(root / task["file"], content)
                module[label] = {k: example_run(task, root, text) for k, text in checks.items()}
    store_record(args.output, {"full": full, "modules": module, "parent_to_pre_comment": changed,
                 "program_sha256": {k: sha(v.encode()) for k, v in programs.items()}})
    print(len(full), "complete-source conditions;", len(module), "module conditions")


if __name__ == "__main__":
    main()

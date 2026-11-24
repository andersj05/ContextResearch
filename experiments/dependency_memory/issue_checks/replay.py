"""Execute the frozen public checks and independently scoped tests on pinned modules."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile
from zipfile import ZipFile

from ..repair_check_pilot.intake import ROOT, read, sha
from ..trace_repair.frame import OUT as TRACE
from ..trace_repair.runtime import PYTHON, replace, run
from ..trace_repair.score import import_patch
from ..trace_repair.sources import archive, members
from .candidates import apply_edits, partials
from .fetch import RESULT

PACKAGE = Path(__file__).resolve().parent
CALIBRATION = {"networkx-8013": "ordinary", "sympy-28833": "trace"}


def runtime_check():
    launch = read(TRACE / "launch.json")
    version = subprocess.check_output([str(PYTHON), "-V"], text=True).strip()
    packages = subprocess.check_output([str(PYTHON), "-m", "pip", "freeze", "--all"], text=True)
    if version != launch["python"] or sorted(packages.splitlines()) != sorted(launch["runtime"]):
        raise ValueError("Interpreter or installed distributions differ from the original study")


def load_record(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def store_record(path, data):
    encoded = json.dumps(data, ensure_ascii=True, separators=(",", ":")).encode()
    with path.open("xb") as out:
        out.write(gzip.compress(encoded, mtime=0))


def source_material(task, pins, root):
    """Rebuild the base from its archive and retain only accepted test assets and module in memory."""
    assets = {}
    for revision in ("base", "head"):
        path = archive(task, revision)
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != pins[revision]["archive_sha256"]:
                raise ValueError(f"Archive mismatch: {task['id']} {revision}")
        with ZipFile(path) as packed:
            entries = members(packed)
            if revision == "head":
                head = packed.read(entries[task["file"]])
                assets = {p: packed.read(entries[p]) if p in entries else None for p in task["assets"]}
                continue
            for rel, entry in entries.items():
                parts = PurePosixPath(rel).parts
                if any(re.search(r'[<>:"|?*]', p) or p.endswith((".", " ")) for p in parts):
                    continue  # Same Windows path convention as the original trace study.
                target = root / rel
                if not target.resolve().is_relative_to(root.resolve()):
                    raise ValueError("Archive path escaped checkout")
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(packed.read(entry))
    base = (root / task["file"]).read_bytes()
    if sha(base) != pins["base"]["source_sha256"] or sha(head) != pins["head"]["source_sha256"]:
        raise ValueError("Endpoint module mismatch")
    return base, head, assets


def check_text(task, original):
    name = task["id"]
    if name not in CALIBRATION:
        return (PACKAGE / "checks" / f"{name}.py").read_text(encoding="utf8")
    example = next(r for r in read(TRACE / "postgrade-examples.json") if r["issue"] == name)
    return original + "\n" + example["additional_assertion"] + "\n"


def inputs(task, root, history, base, head):
    versions = {"base": base, "accepted": head}
    if task["id"] in CALIBRATION:
        arm = CALIBRATION[task["id"]]
        patch = read(TRACE / "patches" / f"{task['id']}-{arm}.json")
        if set(patch) != {task["file"]}:
            raise ValueError("Expected one calibration module")
        import_patch(root, patch)
        versions["submitted"] = (root / task["file"]).read_bytes()
        replace(root / task["file"], base)
    for entry in history["versions"]:
        if entry.get("disposition") == "admitted":
            data = apply_edits(base, entry["edits"])
            if sha(data) != entry["sha256"]:
                raise ValueError("Historical candidate mismatch")
            versions[entry["commit"]] = data
    generated, partial = partials(base, head)
    versions.update(partial)
    return versions, generated


def example_run(task, root, text):
    result = run(task, root, "example", check=text, timeout=100)
    return {k: result[k] for k in ("rc", "status", "assertions", "detail", "seconds")}


def suite_run(task, root, scope):
    result = run(task, root, "test", scope=scope, timeout=150)
    return {k: result[k] for k in ("rc", "cases", "seconds", "detail")}


def one(task, history, pins, destination, repeat):
    name = task["id"]
    path = destination / f"{name}.json.gz"
    if path.exists():
        raise FileExistsError(path)
    q = read(TRACE / "intake" / f"{name}.json")
    extra = check_text(task, q["check"])
    scratch = ROOT / "build/issue-checks"
    scratch.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=scratch, prefix=name+"-") as tmp:
        root = Path(tmp)
        base, head, assets = source_material(task, pins, root)
        versions, generated = inputs(task, root, history, base, head)
        if repeat:
            # Rebuild every historical module and every accepted control, independently
            # of the initial verdict. Include both motivating model submissions.
            keys = {"base", "accepted", "submitted"} | {e["commit"] for e in history["versions"]}
            versions = {k: v for k, v in versions.items() if k in keys}
        labels = {k: sha(data) for k, data in versions.items()}
        unique = {sha(data): data for data in versions.values()}
        runs = {}
        for digest, data in unique.items():
            replace(root / task["file"], data)
            runs[digest] = {
                "original": example_run(task, root, q["check"]),
                "second": example_run(task, root, extra),
                "old_suite": suite_run(task, root, task["tests"]),
            }
        for rel, data in assets.items():
            if data is None:
                (root / rel).unlink(missing_ok=True)
            else:
                replace(root / rel, data)
        for digest, data in unique.items():
            replace(root / task["file"], data)
            runs[digest]["upstream"] = suite_run(task, root, q["scope"])
        record = {
            "issue": name, "base": task["base"], "accepted": task["head"],
            "base_archive": pins["base"]["archive_sha256"], "accepted_archive": pins["head"]["archive_sha256"],
            "original_check_sha256": sha(q["check"].encode()), "second_check_sha256": sha(extra.encode()),
            "base_test_files": task["tests"], "upstream_scope": q["scope"],
            "labels": labels, "partial_frame": generated, "runs": runs,
        }
        store_record(path, record)
    print(name, len(unique), "module versions", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New directory for run records")
    parser.add_argument("--history", type=Path, default=RESULT/"history.json")
    parser.add_argument("--repeat-historical", action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 5), default=3)
    args = parser.parse_args()
    runtime_check()
    tasks = read(TRACE / "tasks.json")
    history = {r["issue"]: r for r in read(args.history)}
    pins = {r["task"]["id"]: r["provenance"] for r in read(TRACE / "attempts.json")}
    if set(history) != {t["id"] for t in tasks}:
        raise ValueError("Incomplete history frame")
    args.output.mkdir(exist_ok=False, parents=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(lambda t: one(t, history[t["id"]], pins[t["id"]], args.output, args.repeat_historical), tasks))


if __name__ == "__main__":
    main()

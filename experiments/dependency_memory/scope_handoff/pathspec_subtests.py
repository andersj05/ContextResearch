"""Re-execute one unchanged upstream regression with per-subtest evidence."""

import argparse
import hashlib
import importlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import tempfile
import zipfile


CASE = "tests.test_05_pathspec.PathSpecTest.test_05_match_entries_directories"
PRODUCTION = "pathspec/pathspec.py"
TEST = "tests/test_05_pathspec.py"
WHEELS = {
    "google_re2-1.1.20251105-1-cp312-cp312-win_amd64.whl": "062313c309f93dfeb6966372f4c446580e98879133ec155522eea8aaf568a5cd",
    "hyperscan-0.7.26-cp312-cp312-win_amd64.whl": "7abb73766d68bc377d2f39bd294c917c62ecc6db4dd39cb0e449bb7b9c53985d",
}


def child(root, packages=None):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
    from record_subtests import run_named
    sys.path.insert(0, str(root))
    if packages:
        sys.path.append(str(packages))
        for name in ("hyperscan", "re2"):
            if not Path(importlib.import_module(name).__file__).resolve().is_relative_to(packages):
                raise ValueError(f"Unexpected module origin for {name}")
    tempfile.tempdir = str(root)
    result = run_named(CASE)
    if result["errors"] or result["tests_run"] != 1 or not result["events"]:
        raise RuntimeError(f"Unexpected result for the pinned suite: {result['errors']}")
    return {k: result[k] for k in ("passed_without_failures", "events")}


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def build(python=sys.executable, packages=None):
    from ..paired_receipts import replay
    root = replay.RESULTS / "context_controller_2026-11-06"
    archive = root / "source_archives/fresh5.tar.gz"
    records = {"source_archives/fresh5.tar.gz": _digest(archive.read_bytes())}
    with tarfile.open(archive, "r:gz") as source:
        files = {}
        for member in source.getmembers():
            subpath = PurePosixPath(*PurePosixPath(member.name).parts[1:])
            if (member.isfile() and subpath.parts and subpath.parts[0] in ("tests", "pathspec")
                    and subpath.suffix == ".py" and ".." not in subpath.parts):
                files[subpath.as_posix()] = source.extractfile(member).read()
    def bound(relative):
        data = (root / relative).read_bytes()
        records[relative] = _digest(data)
        return data
    files[TEST] = bound("reference/fresh5/" + TEST)
    variants = {"base": files[PRODUCTION], "upstream": bound("reference/fresh5/" + PRODUCTION)}
    for arm in ("adaptive", "batch", "reader"):
        changes = json.loads(bound(f"episodes/fresh5--{arm}/changes.json"))
        production = [row for row in changes if row["path"].startswith("pathspec/")]
        if len(production) != 1 or production[0]["path"] != PRODUCTION or production[0]["before"].encode() != files[PRODUCTION]:
            raise ValueError(f"Unexpected pathspec production patch for {arm}")
        variants[arm] = production[0]["after"].encode()
    work = replay.RESULTS.parents[2] / "build"
    work.mkdir(exist_ok=True)
    outcomes = {}
    with tempfile.TemporaryDirectory(dir=work, prefix="pathspec-subtests-") as temp:
        checkout = Path(temp)
        for relative, data in files.items():
            dest = checkout / relative
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(data)
        for role, data in variants.items():
            (checkout / PRODUCTION).write_bytes(data)
            args = [str(python), "-I", "-S", "-B", str(Path(__file__).resolve()), "--case", str(checkout)]
            if packages:
                args.append(str(packages.resolve()))
            proc = subprocess.run(args, capture_output=True, text=True, timeout=45)
            if proc.returncode:
                raise RuntimeError(f"Pathspec {role} execution failed: {proc.stderr}")
            outcomes[role] = {**json.loads(proc.stdout), "production_sha256": _digest(data)}
    return {"original_case": CASE, "test_sha256": _digest(files[TEST]), "input_bindings": records,
            "site_packages": "two pinned backends" if packages else "disabled",
            "variants": outcomes}


def repeat_backends(python, packages, wheels):
    for filename, expected in WHEELS.items():
        wheel = wheels / filename
        if _digest(wheel.read_bytes()) != expected:
            raise ValueError(f"Changed wheel {filename}")
        with zipfile.ZipFile(wheel) as z:
            for member in z.namelist():
                if member.endswith((".pyd", ".dll", ".py")) and (packages / member).read_bytes() != z.read(member):
                    raise ValueError(f"Installed backend differs at {member}")
    version = subprocess.check_output([str(python), "-I", "-S", "-c",
                                       "import platform;print(platform.python_version(), platform.machine(), platform.system())"],
                                      text=True).strip()
    if not version.startswith("3.12.") or not version.endswith("AMD64 Windows"):
        raise ValueError("The pinned backend comparison requires Windows x64 CPython 3.12")
    return {"interpreter": version, "wheels_sha256": WHEELS, "without": build(python), "with": build(python, packages)}


if __name__ == "__main__":
    if sys.argv[1:2] == ["--case"]:
        print(json.dumps(child(Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) == 4 else None)))
    else:
        from ..paired_receipts import replay
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("action", choices=("record", "repeat"))
        for key in ("python", "packages", "wheels"):
            parser.add_argument("--" + key, required=True, type=Path)
        args = parser.parse_args()
        data = repeat_backends(args.python, args.packages, args.wheels)
        out = replay.RESULTS / "two_bit_handoff_2026-11-24" / "backend-recovery.json"
        if args.action == "record":
            replay.save(out, data)
        elif data != replay.read(out):
            raise ValueError("Full-backend repetition differs from the saved observation")
        print(data["interpreter"], {k: len(v["events"]) for k, v in data["with"]["variants"].items()})

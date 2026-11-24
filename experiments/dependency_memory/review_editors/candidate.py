"""Apply the exported diff to an untouched source tree and run the incumbent and final suites."""
import argparse
import gzip
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import extract_checkout, load_record, runtime_check, suite_run
from ..issue_checks.review import planar_task, source_path
from ..repair_check_pilot.intake import sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import members
from .design import OUT, PACKAGE, START, archived
from .grade import CONTRACT, HEAD_TEST, verdict


def run():
    runtime_check()
    task = planar_task()
    info = load_record(OUT/"compatibility.json.gz")["candidate"]
    patch = (OUT/"first-editor.patch").read_bytes()
    test, = task["tests"]
    with tempfile.TemporaryDirectory(prefix="networkx-export-test-") as directory:
        root = Path(directory)
        with ZipFile(source_path(task, START)) as zipfile:
            extract_checkout(zipfile, members(zipfile), root)
        # This temporary source tree is outside the research repository.
        subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--check", "-"], cwd=root, input=patch, check=True)
        subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "-"], cwd=root, input=patch, check=True)
        if sha(patch) != info["patch_sha256"] or sha((root/task["file"]).read_bytes()) != info["source"]:
            raise ValueError("applied source differs from the scheduled example")
        incumbent_tests = sha((root/test).read_bytes())
        old = suite_run(task, root, [test])
        accepted_tests = archived(task, task["head"], test)
        if sha(accepted_tests) != HEAD_TEST:
            raise ValueError("upstream test file mismatch")
        replace(root/test, accepted_tests)
        replace(root/CONTRACT, (PACKAGE/"contract_cases.py").read_bytes())
        final = suite_run(task, root, [test, CONTRACT])
    return dict(candidate=info, incumbent_test_sha256=incumbent_tests, accepted_test_sha256=HEAD_TEST,
                incumbent_run=old, final_run=final)


def verify(record):
    info = load_record(OUT/"compatibility.json.gz")
    if record["candidate"] != info["candidate"] or record["accepted_test_sha256"] != HEAD_TEST:
        raise ValueError("candidate identity differs")
    old, final = record["incumbent_run"], record["final_run"]
    matched = info["additional_grades"][record["candidate"]["source"]]["run"]["cases"]
    if (not old["cases"] or old["rc"] or set(old["cases"].values()) != {"passed"} or
            final["cases"] != matched or final["rc"] or set(final["cases"].values()) != {"passed"} or
            not verdict(final)["upstream"]):
        raise ValueError("candidate patch reproduction differs")
    return {"incumbent_cases": len(old["cases"]), "final_cases_with_controls": len(final["cases"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--record", action="store_true")
    modes.add_argument("--rerun", action="store_true")
    args = parser.parse_args()
    path = OUT/"export-check.json.gz"
    if args.record and path.exists():
        parser.error("candidate grade already exists")
    rec = run() if args.record or args.rerun else load_record(path)
    if args.rerun:
        saved = load_record(path)
        if (rec["incumbent_test_sha256"] != saved["incumbent_test_sha256"] or
                any(rec[k]["cases"] != saved[k]["cases"] for k in ("incumbent_run", "final_run"))):
            raise ValueError("rerun differs from the saved clean-application checks")
    print(verify(rec))
    if args.record:
        with path.open("xb") as f:
            f.write(gzip.compress(json.dumps(rec).encode(), mtime=0))

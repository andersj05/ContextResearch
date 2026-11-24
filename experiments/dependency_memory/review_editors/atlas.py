"""Execute the atlas comparison after applying the exported patch to a pristine tree."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import extract_checkout, load_record, runtime_check, suite_run
from ..issue_checks.review import planar_task, source_path
from ..repair_check_pilot.intake import sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import members
from .design import OUT, PACKAGE, START, archived, method_lines
from .grade import HEAD_SOURCE


def run():
    runtime_check()
    task = planar_task()
    candidate = load_record(OUT/"compatibility.json.gz")["candidate"]
    accepted = archived(task, task["head"], task["file"])
    if sha(accepted) != HEAD_SOURCE:
        raise ValueError("incorrect reference module")
    lo, hi = method_lines(accepted)
    reference = b"from copy import deepcopy\nimport networkx as nx\n\nclass Accepted:\n"
    reference += b"".join(accepted.splitlines(keepends=True)[lo:hi])
    cases = (PACKAGE/"atlas_cases.py").read_bytes()
    with tempfile.TemporaryDirectory(prefix="networkx-editor-atlas-") as tmp:
        root = Path(tmp)
        with ZipFile(source_path(task, START)) as packed:
            extract_checkout(packed, members(packed), root)
        patch = (OUT/"first-editor.patch").read_bytes()
        subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "-"], cwd=root, input=patch, check=True)
        if sha((root/task["file"]).read_bytes()) != candidate["source"]:
            raise ValueError("incorrect exported candidate")
        replace(root/"review_reference.py", reference)
        replace(root/"test_review_atlas.py", cases)
        result = suite_run(task, root, ["test_review_atlas.py"])
    return dict(candidate=candidate, reference_sha256=HEAD_SOURCE, cases_sha256=sha(cases), run=result)


def verify(record):
    if (record["candidate"] != load_record(OUT/"compatibility.json.gz")["candidate"]
            or record["reference_sha256"] != HEAD_SOURCE
            or record["cases_sha256"] != sha((PACKAGE/"atlas_cases.py").read_bytes())):
        raise ValueError("atlas provenance mismatch")
    cases = record["run"]["cases"]
    observed = Counter(cases.values())
    ids = {int(re.fullmatch(r"test_review_atlas::test_atlas\[(\d+)\]", name)[1]) for name in cases}
    if ids != set(range(1253)) or not observed["skipped"] or record["run"]["rc"] not in (0, 1):
        raise ValueError("atlas did not finish collecting and grading every graph")
    return dict(graphs=len(ids), outcomes=dict(observed), calls_compared_on_passing_graphs=5*observed["passed"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--record", action="store_true")
    modes.add_argument("--rerun", action="store_true")
    args = parser.parse_args()
    path = OUT/"atlas.json.gz"
    if args.record and path.exists():
        parser.error("atlas result already exists")
    rec = run() if args.record or args.rerun else load_record(path)
    if args.rerun and rec["run"]["cases"] != load_record(path)["run"]["cases"]:
        raise ValueError("repeated atlas run differs on one or more named inputs")
    if args.record:
        with path.open("xb") as out:
            out.write(gzip.compress(json.dumps(rec).encode(), mtime=0))
    print(verify(rec))

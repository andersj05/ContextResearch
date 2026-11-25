"""Check the grading reference against each complete subsequent upstream revision."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import extract_checkout, runtime_check, suite_run
from ..repair_check_pilot.intake import read, sha
from ..review_transfer.design import NODES
from ..review_transfer.format_sources import selected
from ..trace_repair.sources import archive, members
from .checks import CALLERS, arguments
from .common import CASES, OUT, PRIOR, WORK, outputs, save_once


def one(case):
    task = selected()[case]["task"]
    spec = read(PRIOR / "formatting-sources.json")[case]
    pin = spec["pins"]["next"]
    package = archive({"rev": pin["commit"]}, "rev")
    with package.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == pin["archive_sha256"]
    groups = arguments(case)
    control = read(OUT / "controls.json")[case]
    transplanted = control["runs"][control["labels"]["next"]]
    with tempfile.TemporaryDirectory(dir=WORK, prefix="whole-next-") as tmp:
        root = Path(tmp)
        with ZipFile(package) as packed:
            extract_checkout(packed, members(packed), root)
        assert sha((root / spec["path"]).read_bytes()) == pin["source_sha256"]
        assert sha((root / spec["test"]).read_bytes()) == pin["test_sha256"]
        values, _ = outputs(task, root, CALLERS[case], sum(groups.values(), []))
        suite = suite_run(task, root, [spec["test"] + "::" + NODES[case]])
        assert suite["rc"] == 0 and suite["cases"] == transplanted["revised"]
    expected = sum((transplanted["outputs"][group] for group in groups), [])
    assert values == expected
    return dict(commit=pin["commit"], archive_sha256=pin["archive_sha256"], values=values,
                matches_on_complete_revision=len(values), revised_test=suite["cases"])


if __name__ == "__main__":
    runtime_check()
    WORK.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(zip(CASES, pool.map(one, CASES), strict=True))
    save_once(OUT / "whole-revision.json", results)
    print({case: v["matches_on_complete_revision"] for case, v in results.items()})

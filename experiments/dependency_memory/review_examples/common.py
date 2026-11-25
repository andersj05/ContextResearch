"""Load dated artifacts and run calls on a complete, pinned public checkout."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import example_run, extract_checkout
from ..repair_check_pilot.intake import ROOT, read, save, sha
from ..review_transfer.format_sources import selected
from ..review_transfer.frame import OUT as PRIOR
from ..trace_repair.sources import archive, members

PACKAGE = Path(__file__).resolve().parent
OUT = PACKAGE.parent / "results/review_examples_2026-11-25"
WORK = ROOT / "build/review-examples"
CASES = ("click-2365", "sympy-28696")
ARMS = ("decision", "comparison", "targeted")


def save_once(path, data):
    if path.exists():
        if read(path) != data:
            raise ValueError(f"Existing record disagrees: {path.name}")
    else:
        save(path, data)


@contextmanager
def checkout(case, parent=False):
    task = selected()[case]["task"]
    source = read(PRIOR / "formatting-sources.json")[case]
    pin = source["pins"]["start"]
    if parent:
        if case != "click-2365":
            raise ValueError("Only the Click example uses its parent")
        lineage = read(PRIOR / "click-reversion.json")
        assert lineage["start"] == pin["commit"] and lineage["parent"]["committedDate"] < source["cutoff"]
        pin = dict(commit=lineage["parent"]["oid"], source_sha256=lineage["parent_blob"]["sha256"])
    zip_path = archive({"rev": pin["commit"]}, "rev")
    with zip_path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if "archive_sha256" in pin and digest != pin["archive_sha256"]:
        raise ValueError("Checkout archive differs from the source pin")
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK, prefix=case + "-") as tmp:
        root = Path(tmp)
        with ZipFile(zip_path) as packed:
            entries = members(packed)
            if not all(e.filename.split("/")[0].endswith(pin["commit"]) for e in entries.values()):
                raise ValueError("Archive root differs from its commit")
            extract_checkout(packed, entries, root)
        module = (root / source["path"]).read_bytes()
        if sha(module) != pin["source_sha256"]:
            raise ValueError("Checkout module differs from its source pin")
        yield task, source, root, module, dict(pin, archive_sha256=digest)


def outputs(task, root, program, arguments):
    """Return exact strings from the isolated worker. Preserve per-call exceptions."""
    collect = '''
import json
values = []
for args in arguments:
    try:
        value = actual(*args)
    except Exception as exc:
        value = {"error": type(exc).__name__}
    values.append(value)
assert False, "RECORDED_OUTPUTS=" + json.dumps(values)
'''
    result = example_run(task, root, program + "\narguments = " + repr(arguments) + "\n" + collect)
    marker = "AssertionError: RECORDED_OUTPUTS="
    if (result["rc"] or result["assertions"] != 1 or result["status"] != "assertion failed"
            or marker not in result["detail"]):
        raise ValueError(("Unmeasured outputs", result))
    values = json.loads(result["detail"].rsplit(marker, 1)[1])
    if len(values) != len(arguments):
        raise ValueError("Incomplete output vector")
    return values, result["seconds"]

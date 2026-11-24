"""Only remove the exception-message matcher in three parametrizations of one upstream test."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import extract_checkout, load_record, runtime_check, suite_run
from ..issue_checks.review import planar_task, source_path
from ..repair_check_pilot.intake import ROOT, read, sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import members
from .design import OUT, START, apply_answer, archived
from .grade import HEAD_TEST


def run():
    runtime_check()
    task = planar_task()
    exact = load_record(OUT / "grades.json.gz")
    base = archived(task, START, task["file"])
    accepted = archived(task, task["head"], task["file"])
    sources = {sha(base): base, sha(accepted): accepted}
    for identity, row in exact["identities"].items():
        if row["source"] not in sources:
            source = apply_answer(base, read(OUT / "episodes" / (identity + ".json"))["answer"])
            if sha(source) != row["source"]:
                raise ValueError("patch mismatch")
            sources[row["source"]] = source
    test, = task["tests"]
    tests = archived(task, task["head"], test)
    old = b'with pytest.raises(ValueError, match="is not supported for PlanarEmbedding."):'
    if sha(tests) != HEAD_TEST or tests.count(old) != 1:
        raise ValueError("unexpected test matcher")
    modified = tests.replace(old, b"with pytest.raises(ValueError):")
    # Resolve the enclosing class from the unmodified collection.
    original_names = [n for n in exact["grades"][sha(base)]["run"]["cases"] if "invalid_parameters" in n]
    classes = {n.split("::", 1)[0].split(".")[-1] for n in original_names}
    cls, = classes
    scope = [test + "::" + cls + "::test_planar_embedding_to_undirected_invalid_parameters"]
    def one_batch(batch):
        out = {}
        with tempfile.TemporaryDirectory(dir=ROOT/"build/review-editors", prefix="wording-") as temp:
            root = Path(temp)
            with ZipFile(source_path(task, START)) as packed:
                extract_checkout(packed, members(packed), root)
            replace(root / test, modified)
            for digest, source in batch:
                replace(root / task["file"], source)
                result = suite_run(task, root, scope)
                if set(result["cases"]) != set(original_names) or result["rc"] not in (0, 1):
                    raise ValueError("incomplete wording-only regrade: " + result["detail"][-500:])
                out[digest] = result
        return out
    all_sources = list(sources.items())
    with ThreadPoolExecutor(max_workers=3) as pool:
        parts = pool.map(one_batch, [all_sources[i::3] for i in range(3)])
        grades = {key: value for part in parts for key, value in part.items()}
    return dict(original_test_sha256=HEAD_TEST, modified_test_sha256=sha(modified), scope=scope, grades=grades)


if __name__ == "__main__":
    path = OUT / "wording.json.gz"
    if path.exists():
        raise FileExistsError(path)
    data = run()
    with path.open("xb") as f:
        f.write(gzip.compress(json.dumps(data).encode(), mtime=0))
    print("wording-only regrade", len(data["grades"]), "distinct modules")

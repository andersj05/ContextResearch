"""Grade distinct submitted sources on a temporary complete checkout, without network access."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import extract_checkout, runtime_check, suite_run
from ..issue_checks.review import planar_task, source_path
from ..repair_check_pilot.intake import ROOT, read, sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import members
from .design import ARCHIVE_SHA, OUT, PACKAGE, SOURCE_SHA, START, apply_answer, archived, schedule

HEAD_SOURCE = "84fac86f2e527edb5c7515e8fb54a18b4cff3c49e5bfe1d7b1556302a871af76"
HEAD_TEST = "da2cb6d87e003c1d8ad0388f7285a689057d05342527d25239ec6e6cdd78b14d"
CONTRACT = "test_review_contract.py"


def verdict(run):
    cases = run["cases"]
    contract = {n: v for n, v in cases.items() if "test_review_contract" in n}
    upstream = {n: v for n, v in cases.items() if n not in contract}
    default = {n: v for n, v in upstream.items() if "invalid_parameters" not in n}
    public = {n: v for n, v in contract.items() if "value_error_diagnostic" not in n}
    typed = {n: v for n, v in contract.items() if "value_error_diagnostic" in n}
    if tuple(map(len, (upstream, default, public, typed))) != (39, 36, 6, 3) or run["rc"] not in (0, 1):
        raise ValueError(f"incomplete grade, rc={run['rc']}: {run['detail'][-800:]}")
    def passed(group):
        return all(v == "passed" for v in group.values())
    return dict(public=passed(default) and passed(public), upstream=passed(upstream),
                value_error=passed(typed), preserved=passed(default),
                upstream_passes=sum(v == "passed" for v in upstream.values()))


def grade(controls_only):
    runtime_check()
    task = planar_task()
    path = source_path(task, START)
    if sha(path.read_bytes()) != ARCHIVE_SHA:
        raise ValueError("incorrect pre-decision source archive")
    base = archived(task, START, task["file"])
    accepted = archived(task, task["head"], task["file"])
    test_file, = task["assets"]
    tests = archived(task, task["head"], test_file)
    if (sha(base), sha(accepted), sha(tests)) != (SOURCE_SHA, HEAD_SOURCE, HEAD_TEST):
        raise ValueError("source or independent suite changed")
    variants = {sha(base): base, sha(accepted): accepted}
    identities = {}
    if not controls_only:
        for row in schedule():
            path_record = OUT / "episodes" / (row["id"] + ".json")
            if not path_record.exists():
                identities[row["id"]] = dict(source=SOURCE_SHA, disposition="unlaunched")
                continue
            rec = read(path_record)
            data, disposition = base, rec["status"]
            if rec["status"] == "answered":
                try:
                    data = apply_answer(base, rec["answer"])
                    disposition = "unchanged" if data == base else "patched"
                except (ValueError, SyntaxError, TypeError, RecursionError):
                    disposition = "inapplicable"
            digest = sha(data)
            identities[row["id"]] = dict(source=digest, disposition=disposition)
            variants[digest] = data

    work = ROOT / "build/review-editors"
    work.mkdir(parents=True, exist_ok=True)
    def evaluate(chunk):
        output = {}
        with tempfile.TemporaryDirectory(dir=work, prefix="checkout-") as tmp:
            root = Path(tmp)
            with ZipFile(path) as packed:
                extract_checkout(packed, members(packed), root)
            replace(root / test_file, tests)
            replace(root / CONTRACT, (PACKAGE / "contract_cases.py").read_bytes())
            for digest, data in chunk:
                replace(root / task["file"], data)
                run = suite_run(task, root, [test_file, CONTRACT])
                output[digest] = dict(verdict=verdict(run), run=run)
        return output
    items = list(variants.items())
    workers = min(3, len(items))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        graded = {k: v for batch in pool.map(evaluate, [items[i::workers] for i in range(workers)])
                  for k, v in batch.items()}
    base_grade, head_grade = (graded[k]["verdict"] for k in (SOURCE_SHA, HEAD_SOURCE))
    if (base_grade["public"] or base_grade["upstream_passes"] != 36 or
            not (head_grade["public"] and head_grade["upstream"])):
        raise ValueError("incumbent or accepted controls failed qualification")
    return dict(base=SOURCE_SHA, accepted=HEAD_SOURCE, test_sha256=HEAD_TEST,
                contract_sha256=sha((PACKAGE / "contract_cases.py").read_bytes()),
                identities=identities, grades=graded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("controls", "grades", "repeat"))
    args = parser.parse_args()
    name = OUT / (args.kind + ".json.gz")
    if name.exists():
        parser.error("choose an unused evidence path")
    record = grade(args.kind == "controls")
    name.parent.mkdir(exist_ok=True)
    with name.open("xb") as file:
        file.write(gzip.compress(json.dumps(record, ensure_ascii=True).encode(), mtime=0))
    print(args.kind, len(record["identities"]), "assigned identities,", len(record["grades"]), "unique sources")


if __name__ == "__main__":
    main()

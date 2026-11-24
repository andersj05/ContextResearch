"""Check whether archived overflow IDs were public, then replay a public issue example."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from ..codex_workflow.acquire import extract
from ..decision_tools.fresh_grade import apply_changes
from . import reference_replay, replay, transfer


ROOT = replay.PACKAGE.parents[2]
OUT = replay.RESULTS / "repair_handoff_direction_2026-11-23" / "feasibility.json"
ISSUE = "https://github.com/python-poetry/tomlkit/issues/675"

# The posting describes a bulk update. A later reporter comment describes
# sibling loss after two assignments. Keep each public lookup on the document:
# retaining a proxy between edits changes the behavior of the original code.
PROBE = r'''
import json
from pathlib import Path
import sys
import tomllib

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
import tomlkit
if not Path(tomlkit.__file__).resolve().is_relative_to(root):
    raise ValueError("Imported TOMLKit outside the isolated source tree")
source = "\n".join(("[y.y.b]", "c = 1", "[y]", "d = 1", "[y.b]", "e = 2", "[y.y]", ""))
rows = {}
for operation in ("bulk_update", "separate_assignments"):
    document = tomlkit.parse(source)
    document["y"]["y"].pop("b")
    try:
        if operation == "bulk_update":
            document["y"].update(dict(y=[dict(z=1)], b=dict(e=-0.5)))
        else:
            document["y"]["y"] = [dict(z=1)]
            document["y"]["b"] = dict(e=0)
        output = tomlkit.dumps(document)
    except IndexError:
        rows[operation] = {"dump_succeeded": False, "exception": "IndexError"}
        continue
    rows[operation] = {"dump_succeeded": True,
                       "untouched_value_in_serialized_output": tomllib.loads(output)["y"].get("d") == 1,
                       "untouched_value_in_document": document.unwrap()["y"].get("d") == 1}
print(json.dumps(rows))
'''


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def overflow_opportunities(saved, references):
    counts = {label: row["strategies"]["overflow"]["patches"] for label, row in saved["cohorts"].items()}
    origins = []
    archives = {"development": transfer.ARCHIVE, "separate_transfer": replay.RESULTS / "native_tool_transfer_2026-11-08"}
    if saved["cohorts"]["nov16_round_two"]["overflow_examples"]:
        raise ValueError("The first cohort also needs a public test-name comparison")
    for label, archive in archives.items():
        examples = {row["patch"] for row in saved["cohorts"][label]["overflow_examples"]}
        accepted = replay.read(archive / "qualification/accepted.json")
        for task in accepted["tasks"]:
            summary = references[label]["tasks"][task["task_id"]]
            overflows = [(name, row) for name, row in summary["patches"].items() if len(row["failed_indices"]) > 2]
            if not overflows:
                continue
            public, public_hash = reference_replay.qualification_grade(archive, accepted, task, "public")
            names = {case["name"] for case in public["cases"]}
            for name, row in sorted(overflows):
                raw = archive / "grading" / ("episode-" + name + ".json")
                if name not in examples or not row["scope_valid"] or digest(raw) != row["grade_sha256"]:
                    raise ValueError("Overflow patch differs from the earlier grade binding")
                failures = sorted(case["name"] for case in replay.read(raw)["cases"] if case["status"] in ("failure", "failed"))
                if len(set(failures)) != len(row["failed_indices"]) or len(failures) != len(set(failures)):
                    raise ValueError("Case names disagree with the certified failure set")
                families = Counter(case.partition("[")[0] for case in failures)
                origins.append({"patch": name, "repository": summary["repo"], "upstream_pr": summary["pr"],
                                "failing_occurrences": len(failures), "public_name_matches": sorted(names & set(failures)),
                                "test_functions": dict(families), "public_grade_sha256": public_hash,
                                "candidate_grade_sha256": row["grade_sha256"]})
            examples -= {name for name, _ in overflows}
        if examples:
            raise ValueError("Unaccounted overflow examples")
    return {"patches_per_cohort": counts, "overflow_patches": origins}


def compare_sources(temp, references, bindings):
    archive = transfer.ARCHIVE
    paths = replay.read(archive / "manifest.json")["bindings"]
    task = next(t for t in replay.read(archive / "tasks.json") if t["id"] == "b8")
    tar = archive / "source_archives/b8.tar.gz"
    base = temp / "base"
    tracked = [tar]
    extract(tar, base)
    reference = archive / "reference/b8/tomlkit"
    tracked.extend(sorted(reference.rglob("*.py")))
    for path in tracked:
        key = path.relative_to(ROOT).as_posix()
        if digest(path) != paths[key]:
            raise ValueError("Changed source input " + key)
        bindings[key] = paths[key]
    candidates = references["development"]["tasks"]["b8"]["patches"]
    results = {}
    for label in ("base", "reference", *sorted(candidates)):
        location = temp / label
        if label != "base":
            shutil.copytree(base / "tomlkit", location / "tomlkit")
        trusted_grade = None
        if label == "reference":
            for path in tracked[1:]:
                shutil.copyfile(path, location / "tomlkit" / path.relative_to(reference))
        if label in candidates:
            changes = archive / "episodes" / label / "changes.json"
            bindings[changes.relative_to(ROOT).as_posix()] = digest(changes)
            if apply_changes(task, location, replay.read(changes)) != ["tomlkit/container.py"]:
                raise ValueError("Unexpected production patch")
            grade = archive / "grading" / ("episode-" + label + ".json")
            if digest(grade) != candidates[label]["grade_sha256"]:
                raise ValueError("Changed historical grade")
            trusted_grade = replay.read(grade)["success"]
        raw = subprocess.check_output([sys.executable, "-I", "-S", "-B", "-c", PROBE, str(location)],
                                      cwd=location, timeout=30)
        results[label] = {"checks": json.loads(raw), "historical_candidate_grade_pass": trusted_grade}
    return {"original_report": ISSUE, "base_commit": task["base"], "reference_commit": task["head"], "sources": results}


def build():
    partial = replay.OUT / "partial-answers.json"
    ref_path = replay.OUT / "reference-transfer.json"
    bindings = {p.relative_to(ROOT).as_posix(): digest(p) for p in (partial, ref_path, Path(__file__).resolve())}
    references = replay.read(ref_path)
    opportunities = overflow_opportunities(replay.read(partial), references)
    scratch = (ROOT / "build" / "public-handoff-replay").resolve()
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as directory:
        temp = Path(directory).resolve()
        if temp.parent != scratch:
            raise ValueError("Invalid temporary workspace")
        example = compare_sources(temp, references, bindings)
    return {"kind": "retrospective development diagnostic", "new_model_calls": 0,
            "bindings": bindings, "opportunities": opportunities, "public_example": example}


def verify():
    value = build()
    if value != replay.read(OUT):
        raise ValueError("Public repair handoff diagnostic differs from saved results")
    return len(value["opportunities"]["overflow_patches"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    if parser.parse_args().action == "build":
        replay.save(OUT, build())
    else:
        print(f"Verified {verify()} archived overflow patches and the six TOMLKit source states")

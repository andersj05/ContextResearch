"""Factorial offline repair of exception details that the final public note left open."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import difflib
import gzip
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import extract_checkout, load_record, runtime_check, suite_run
from ..issue_checks.review import planar_task, source_path
from ..repair_check_pilot.intake import ROOT, read, sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import members
from .design import OUT, PACKAGE, START, apply_answer, archived, method_lines, schedule
from .grade import CONTRACT, HEAD_TEST, verdict

MODES = ("submitted", "type", "message", "both")


def revise(source, mode):
    if mode == "submitted":
        return source
    lo, hi = method_lines(source)
    lines = source.splitlines(keepends=True)
    method = b"".join(lines[lo:hi])
    node = ast.parse(b"class Example:\n" + method).body[0].body[0]
    offsets = [0, 0]
    for line in method.splitlines(keepends=True):
        offsets.append(offsets[-1] + len(line))
    def span(expr):
        return offsets[expr.lineno-1] + expr.col_offset, offsets[expr.end_lineno-1] + expr.end_col_offset
    edits = []
    for stmt in ast.walk(node):
        if not isinstance(stmt, ast.Raise) or not isinstance(stmt.exc, ast.Call):
            continue
        call = stmt.exc
        if (ast.unparse(call.func) not in ("nx.NetworkXError", "nx.NetworkXNotImplemented")
                or len(call.args) != 1 or not isinstance(call.args[0], ast.Constant)
                or not isinstance(call.args[0].value, str)):
            continue
        if mode in ("type", "both"):
            edits.append((*span(call.func), b"ValueError"))
        if mode in ("message", "both"):
            present = [arg for arg in ("reciprocal", "as_view") if arg in call.args[0].value]
            label = present[0] + "=True" if len(present) == 1 else "The requested option"
            message = label + " is not supported for PlanarEmbedding."
            edits.append((*span(call.args[0]), json.dumps(message).encode()))
    if edits and mode in ("type", "both") and ast.get_docstring(node):
        start, end = span(node.body[0])
        doc = re.sub(rb"\b(?:nx\.)?NetworkX(?:NotImplemented|Error)\b", b"ValueError", method[start:end])
        edits.append((start, end, doc))
    for start, end, new in sorted(edits, reverse=True):
        method = method[:start] + new + method[end:]
    changed = b"".join(lines[:lo]) + method + b"".join(lines[hi:])
    compile(changed, "<exception intervention>", "exec")
    return changed


def candidate_diff(task, base, proposed):
    path = task["file"]
    return b"".join(difflib.diff_bytes(difflib.unified_diff, base.splitlines(True), proposed.splitlines(True),
                                      fromfile=("a/" + path).encode(), tofile=("b/" + path).encode()))


def verify_diff(task, patch, digest):
    with tempfile.TemporaryDirectory(prefix="networkx-review-apply-") as tmp:
        root = Path(tmp)
        with ZipFile(source_path(task, START)) as packed:
            extract_checkout(packed, members(packed), root)
        env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}
        env["GIT_CEILING_DIRECTORIES"] = str(root.parent.resolve())
        git = ["git", "-c", "core.autocrlf=false", "apply"]
        subprocess.run([*git, "--check", "-"], cwd=root, input=patch, env=env, check=True)
        subprocess.run([*git, "-"], cwd=root, input=patch, env=env, check=True)
        if sha((root / task["file"]).read_bytes()) != digest:
            raise ValueError("exported patch did not reconstruct the graded module")


def evaluate():
    runtime_check()
    task = planar_task()
    base = archived(task, START, task["file"])
    exact = load_record(OUT / "grades.json.gz")
    test, = task["tests"]
    tests = archived(task, task["head"], test)
    if sha(tests) != HEAD_TEST:
        raise ValueError("upstream suite changed")
    sources, table = {}, {}
    for row in schedule():
        identity = row["id"]
        disposition = exact["identities"][identity]
        original = (apply_answer(base, read(OUT / "episodes" / (identity+".json"))["answer"])
                    if disposition["disposition"] == "patched" else base)
        if sha(original) != disposition["source"]:
            raise ValueError("original patch mismatch")
        table[identity] = {}
        for mode in MODES:
            data = revise(original, mode)
            digest = sha(data)
            table[identity][mode] = digest
            sources[digest] = data
    def batch(items):
        output = {}
        with tempfile.TemporaryDirectory(dir=ROOT / "build/review-editors", prefix="factor-") as tmp:
            root = Path(tmp)
            with ZipFile(source_path(task, START)) as packed:
                extract_checkout(packed, members(packed), root)
            replace(root / test, tests)
            replace(root / CONTRACT, (PACKAGE / "contract_cases.py").read_bytes())
            for digest, data in items:
                replace(root / task["file"], data)
                run = suite_run(task, root, [test, CONTRACT])
                output[digest] = dict(run=run, verdict=verdict(run))
        return output
    known = {k: v for k, v in exact["grades"].items() if k in sources}
    extra = [(digest, data) for digest, data in sources.items() if digest not in known]
    with ThreadPoolExecutor(max_workers=3) as pool:
        new = {k: v for part in pool.map(batch, [extra[i::3] for i in range(3)]) for k, v in part.items()}
    identity = schedule()[0]["id"]
    digest = table[identity]["both"]
    patch = candidate_diff(task, base, sources[digest])
    verify_diff(task, patch, digest)
    record = dict(identities=table, reused_original_sources=sorted(known), additional_grades=new,
                  candidate=dict(id=identity, source=digest, patch_sha256=sha(patch)))
    return record, patch


def verify():
    exact = load_record(OUT / "grades.json.gz")
    record = load_record(OUT / "compatibility.json.gz")
    base = gzip.decompress((OUT / "source/planarity.py.gz").read_bytes())
    grades = {**exact["grades"], **record["additional_grades"]}
    counts = {}
    used = set()
    for row in schedule():
        arm = row["arm"]
        ident = row["id"]
        group = counts.setdefault(arm, {k: dict(public=0, upstream=0) for k in MODES})
        original = apply_answer(base, read(OUT / "episodes" / (ident+".json"))["answer"])
        for mode in MODES:
            digest = sha(revise(original, mode))
            if digest != record["identities"][ident][mode]:
                raise ValueError("adapted source differs")
            used.add(digest)
            observed = verdict(grades[digest]["run"])
            if observed != grades[digest]["verdict"]:
                raise ValueError("adapted grade differs")
            for outcome in group[mode]:
                group[mode][outcome] += observed[outcome]
    if used != set(record["reused_original_sources"]) | set(record["additional_grades"]):
        raise ValueError("incomplete intervention frame")
    candidate = record["candidate"]
    first = schedule()[0]["id"]
    adapted = revise(apply_answer(base, read(OUT / "episodes" / (first+".json"))["answer"]), "both")
    patch = (OUT / "first-editor.patch").read_bytes()
    if (candidate["id"] != first or sha(patch) != candidate["patch_sha256"] or sha(adapted) != candidate["source"]
            or patch != candidate_diff(planar_task(), base, adapted)):
        raise ValueError("candidate patch mismatch")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if args.run:
        path, diff = OUT/"compatibility.json.gz", OUT/"first-editor.patch"
        if path.exists() or diff.exists():
            parser.error("outputs already exist")
        record, patch = evaluate()
        diff.write_bytes(patch)
        with path.open("xb") as out:
            out.write(gzip.compress(json.dumps(record).encode(), mtime=0))
    print(json.dumps(verify(), indent=2))

"""Retrieve one first-parent method per incumbent, then grade it without a model."""
import argparse

from ..issue_checks.replay import example_run, runtime_check, suite_run
from ..repair_check_pilot.intake import query, read, sha
from ..review_transfer.blobs import fetch
from ..review_transfer.design import CASES as TARGETS, NODES, section, substitute
from ..review_transfer.grades import CHECKS, COUNTS
from ..trace_repair.runtime import replace
from .checks import CALLERS, arguments
from .common import CASES, OUT, PRIOR, checkout, outputs, save_once


def source():
    cached = read(PRIOR / "click-reversion.json")
    records = {"click-2365": {k: cached[k] for k in ("start", "parent", "parent_blob", "method")}}
    case = "sympy-28696"
    spec = read(PRIOR / "formatting-sources.json")[case]
    start = spec["pins"]["start"]["commit"]
    doc = """query($rev:GitObjectID!){repository(owner:"sympy",name:"sympy"){
      object(oid:$rev){... on Commit{oid parents(first:1){nodes{oid committedDate messageHeadline}}}}}}"""
    obj = query(doc, rev=start)["repository"]["object"]
    assert obj["oid"] == start
    parent, = obj["parents"]["nodes"]
    assert parent["committedDate"] <= spec["cutoff"]
    blob, = fetch(spec["repo"], [(parent["oid"], spec["path"])])
    record = dict(start=start, parent=parent, parent_blob=blob, method=None)
    if blob is not None:
        cls, name, _ = TARGETS[case]
        text = blob.pop("text")
        try:
            record["method"] = section(text, name, cls)
        except ValueError:
            pass
    records[case] = record
    save_once(OUT / "parent-methods.json", records)
    return records


def evaluate(case, record):
    if record["method"] is None:
        return {"applicable": False}
    material = read(PRIOR / "formatting-methods.json")[case]
    controls = read(OUT / "controls.json")[case]
    reference = controls["runs"][controls["labels"]["next"]]
    cls, name, _ = TARGETS[case]
    with checkout(case) as (task, spec, root, module, _):
        assert spec["pins"]["start"]["commit"] == record["start"]
        candidate = substitute(module.decode(), record["method"], name, cls).encode()
        replace(root / spec["path"], candidate)
        testpath = root / spec["test"]
        replace(testpath, substitute(testpath.read_bytes().decode(), material["next"]["test"], NODES[case]).encode())
        check = example_run(task, root, CHECKS[case])
        assert check["rc"] == 0 and check["status"] in ("pass", "assertion failed", "exception")
        tests = suite_run(task, root, [spec["test"] + "::" + NODES[case]])
        assert len(tests["cases"]) == COUNTS[case][1]
        args = arguments(case)
        values, _ = outputs(task, root, CALLERS[case], sum(args.values(), []))
    grouped = dict(primary=values[:48], extension=values[48:144], examples=values[144:])
    mismatch = {g: [i for i, (a, b) in enumerate(zip(grouped[g], ref, strict=True)) if a != b]
                for g, ref in reference["outputs"].items()}
    return dict(applicable=True, module_sha256=sha(candidate), method_sha256=sha(record["method"].encode()),
                method_utf8_bytes=len(record["method"].encode()),
                equals_start=record["method"] == material["start"]["method"],
                equals_next=record["method"] == material["next"]["method"],
                public=check["status"] == "pass" and check["assertions"] == COUNTS[case][0],
                public_status=check["status"], public_assertions_reached=check["assertions"],
                revised=tests["cases"], outputs=grouped, mismatch_indices=mismatch)


def verify():
    parents = read(OUT / "parent-methods.json")
    grades = read(OUT / "parent-grades.json")
    controls = read(OUT / "controls.json")
    materials = read(PRIOR / "formatting-methods.json")
    sources = read(PRIOR / "formatting-sources.json")
    assert set(parents) == set(grades) == set(CASES)
    result = {}
    for case, parent in parents.items():
        run = grades[case]
        assert parent["start"] == sources[case]["pins"]["start"]["commit"]
        assert parent["parent"]["committedDate"] <= sources[case]["cutoff"]
        assert parent["parent"]["oid"] == parent["parent_blob"]["commit"]
        method = parent["method"]
        assert run["applicable"] and run["method_sha256"] == sha(method.encode())
        assert run["method_utf8_bytes"] == len(method.encode())
        assert run["equals_start"] == (method == materials[case]["start"]["method"])
        assert run["equals_next"] == (method == materials[case]["next"]["method"])
        reference = controls[case]["runs"][controls[case]["labels"]["next"]]
        assert set(reference["revised"]) == set(run["revised"])
        assert run["public"] == (run["public_status"] == "pass" and run["public_assertions_reached"] == COUNTS[case][0])
        matches = {}
        for group, values in reference["outputs"].items():
            wrong = [i for i, (a, b) in enumerate(zip(values, run["outputs"][group], strict=True)) if a != b]
            assert wrong == run["mismatch_indices"][group]
            matches[group] = len(values) - len(wrong)
        result[case] = dict(public=run["public"], matches=matches)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("source", "grade", "verify"))
    stage = parser.parse_args().stage
    if stage == "source":
        print({case: r["parent"]["oid"] for case, r in source().items()})
    elif stage == "verify":
        print(verify())
    else:
        runtime_check()
        parents = read(OUT / "parent-methods.json")
        records = {case: evaluate(case, parents[case]) for case in CASES}
        save_once(OUT / "parent-grades.json", records)
        for case, r in records.items():
            print(case, r["applicable"], r.get("public"), {k: len(v) for k, v in r.get("mismatch_indices", {}).items()})

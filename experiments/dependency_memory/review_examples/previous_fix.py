"""Replay the previously reported one-condition SymPy fix on the wider input set."""
from ..issue_checks.replay import runtime_check
from ..repair_check_pilot.intake import read
from ..review_transfer.design import submission
from ..review_transfer.unit_power import CASE, NEW, OLD
from .common import OUT, PRIOR, save_once
from .restore import evaluate


def run():
    old_result = read(PRIOR / "unit-power.json")
    original = read(PRIOR / "formatting-methods.json")[CASE]["start"]["method"]
    patch = read(PRIOR / "episodes" / (old_result["submission"] + ".json"))
    method = submission(CASE, patch["answer"], original)
    assert method.count(OLD) == 1
    start = read(PRIOR / "formatting-sources.json")[CASE]["pins"]["start"]["commit"]
    result = evaluate(CASE, dict(start=start, method=method.replace(OLD, NEW)))
    assert result["module_sha256"] == old_result["results"]["adjusted"]["module_sha256"]
    assert len(result["mismatch_indices"]["primary"]) == 0 and result["public"]
    return result


def verify():
    previous = read(PRIOR / "unit-power.json")["results"]["adjusted"]
    saved = read(OUT / "previous-fix.json")
    controls = read(OUT / "controls.json")[CASE]
    ref = controls["runs"][controls["labels"]["next"]]
    assert saved["module_sha256"] == previous["module_sha256"] and saved["public"]
    for group, values in saved["outputs"].items():
        wrong = [i for i, (a, b) in enumerate(zip(values, ref["outputs"][group], strict=True)) if a != b]
        assert saved["mismatch_indices"][group] == wrong
    indices = saved["mismatch_indices"]["extension"]
    assert saved["mismatch_indices"]["primary"] == [] and saved["mismatch_indices"]["examples"] == []
    return [controls["inputs"]["extension"][i] for i in indices]


if __name__ == "__main__":
    runtime_check()
    result = run()
    save_once(OUT / "previous-fix.json", result)
    print("Previously reported SymPy fix:", {k: len(v) for k, v in result["mismatch_indices"].items()})

"""Grade calls on the historical checkout, substituting only the submitted method."""
import argparse
from concurrent.futures import ThreadPoolExecutor

from ..issue_checks.replay import example_run, runtime_check, suite_run
from ..repair_check_pilot.intake import read, sha
from ..review_transfer.design import CASES as TARGETS, NODES, submission, substitute
from ..review_transfer.grades import CHECKS, COUNTS
from ..review_transfer.grid import cells
from ..trace_repair.runtime import replace
from .common import CASES, OUT, PRIOR, checkout, outputs, save_once
from .design import EXAMPLES, schedule

CALLERS = {
    "click-2365": '''import click
def actual(values, option, required, shown, sensitive=True):
    kind = click.Choice(values, case_sensitive=sensitive)
    param = (click.Option(["--item"], type=kind, required=required, show_choices=shown)
             if option else click.Argument(["item"], type=kind, required=required))
    return kind.get_metavar(param)
''',
    "sympy-28696": '''from sympy import Float, Pow, Rational, Symbol, latex
special = {"x": Symbol("x"), "y+": Symbol("y", positive=True),
           "2/3": Rational(2, 3), "1.5f": Float("1.5")}
def actual(base, exponent, evaluate, short=False):
    return latex(Pow(special.get(base, base), exponent, evaluate=evaluate), fold_short_frac=short)
''',
}


def extension(case):
    if case == "sympy-28696":
        return [[base, e, evaluate, short]
                for base in (13, 17, -5, "2/3", "1.5f", "y+") for e in (-1, -2, -3, 2)
                for evaluate in (True, False) for short in (False, True)]
    choices = [[], ["red"], ["red", "red"], ["red", "blue", "red"], [2, 2],
               ["2", 2], ["Red", "red"], [2, 3.5, "red", "red"]]
    return [[values, option, required, shown, sensitive] for values in choices
            for option in (True, False) for required in (True, False)
            for shown in ((True, False) if option else (True,)) for sensitive in (True, False)]


def arguments(case):
    return {"primary": [args for args, _ in cells(case, historical=True)],
            "extension": extension(case), "examples": EXAMPLES[case]}


def methods(case, stage, material):
    result = {name: material[name]["method"] for name in ("start", "next")}
    invalid = {}
    if stage == "editors":
        for row in (r for r in schedule() if r["case"] == case):
            identity = row["id"]
            path = OUT / "episodes" / (identity + ".json")
            if not path.exists():
                invalid[identity] = "not dispatched"
                continue
            receipt = read(path)
            if receipt["status"] != "answered":
                invalid[identity] = receipt["status"]
                continue
            try:
                result[identity] = submission(case, receipt["answer"], result["start"])
            except (ValueError, TypeError, SyntaxError) as error:
                invalid[identity] = type(error).__name__
    return result, invalid


def grade(case, stage):
    material = read(PRIOR / "formatting-methods.json")[case]
    programs, invalid = methods(case, stage, material)
    labels = {name: sha(method.encode()) for name, method in programs.items()}
    groups = arguments(case)
    inputs = sum(groups.values(), [])
    assert len(groups["primary"]) == 48 and len(groups["extension"]) == 96 and len(inputs) == 146
    cls, fn, _ = TARGETS[case]
    results = {}
    with checkout(case) as (task, source, root, module, _):
        path = root / source["path"]
        testfile = root / source["test"]
        old_test = testfile.read_bytes()
        assert sha(old_test) == source["pins"]["start"]["test_sha256"]
        replace(testfile, substitute(old_test.decode(), material["next"]["test"], NODES[case]).encode())
        for label, method in programs.items():
            key = labels[label]
            if key in results:
                continue
            candidate = substitute(module.decode(), method, fn, cls).encode()
            compile(candidate, source["path"], "exec")
            replace(path, candidate)
            check = example_run(task, root, CHECKS[case])
            if check["rc"] or check["status"] in ("unreached", "timeout", "host failure"):
                raise ValueError((case, label, "public checks", check))
            strings, _ = outputs(task, root, CALLERS[case], inputs)
            revised = suite_run(task, root, [source["test"] + "::" + NODES[case]])
            if len(revised["cases"]) != COUNTS[case][1] or not set(revised["cases"].values()) <= {"passed", "failure", "error"}:
                raise ValueError((case, label, "revised suite", revised))
            results[key] = dict(module_sha256=sha(candidate), public_status=check["status"],
                                public_assertions=check["assertions"], revised=revised["cases"],
                                outputs=dict(primary=strings[:48], extension=strings[48:144], examples=strings[144:]))
    reference = results[labels["next"]]["outputs"]
    assert reference["primary"] == [expected for _, expected in cells(case, historical=True)]
    assert reference["examples"] == read(OUT / "observations.json")[case]["values"]
    assert all(isinstance(v, str) for group in reference.values() for v in group)
    for run in results.values():
        run["mismatch_indices"] = {name: [i for i, (a, b) in enumerate(zip(values, reference[name], strict=True)) if a != b]
                                   for name, values in run["outputs"].items()}
    record = dict(inputs=groups, caller_sha256=sha(CALLERS[case].encode()), labels=labels,
                  invalid=invalid, runs=results)
    if stage == "editors":
        controls = read(OUT / "controls.json")[case]
        assert all(r == results[k] for k, r in controls["runs"].items())
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "editors"))
    stage = parser.parse_args().stage
    runtime_check()
    with ThreadPoolExecutor(max_workers=2) as pool:
        data = dict(zip(CASES, pool.map(lambda case: grade(case, stage), CASES), strict=True))
    save_once(OUT / (stage + ".json"), data)
    for case, entry in data.items():
        print(case, len(entry["labels"]), "applicable", len(entry["invalid"]), "unavailable or invalid")


if __name__ == "__main__":
    main()

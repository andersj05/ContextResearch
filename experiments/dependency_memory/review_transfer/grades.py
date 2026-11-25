"""Run the public checks and both dated upstream grades on each distinct submitted method."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import example_run, extract_checkout, runtime_check, suite_run
from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import archive, members
from .design import CASES, NODES, submission, substitute
from .format_sources import selected
from .frame import OUT, WORK

CHECKS = {
    "click-2365": '''import click
def option_help(values, shown):
    param = click.Option(["--item"], type=click.Choice(values), show_choices=shown)
    cmd = click.Command("demo", params=[param])
    return param.get_help_record(click.Context(cmd))[0]
assert option_help(["north", "south"], False) == "--item [TEXT]"
assert option_help(["north", 2], False) == "--item [TEXT|INTEGER]"
assert option_help(["north"], True) == "--item [north]"
assert option_help(["north", "south"], True) == "--item [north|south]"
for required, expected in [(True, "{north|south}"), (False, "[north|south]")]:
    choice = click.Choice(["north", "south"])
    arg = click.Argument(["item"], type=choice, required=required)
    assert choice.get_metavar(arg) == expected
''',
    "sympy-28696": r'''from sympy import Pow, Symbol, latex
x = Symbol("x")
assert latex(Pow(3, -2, evaluate=False)) == r"\frac{1}{3^{2}}"
assert latex(Pow(3, -2)) == r"\frac{1}{9}"
assert latex(Pow(x, -2, evaluate=False)) == r"\frac{1}{x^{2}}"
assert latex(x**2) == "x^{2}"
''',
}
COUNTS = {"click-2365":(6,5), "sympy-28696":(4,1)}


def grade_case(case, mode):
    task = selected()[case]["task"]
    spec = read(OUT/"formatting-sources.json")[case]
    pin = spec["pins"]["start"]
    packed = archive(dict(task,rev=pin["commit"]),"rev")
    with packed.open("rb") as stream:
        assert hashlib.file_digest(stream,"sha256").hexdigest() == pin["archive_sha256"]
    material = read(OUT/"formatting-methods.json")[case]
    methods = {label:material[label]["method"] for label in ("start","next")}
    invalid = {}
    if mode == "editors":
        manifest = read(OUT/"formatting-freeze.json")
        for row in manifest["schedule"]:
            if row["case"] != case:
                continue
            key = row["id"]
            path = OUT/"episodes"/(key+".json")
            if not path.exists():
                invalid[key] = "not dispatched"
                continue
            receipt = read(path)
            if receipt["status"] != "answered":
                invalid[key] = receipt["status"]
                continue
            try:
                methods[key] = submission(case, receipt["answer"], methods["start"])
            except (SyntaxError, ValueError, TypeError) as err:
                invalid[key] = type(err).__name__
    labels = {k:sha(v.encode()) for k,v in methods.items()}
    cls, fn, _ = CASES[case]
    n_behavior, n_upstream = COUNTS[case]
    by_digest = {}
    with tempfile.TemporaryDirectory(dir=WORK,prefix=case+"-") as tmp:
        root = Path(tmp)
        with ZipFile(packed) as z:
            extract_checkout(z,members(z),root)
        modpath, testpath = root/spec["path"], root/spec["test"]
        mod, test = modpath.read_bytes().decode(), testpath.read_bytes().decode()
        assert sha(mod.encode()) == pin["source_sha256"] and sha(test.encode()) == pin["test_sha256"]
        assets = {"start":test, "next":substitute(test,material["next"]["test"],NODES[case]),
                  "merge":substitute(test,material["merge_test"],NODES[case])}
        for label, method in methods.items():
            digest = labels[label]
            if digest in by_digest:
                continue
            new = substitute(mod,method,fn,cls)
            compile(new,spec["path"],"exec")
            replace(modpath,new.encode())
            behavior = example_run(task,root,CHECKS[case])
            if behavior["rc"] or behavior["status"] in ("host failure","timeout","unreached"):
                raise ValueError((case,label,behavior))
            outcomes = {}
            for test_id, source in {sha(v.encode()):v for v in assets.values()}.items():
                replace(testpath,source.encode())
                result = suite_run(task,root,[spec["test"]+"::"+NODES[case]])
                if len(result["cases"]) != n_upstream or not set(result["cases"].values()) <= {"passed","failure","error"}:
                    raise ValueError((case,label,result))
                outcomes[test_id] = result
            by_digest[digest] = dict(module_sha256=sha(new.encode()),public=behavior,
                passed_public=behavior["status"]=="pass" and behavior["assertions"]==n_behavior,
                historical={k:outcomes[sha(v.encode())] for k,v in assets.items()})
    control = by_digest[labels["next"]]
    return dict(qualified=(not by_digest[labels["start"]]["passed_public"] and control["passed_public"]
                           and all(v=="passed" for v in control["historical"]["next"]["cases"].values())),
                labels=labels, invalid=invalid, runs=by_digest)


def stable(data):
    if isinstance(data,dict):
        return {k:stable(v) for k,v in data.items() if k not in ("seconds","detail")}
    return data


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=("controls","editors"))
    stage = p.parse_args().stage
    runtime_check()
    cases = list(CASES) if stage == "controls" else read(OUT/"formatting-freeze.json")["qualified"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(zip(cases,pool.map(lambda c:grade_case(c,stage),cases)))
    path = OUT/("formatting-"+stage+".json")
    if path.exists():
        assert stable(read(path)) == stable(results)
    else:
        save(path,results)
    for case,v in results.items():
        print(case,"qualified",v["qualified"],"evaluated",len(v["labels"]),"unique",len(v["runs"]),flush=True)


if __name__ == "__main__":
    main()

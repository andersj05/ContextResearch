"""Verify every distinct editor method on the separately specified 48-cell grids."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from ..issue_checks.replay import example_run, extract_checkout, runtime_check
from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import archive, members
from .design import CASES, submission, substitute
from .format_sources import selected
from .frame import OUT, WORK


def cells(case, historical=False):
    data = []
    if case == "click-2365":
        choices = [
            (["north"], ["north"], ["TEXT"]),
            (["north","south"], ["north","south"], ["TEXT"]),
            ([1,2], ["1","2"], ["INTEGER"]),
            ([2.0,3.5], ["2.0","3.5"], ["FLOAT"]),
            ([False,True], ["False","True"], ["BOOLEAN"]),
            (["west",1], ["west","1"], ["TEXT","INTEGER"]),
            ([1,"west","west"], ["1","west"], ["INTEGER","TEXT"]),
            (["left","left"], ["left"], ["TEXT"]),
        ]
        for values, literals, types in choices:
            for opt in (True,False):
                for required in (True,False):
                    for show in ((True,False) if opt else (True,)):
                        labels = types if opt and not show else literals
                        if historical and (not opt or show):
                            labels = list(map(str,values))
                        left,right = ("{","}") if required and not opt else ("[","]")
                        data.append([[values,opt,required,show],left+"|".join(labels)+right])
    else:
        for base in (2,3,5,7,11,"x"):
            for exp in (-1,-2,-3,2):
                for evaluate in (True,False):
                    if exp < 0:
                        denom = (str(base**-exp) if evaluate and isinstance(base,int) else
                                 str(base) if exp == -1 else f"{base}^{{{-exp}}}")
                        expected = r"\frac{1}{" + denom + "}"
                    elif evaluate and isinstance(base,int):
                        expected = str(base**exp)
                    else:
                        expected = f"{base}^{{{exp}}}"
                    data.append([[base,exp,evaluate],expected])
    if len(data) != 48:
        raise ValueError("grid coverage")
    return data


CALLS = {
    "click-2365":'''import click
def actual(values, option, required, shown):
    kind = click.Choice(values)
    param = (click.Option(["--item"], type=kind, required=required, show_choices=shown)
             if option else click.Argument(["item"], type=kind, required=required))
    return kind.get_metavar(param)
''',
    "sympy-28696":'''from sympy import Pow, Symbol, latex
def actual(base, power, evaluate):
    return latex(Pow(Symbol("x") if base == "x" else base, power, evaluate=evaluate))
''',
}


def check(case, historical=False):
    return CALLS[case]+"\ncases = "+repr(cells(case,historical))+'''
failures = []
for idx, (args, expected) in enumerate(cases):
    try:
        same = actual(*args) == expected
    except Exception:
        same = False
    if not same:
        failures.append(idx)
assert not failures, "GRID_FAILURES=" + str(failures)
'''


def evaluate(case, stage):
    task = selected()[case]["task"]
    spec = read(OUT/"formatting-sources.json")[case]
    material = read(OUT/"formatting-methods.json")[case]
    original = material["start"]["method"]
    grades = read(OUT/("formatting-"+stage+".json"))[case]
    pin = spec["pins"]["start"]
    zipped = archive(dict(task,rev=pin["commit"]),"rev")
    with zipped.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest() == pin["archive_sha256"]
    cls, fn, _ = CASES[case]
    outcomes = {}
    programs = {"initial":check(case),"historical":check(case,True)}
    with tempfile.TemporaryDirectory(dir=WORK,prefix="grid-") as tmp:
        root = Path(tmp)
        with ZipFile(zipped) as z:
            extract_checkout(z,members(z),root)
        target = root/spec["path"]
        source = target.read_bytes().decode()
        for key, digest in grades["labels"].items():
            if digest in outcomes:
                continue
            if key in ("start","next"):
                method = material[key]["method"]
            else:
                method = submission(case,read(OUT/"episodes"/(key+".json"))["answer"],original)
            module = substitute(source,method,fn,cls).encode()
            assert sha(module) == grades["runs"][digest]["module_sha256"]
            replace(target,module)
            distinct = {}
            for program in dict.fromkeys(programs.values()):
                rec = example_run(task,root,program)
                if rec["status"]=="pass" and rec["assertions"]==1:
                    failed = []
                elif rec["status"]=="assertion failed" and "AssertionError: GRID_FAILURES=" in rec["detail"]:
                    failed = json.loads(rec["detail"].rsplit("AssertionError: GRID_FAILURES=",1)[1])
                    assert failed and failed == sorted(set(failed)) and all(i in range(48) for i in failed)
                else:
                    raise ValueError((case,key,rec))
                distinct[program] = {"failed_indices":failed,"matched":48-len(failed)}
            outcomes[digest] = {k:distinct[v] for k,v in programs.items()}
    return {"cells":{k:cells(case,k=="historical") for k in programs},
            "program_sha256":{k:sha(v.encode()) for k,v in programs.items()},"runs":outcomes}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage",choices=("controls","editors"))
    stage = p.parse_args().stage
    runtime_check()
    cases = read(OUT/"formatting-freeze.json")["qualified"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(zip(cases,pool.map(lambda case:evaluate(case,stage),cases)))
    path = OUT/("grid-controls.json" if stage=="controls" else "grid.json")
    if stage=="editors":
        controls = read(OUT/"grid-controls.json")
        assert all(v==results[case]["runs"][k] for case in cases for k,v in controls[case]["runs"].items())
    if path.exists():
        assert read(path) == results
    else:
        save(path,results)
    print({k:len(v["runs"]) for k,v in results.items()})
    if stage == "editors":
        summary = summarize()
        path = OUT/"grid-summary.json"
        if path.exists():
            assert read(path) == summary
        else:
            save(path,summary)
        print(summary)


def summarize():
    data = read(OUT/"grid.json")
    grades = read(OUT/"formatting-editors.json")
    manifest = read(OUT/"formatting-freeze.json")
    result = {}
    for case, v in data.items():
        for k in ("initial","historical"):
            assert v["cells"][k]==cells(case,k=="historical") and v["program_sha256"][k]==sha(check(case,k=="historical").encode())
        assert set(v["runs"])==set(grades[case]["labels"].values())
        for row in (r for entry in v["runs"].values() for r in entry.values()):
            failed = row["failed_indices"]
            assert failed == sorted(set(failed)) and all(i in range(48) for i in failed)
            assert row["matched"] == 48-len(failed)
        by_arm = {}
        differs = []
        for row in manifest["schedule"]:
            if row["case"] != case:
                continue
            key, arm = row["id"],row["arm"]
            counts = by_arm.setdefault(arm,{"assigned":0,"applicable":0,"initial_pass":0,"historical_pass":0,
                                           "initial_cell_matches":0,"historical_cell_matches":0})
            counts["assigned"] += 1
            if key in grades[case]["invalid"]:
                continue
            counts["applicable"] += 1
            digest = grades[case]["labels"][key]
            for kind in ("initial","historical"):
                n = v["runs"][digest][kind]["matched"]
                counts[kind+"_pass"] += n==48
                counts[kind+"_cell_matches"] += n
                if (n==48)!=grades[case]["runs"][digest]["passed_public"]:
                    differs.append([key,kind])
        result[case] = {"arms":by_arm,"differences_from_public":differs,
                        "control_matches":{k:{g:r["matched"] for g,r in v["runs"][grades[case]["labels"][k]].items()}
                                           for k in ("start","next")}}
    return result


if __name__=="__main__":
    main()

"""Test a single conditional edit against the original grids and a frozen parameter extension."""
from concurrent.futures import ThreadPoolExecutor
from difflib import unified_diff
import json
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
from .grades import CHECKS
from .grid import CALLS, cells

CASE = "sympy-28696"
OLD = "if (base_expr.is_Integer or base_expr.is_Float) and abs_exp.is_Integer:"
NEW = "if (base_expr.is_Integer or base_expr.is_Float) and abs_exp.is_Integer and abs_exp != 1:"


def extension():
    result = []
    for base in (12,18,25):
        for magnitude in range(1,6):
            for evaluate in (True,False):
                denominator = (str(base**magnitude) if evaluate else str(base) if magnitude==1
                               else f"{base}^{{{magnitude}}}")
                result.append([[base,-magnitude,evaluate],r"\frac{1}{"+denominator+"}"])
    return result


def one(label, method, spec, material):
    task = selected()[CASE]["task"]
    pin = spec["pins"]["start"]
    cls,fn,_ = CASES[CASE]
    with tempfile.TemporaryDirectory(prefix="unit-power-",dir=WORK) as tmp:
        root = Path(tmp)
        with ZipFile(archive(dict(task,rev=pin["commit"]),"rev")) as z:
            extract_checkout(z,members(z),root)
        target = root/spec["path"]
        original = target.read_bytes()
        assert sha(original)==pin["source_sha256"]
        module = substitute(original.decode(),method,fn,cls).encode()
        replace(target,module)
        public = example_run(task,root,CHECKS[CASE])
        assert public["rc"]==0
        cellset = cells(CASE)+extension()
        assert len(cellset)==78
        program = CALLS[CASE]+"\nimport json\ncells = "+repr(cellset)+'''
wrong = {}
for i,(args,expected) in enumerate(cells):
    value = actual(*args)
    if value != expected:
        wrong[i] = value
assert not wrong, "UNIT_POWER=" + json.dumps(wrong)
'''
        verdict = example_run(task,root,program)
        wrong = {}
        if verdict["status"]!="pass":
            if "AssertionError: UNIT_POWER=" not in verdict["detail"]:
                raise ValueError((label,verdict))
            wrong = json.loads(verdict["detail"].rsplit("AssertionError: UNIT_POWER=",1)[1])
        assert verdict["rc"]==0 and verdict["assertions"]==1
        tests = {}
        testpath = root/spec["test"]
        oldtest=testpath.read_bytes().decode()
        for side in ("start","next"):
            replace(testpath,substitute(oldtest,material[side]["test"],NODES[CASE]).encode())
            result = suite_run(task,root,[spec["test"]+"::"+NODES[CASE]])
            assert len(result["cases"])==1 and set(result["cases"].values())<={"passed","failure"}
            tests[side]=result["cases"]
        return dict(module_sha256=sha(module),public={k:public[k] for k in ("status","assertions")},
                    tests=tests,mismatched_outputs=wrong,original_matches=48-sum(int(k)<48 for k in wrong),
                    extension_matches=30-sum(int(k)>=48 for k in wrong))


def main():
    runtime_check()
    spec=read(OUT/"formatting-sources.json")[CASE]
    material=read(OUT/"formatting-methods.json")[CASE]
    schedule=read(OUT/"formatting-freeze.json")["schedule"]
    identity=next(r["id"] for r in schedule if r["case"]==CASE and r["arm"]=="decision")
    original=submission(CASE,read(OUT/"episodes"/(identity+".json"))["answer"],material["start"]["method"])
    assert original.count(OLD)==1
    methods={"submitted":original,"adjusted":original.replace(OLD,NEW),"historical":material["next"]["method"]}
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=dict(zip(methods,pool.map(lambda label:one(label,methods[label],spec,material),methods)))
    data=dict(case=CASE,submission=identity,original_grid_size=48,additional_cells=extension(),
              diff="".join(unified_diff(original.splitlines(True),methods["adjusted"].splitlines(True),
                                       fromfile="submitted",tofile="adjusted")),results=results)
    path=OUT/"unit-power.json"
    if path.exists():
        assert read(path)==data
    else:
        save(path,data)
    print({k:(v["original_matches"],v["extension_matches"],v["tests"]) for k,v in results.items()})


def verify():
    data=read(OUT/"unit-power.json")
    grades=read(OUT/"formatting-editors.json")[CASE]
    grid=read(OUT/"grid.json")[CASE]
    first=next(r["id"] for r in read(OUT/"formatting-freeze.json")["schedule"]
               if r["case"]==CASE and r["arm"]=="decision")
    assert data["case"]==CASE and data["submission"]==first and data["additional_cells"]==extension()
    method=read(OUT/"formatting-methods.json")[CASE]["start"]["method"]
    submitted=submission(CASE,read(OUT/"episodes"/(first+".json"))["answer"],method)
    assert submitted.count(OLD)==1
    diff="".join(unified_diff(submitted.splitlines(True),submitted.replace(OLD,NEW).splitlines(True),
                              fromfile="submitted",tofile="adjusted"))
    assert diff==data["diff"] and data["original_grid_size"]==48
    for label,identity in (("submitted",first),("historical","next")):
        digest=grades["labels"][identity]
        record=data["results"][label]
        assert record["module_sha256"]==grades["runs"][digest]["module_sha256"]
        assert record["original_matches"]==grid["runs"][digest]["historical"]["matched"]
    for v in data["results"].values():
        ids={int(k) for k in v["mismatched_outputs"]}
        assert ids<=set(range(78))
        assert v["original_matches"]==48-len(ids&set(range(48)))
        assert v["extension_matches"]==30-len(ids&set(range(48,78)))
    return {k:[v["original_matches"],v["extension_matches"]] for k,v in data["results"].items()}


if __name__=="__main__":
    main()

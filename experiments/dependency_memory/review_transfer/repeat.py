"""Reapply the recorded replacement at its unique literal location and repeat the public grade."""
import ast
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
from textwrap import dedent, indent
from zipfile import ZipFile

from ..issue_checks.replay import example_run, extract_checkout, runtime_check
from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import archive, members
from .design import CASES
from .format_sources import selected
from .frame import OUT, WORK
from .grades import CHECKS, COUNTS


def one(case):
    task = selected()[case]["task"]
    spec = read(OUT/"formatting-sources.json")[case]
    material = read(OUT/"formatting-methods.json")[case]
    pin = spec["pins"]["start"]
    manifest = read(OUT/"formatting-freeze.json")
    results, labels = {}, {}
    with tempfile.TemporaryDirectory(prefix="repeat-",dir=WORK) as tmp:
        root = Path(tmp)
        with ZipFile(archive(dict(task,rev=pin["commit"]),"rev")) as z:
            extract_checkout(z,members(z),root)
        target = root/spec["path"]
        source, old = target.read_bytes(),material["start"]["method"].encode()
        assert sha(source)==pin["source_sha256"] and source.count(old)==1
        for row in manifest["schedule"]:
            if row["case"]!=case:
                continue
            data = read(OUT/"episodes"/(row["id"]+".json"))
            if data["status"]!="answered":
                labels[row["id"]]=None
                continue
            try:
                answer = data["answer"]
                if answer.strip()=="UNCHANGED":
                    replacement = old
                else:
                    plain = dedent(answer.strip("\n")).rstrip()
                    fn, = ast.parse(plain).body
                    if not isinstance(fn,ast.FunctionDef) or fn.name!=CASES[case][1] or fn.decorator_list:
                        raise ValueError("not a replacement method")
                    replacement = (indent(plain,"    ")+"\n").encode()
                module = source.replace(old,replacement,1)
                compile(module,spec["path"],"exec")
            except (ValueError,SyntaxError,TypeError):
                labels[row["id"]]=None
                continue
            digest = sha(module)
            labels[row["id"]] = digest
            if digest not in results:
                replace(target,module)
                observation = example_run(task,root,CHECKS[case])
                assert observation["rc"]==0
                results[digest] = {k:observation[k] for k in ("status","assertions")}
        return dict(labels=labels,runs=results)


def verify():
    repeat = read(OUT/"public-repeat.json")
    grades = read(OUT/"formatting-editors.json")
    n=0
    for case, v in repeat.items():
        for label, digest in v["labels"].items():
            if digest is None:
                assert label in grades[case]["invalid"]
                continue
            record=grades[case]["runs"][grades[case]["labels"][label]]
            observed=v["runs"][digest]
            assert digest==record["module_sha256"]
            assert observed=={k:record["public"][k] for k in ("status","assertions")}
            assert record["passed_public"]==(observed["status"]=="pass" and observed["assertions"]==COUNTS[case][0])
            n+=1
    return n


if __name__=="__main__":
    runtime_check()
    cases=read(OUT/"formatting-freeze.json")["qualified"]
    with ThreadPoolExecutor(max_workers=2) as pool:
        output=dict(zip(cases,pool.map(one,cases)))
    path=OUT/"public-repeat.json"
    if path.exists():
        assert read(path)==output
    else:
        save(path,output)
    print({case:{arm:sum(v["runs"][d]["status"]=="pass" for k,d in v["labels"].items() if k.endswith("-"+arm) and d)
                       for arm in ("decision","full","without")} for case,v in output.items()})
    if (OUT/"formatting-editors.json").exists():
        print("cross-checked",verify(),"applicable patches")

"""Score frozen submissions twice. The second pass applies exported unified patches."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import difflib
import math
from pathlib import Path
import re

from ..repair_check_pilot.intake import read, save, sha
from .editor import allocation, history, key, reset_files, task_table, totals
from .frame import OUT
from .intake_flow import qualification
from .runtime import accepted, replace, run, tree
from .sources import checkout


def line_hits(task, kit):
    rel = task["file"]
    old = (checkout(task)/rel).read_text(encoding="utf-8-sig").splitlines()
    fixed = accepted(task).decode("utf-8-sig").splitlines()
    touched = set()
    for kind, a, b, _, _ in difflib.SequenceMatcher(None,old,fixed,autojunk=False).get_opcodes():
        if kind != "equal":
            touched.update(range(a+1,b+1) if a<b else [max(1,min(len(old),a+1))])
    where = None
    shown = set()
    for line in kit["source"].splitlines():
        header = re.fullmatch(r"(.*?\.py) \(.*\)",line)
        if header:
            where = header[1]
        elif where == rel and (m:=re.match(r"^(\d+): ",line)):
            shown.add(int(m[1]))
    return {"file_shown":bool(shown), "changed_line_shown":bool(touched & shown),
            "changed_lines_shown":sorted(touched & shown)}


def export(task, arm, root, touched):
    result = {}
    for rel in sorted(touched):
        original = (checkout(task)/rel).read_text(encoding="utf8")
        path = root/rel
        new = path.read_text(encoding="utf8")
        if original != new:
            delta = list(difflib.unified_diff(original.splitlines(True),new.splitlines(True),
                                              fromfile="a/"+rel,tofile="b/"+rel))
            result[rel] = {"unified_lines":delta,"utf8_sha256":sha(new.encode())}
    save(OUT / "patches" / (key(task,arm)+".json"),result)
    return result


def import_patch(root, files):
    for rel, patch in files.items():
        lines = (root/rel).read_text(encoding="utf8").splitlines(True)
        out = []
        pos = 0
        for item in patch["unified_lines"][2:]:
            if item.startswith("@@"):
                m = re.match(r"@@ -(\d+)(?:,(\d+))? \+",item)
                start = int(m[1]) - (m[2] != "0")
                if start < pos:
                    raise ValueError("overlapping hunk")
                out.extend(lines[pos:start])
                pos=start
            elif item[0] in " -":
                if lines[pos] != item[1:]:
                    raise ValueError("preimage mismatch")
                if item[0] == " ":
                    out.append(lines[pos])
                pos+=1
            elif item.startswith("+"):
                out.append(item[1:])
            else:
                raise ValueError("unexpected unified-diff line")
        data = "".join(out+lines[pos:]).encode()
        if sha(data) != patch["utf8_sha256"]:
            raise ValueError("postimage mismatch")
        replace(root/rel,data)


def grade(task, arm, repeat):
    name = key(task,arm)
    dest = OUT / ("regrade" if repeat else "grades") / (name+".json")
    if dest.exists():
        return
    q = read(qualification(task["id"]))
    past = history(task,arm)
    if not past or not past[-1]["stop"]:
        raise ValueError("episode has no terminal submission: "+name)
    public_kit = read(OUT/"starters"/(name+".json"))
    root = tree(task, ("regrade-" if repeat else "grade-")+arm, private=True)
    touched = {e["path"] for op in past for e in op["edits"]}
    if repeat:
        for rel in touched:
            replace(root/rel,(checkout(task)/rel).read_bytes())
        patch = read(OUT / "patches" / (name+".json"))
        import_patch(root,patch)
    else:
        reset_files(task,root,past,[])
        patch = export(task,arm,root,touched)
    observed = run(task,root,"test",scope=q["scope"],timeout=100)
    head = next(r["head"] for r in q["controls"] if r["scope"]==q["scope"])
    required = [n for n,s in head["cases"].items() if s=="passed"]
    missing = sorted(n for n in required if observed["cases"].get(n)!="passed")
    passed = bool(required) and observed["rc"] == 0 and not missing and not (
        {"error","failure"}.intersection(observed["cases"].values()))
    result = {"episode":name,"passed":passed,"missing_or_failed":missing,"run":observed}
    if not repeat:
        # Run this secondary diagnostic on the actual public submission tree.
        public = tree(task,arm)
        reset_files(task,public,past,[])
        result.update(public=run(task,public,"example",check=q["check"]),touched=sorted(patch),
                      cost=totals(public_kit,past),turns=len(past),stop=past[-1]["stop"],
                      unknown_usage=sum(op["tokens"] is None for op in past),**line_hits(task,public_kit))
    save(dest,result)
    print(name,"repeat" if repeat else "score",passed,flush=True)


def exact_range(w,n):
    if not n:
        return [0.,1.]
    def invert(k):
        lo,hi=0.,1.
        for _ in range(70):
            p=(lo+hi)/2
            tail=sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1))
            if tail<.025:
                lo=p
            else:
                hi=p
        return (lo+hi)/2
    return [invert(w) if w else 0.,1-invert(n-w) if w<n else 1.]


def summarize():
    table = task_table()
    records = []
    for task in table.values():
        row = {"id":task["id"],"repo":task["repo"],"issue":task["issue"]}
        for arm in ("ordinary","trace"):
            name=key(task,arm)
            a=read(OUT/"grades"/(name+".json"))
            b=read(OUT/"regrade"/(name+".json"))
            row[arm]={k:a[k] for k in ("passed","turns","stop","cost","touched","file_shown","changed_line_shown","unknown_usage")}
            row[arm].update(public_pass=a["public"]["status"]=="pass",
                            same_named_grades=a["run"]["cases"]==b["run"]["cases"] and a["run"]["rc"]==b["run"]["rc"],
                            repeat_passed=b["passed"])
        records.append(row)
    wins=sum(r["trace"]["passed"] and not r["ordinary"]["passed"] for r in records)
    losses=sum(r["ordinary"]["passed"] and not r["trace"]["passed"] for r in records)
    d=wins+losses
    p=min(1.,2*sum(math.comb(d,j) for j in range(min(wins,losses)+1))/2**d) if d else 1.
    nets=Counter()
    for r in records:
        nets[r["repo"]]+=int(r["trace"]["passed"])-int(r["ordinary"]["passed"])
    stats={"issues":len(records),"ordinary":sum(r["ordinary"]["passed"] for r in records),
           "trace":sum(r["trace"]["passed"] for r in records),"trace_only":wins,"ordinary_only":losses,
           "paired_sign_p":p,"conditional_win_95":exact_range(wins,d),"repository_net":dict(nets),
           "expansion_gate":wins>losses and sum(n>0 for n in nets.values())>=2 and p<=.05}
    save(OUT/"results.json",{"summary":stats,"issues":records})
    print(stats)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["grade","repeat","summarize"])
    args=p.parse_args()
    if args.action=="summarize":
        summarize()
    else:
        table=task_table()
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda r:grade(table[r["id"]],r["arm"],args.action=="repeat"),allocation()))

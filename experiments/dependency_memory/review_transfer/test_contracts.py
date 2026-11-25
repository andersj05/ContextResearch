"""Locate exception assertions in changed test scopes and compare with the pinned parent."""
import ast
from collections import Counter
from difflib import SequenceMatcher, unified_diff
from itertools import chain
import re

from experiments.dependency_memory.repair_check_pilot.intake import read, save
from experiments.dependency_memory.review_transfer.capture import pack, unpack
from experiments.dependency_memory.review_transfer.frame import OUT, WORK

RAISES = {"raises", "assertRaises", "assertRaisesRegex", "assertRaisesRegexp"}
HINT = re.compile(r"raises|exception|\b\w*Error\b|\.value\b|\.match\(|\.args\b|except\s", re.I)


def name(expr):
    return getattr(expr, "attr", getattr(expr, "id", ""))


def assertions(text):
    """Collect calls with the full input under a context manager, not only its header."""
    tree = ast.parse(text)
    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    result = []
    for call in ast.walk(tree):
        if not isinstance(call, ast.Call) or name(call.func) not in RAISES or not call.args:
            continue
        method = name(call.func)
        expr = parents.get(call)
        manager = parents.get(expr) if isinstance(expr, ast.withitem) else None
        scope = manager or call
        names = []
        func = None
        ancestor = call
        while ancestor in parents:
            ancestor = parents[ancestor]
            if isinstance(ancestor, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                names.insert(0, ancestor.name)
                if func is None and isinstance(ancestor, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    func = ancestor
        msg = [kw.value for kw in call.keywords if kw.arg == "match"]
        if method.startswith("assertRaisesReg") and len(call.args) > 1:
            msg.append(call.args[1])
        captured = expr.optional_vars if manager else (
            expr.targets[0] if isinstance(expr, ast.Assign) and len(expr.targets) == 1 else None)
        additional = []
        if func and isinstance(captured, ast.Name):
            for n in ast.walk(func):
                if isinstance(n, ast.Assert) or (isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)):
                    if n.lineno > scope.end_lineno and any(isinstance(v, ast.Name) and v.id == captured.id for v in ast.walk(n)):
                        additional.append(n)
        result.append(dict(test="::".join(names), line=call.lineno, scope_end=scope.end_lineno,
                           call=ast.unparse(call), type=ast.unparse(call.args[0]),
                           pattern=[ast.unparse(v) for v in msg], body=ast.unparse(scope),
                           captured_checks=[dict(line=n.lineno, end=n.end_lineno, text=ast.unparse(n)) for n in additional]))
    return result


def key(a):
    return (a["test"], a["body"], tuple(v["text"] for v in a["captured_checks"]))


def compare(base, head):
    before, after = base.splitlines(), head.splitlines()
    changed = set(chain.from_iterable(range(j+1, k+1) for op, _, _, j, k in
                        SequenceMatcher(None, before, after, autojunk=False).get_opcodes() if op != "equal"))
    old, new = assertions(base), assertions(head)
    available = Counter(key(a) for a in old)
    candidates = []
    for a in new:
        same = available[key(a)] > 0
        if same:
            available[key(a)] -= 1
        touched = any(i in changed for i in range(a["line"], a["scope_end"]+1)) or any(
            i in changed for v in a["captured_checks"] for i in range(v["line"], v["end"]+1))
        if touched or not same:
            candidates.append(dict(**a, touched=touched, equivalent_in_parent=same,
                                   prior_in_test=[v for v in old if v["test"] == a["test"]]))
    hints = [[i, after[i-1].strip()] for i in sorted(changed) if HINT.search(after[i-1])]
    return dict(assertions=candidates, hints=hints,
                diff="\n".join(unified_diff(before, after, fromfile="parent", tofile="merge", lineterm="")))


def build():
    result, delta = [], {}
    for row in unpack(OUT/"discussions.json.gz"):
        task = row["task"]
        files = unpack(WORK/"test-blobs"/(task["id"]+".json.gz"))
        record = {"id": task["id"], "files": {}}
        for p, data in files.items():
            old, new = (data[k] or {"text": ""} for k in ("base","head"))
            entry = compare(old["text"], new["text"])
            delta[task["id"]+"/"+p] = entry.pop("diff")
            entry["blobs"] = {k:{a:b for a,b in v.items() if a != "text"} if v else None for k,v in data.items()}
            record["files"][p] = entry
        result.append(record)
    return result, delta


if __name__ == "__main__":
    result, delta = build()
    path = OUT/"test-contracts.json"
    if path.exists():
        assert read(path) == result
    else:
        save(path, result)
    path = OUT/"test-diffs.json.gz"
    if path.exists():
        assert unpack(path) == delta
    else:
        pack(path, delta)
    for row in result:
        for v in row["files"].values():
            if v["assertions"] or v["hints"]:
                print(row["id"], [(a["test"],a["call"],a["pattern"],a["equivalent_in_parent"])
                                   for a in v["assertions"]], v["hints"], flush=True)

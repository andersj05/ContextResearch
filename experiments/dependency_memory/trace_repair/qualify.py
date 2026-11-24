"""Qualify shared public examples and named independent regression tests."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import difflib
from pathlib import Path
import re
from zipfile import ZipFile

from ..repair_check_pilot import actors
from ..repair_check_pilot.grading import methods
from ..repair_check_pilot.intake import read, save
from .frame import OUT, WORK
from .intake_flow import qualification
from .runtime import accepted, replace, run, tree
from .sources import archive, checkout, members

# Public-only review; these reports supply the replacement operation itself.
PROPOSED = {"networkx-8399": "Reporter gives the exact conditional and its placement.",
            "networkx-8363": "Reporter proposes removing the node-shape handling and passing shapes to scatter.",
            "networkx-8055": "Reporter links the exact external fix commit and testcase.",
            "click-2730": "Reporter shows the changed get-help-record branch.",
            "more_itertools-1028": "Reporter supplies old and replacement condition verbatim."}


def changed_nodes(task, root):
    result = []
    for rel in task["tests"]:
        before, after = checkout(task) / rel, root / rel
        if not after.is_file():
            continue
        old = methods(before.read_text(encoding="utf-8-sig")) if before.exists() else {}
        for name, body in methods(after.read_text(encoding="utf-8-sig")).items():
            if old.get(name) != body:
                result.append(rel + "::" + name)
    return result


def dependency_change(task):
    names = {"pyproject.toml", "setup.cfg", "setup.py", "requirements.txt"}.intersection(task["changed_paths"])
    if not names:
        return ""
    with ZipFile(archive(task, "head")) as z:
        entries = members(z)
        for rel in sorted(names):
            before = checkout(task) / rel
            old = before.read_text(encoding="utf8").splitlines() if before.is_file() else []
            new = z.read(entries[rel]).decode().splitlines() if rel in entries else []
            additions = [s[2:] for s in difflib.ndiff(old, new) if s.startswith("+ ")]
            if any(re.search(r"(install_requires|dependencies\s*=|^\s*[\"']?[\w.-]+[<>=~])", s) for s in additions):
                return rel
    return ""


def clean(result):
    return result["rc"] == 0 and "passed" in result["cases"].values() and not {"failure", "error"}.intersection(result["cases"].values())


def qualify(task):
    key = task["id"]
    dest = qualification(key)
    if dest.exists():
        return
    record = {"id": key}
    def finish(state, **kwargs):
        save(dest, dict(record, state=state, **kwargs))
        print(key, state, flush=True)
    if key in PROPOSED:
        return finish("public report proposes patch", reason=PROPOSED[key])
    literal = OUT / "intake/literal" / (key + ".json")
    if literal.exists():
        check = read(literal)["check"]
        record["origin"] = "original issue"
    else:
        receipt = read(OUT / "episodes/writer" / (key + ".json"))
        check = receipt.get("answer", {}).get("check")
        record["origin"] = "issue-only writer"
    reason = actors.validate_probe(check, task["package"])
    if reason:
        return finish("no admissible public example", reason=reason)
    record["check"] = check
    if dependency_change(task):
        return finish("dependency metadata changed")
    base = checkout(task)
    original = run(task, base, "example", check=check)
    record["public_base"] = original
    if original["status"] not in ("exception", "assertion failed"):
        return finish("example did not fail on base")
    root = tree(task, "qualification", private=True)
    candidate = root / task["file"]
    base_code = (base / task["file"]).read_bytes()
    head_code = accepted(task)
    replace(candidate, head_code)
    try:
        fixed = run(task, root, "example", check=check)
        record["public_head"] = fixed
        if fixed["status"] != "pass" or not fixed["assertions"]:
            return finish("accepted source did not pass example")
        full = [rel for rel in task["tests"] if (root / rel).is_file()]
        record["controls"] = []
        for scope in (full, changed_nodes(task, root)):
            if not scope or any(s["scope"] == scope for s in record["controls"]):
                continue
            replace(candidate, head_code)
            head = run(task, root, "test", scope=scope)
            obs = dict(scope=scope, head=head)
            record["controls"].append(obs)
            if clean(head):
                replace(candidate, base_code)
                buggy = run(task, root, "test", scope=scope)
                obs["base"] = buggy
                failed = sorted(n for n, v in buggy["cases"].items() if v == "failure")
                if buggy["rc"] == 1 and "error" not in buggy["cases"].values() and failed and all(
                    head["cases"].get(n) == "passed" for n in failed
                ):
                    return finish("qualified", scope=scope, baseline_failures=failed)
        return finish("independent test controls did not qualify")
    finally:
        replace(candidate, base_code)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch", type=Path)
    args = p.parse_args()
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(qualify, read(args.batch)))

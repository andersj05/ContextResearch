"""Build the dated handoff packets and prepare exact test functions from the three dates."""
import ast
import random
from textwrap import dedent, indent
from zipfile import ZipFile

from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.sources import archive, members
from .capture import unpack
from .format_sources import CASES, selected
from .frame import OUT, WORK

ARMS = ("decision", "full", "without")
SEEDS = {"click-2365":236528696, "sympy-28696":286962365}
NODES = {"click-2365":"test_usage_show_choices", "sympy-28696":"test_issue_9216"}


def span(source, method, cls=None):
    nodes = ast.parse(source).body
    if cls:
        group, = [n for n in nodes if isinstance(n,ast.ClassDef) and n.name == cls]
        nodes = group.body
    target, = [n for n in nodes if isinstance(n,ast.FunctionDef) and n.name == method]
    return min([target.lineno]+[d.lineno for d in target.decorator_list])-1, target.end_lineno


def section(source, method, cls=None):
    lo, hi = span(source, method, cls)
    return "".join(source.splitlines(keepends=True)[lo:hi])


def substitute(source, replacement, method, cls=None):
    lo, hi = span(source, method, cls)
    lines = source.splitlines(keepends=True)
    return "".join(lines[:lo]) + replacement.rstrip() + "\n" + "".join(lines[hi:])


def submission(case, answer, original):
    if answer.strip() == "UNCHANGED":
        return original
    if len(answer.encode()) > 24_000:
        raise ValueError("method exceeds the submission allowance")
    func = dedent(answer.strip("\n")).rstrip()
    body = ast.parse(func).body
    if (len(body) != 1 or not isinstance(body[0],ast.FunctionDef)
            or body[0].name != CASES[case][1] or body[0].decorator_list):
        raise ValueError("expected exactly one replacement method")
    return indent(func,"    ")+"\n"


def sections():
    out = {}
    pins = read(OUT/"formatting-sources.json")
    for case,row in selected().items():
        cls, fn, _ = CASES[case]
        task, spec = row["task"], pins[case]
        content = {}
        for side, metadata in spec["pins"].items():
            packed = archive(dict(task,rev=metadata["commit"]),"rev")
            with ZipFile(packed) as z:
                entries = members(z)
                mod, test = (z.read(entries[p]) for p in (spec["path"],spec["test"]))
                assert (sha(mod),sha(test)) == (metadata["source_sha256"],metadata["test_sha256"])
                content[side] = {"method":section(mod.decode(),fn,cls),
                                 "test":section(test.decode(),NODES[case])}
        merged = unpack(WORK/"test-blobs"/(case+".json.gz"))[spec["test"]]["head"]
        content["merge_test"] = section(merged["text"],NODES[case])
        content["merge_test_blob"] = merged["oid"]
        out[case] = content
    return out


def render(case, spec, method, arm):
    messages = spec["messages"]
    bodies = []
    for m in {"full":messages,"decision":messages[-1:],"without":messages[:-1]}[arm]:
        header = f"{m['published']}  {m['author']}  ({m['kind']})"
        if m["edited"] and m["edited"] > m["published"]:
            header += "  edited "+m["edited"]
        if a := m.get("anchor"):
            header += f"\nOn {a['path']}, lines {a['start']}–{a['line']} at {a['commit'][:12]}:\n{a['text']}"
        bodies.append(header+"\n"+m["body"].strip())
    cls, fn, _ = CASES[case]
    issue = spec["issue"]
    return (f"You are the next editor on this {spec['repo']} pull request. Submit the production-method "
            "change you would make at this handoff, taking the issue, current implementation and "
            "review into account. You have one submission. Preserve the rest of the module.\n\n"
            f"Original issue: {issue['title']}\n{issue['body']}\n\nCurrent method in {spec['path']}, class {cls}:\n\n"
            +method+"\nReview at handoff (chronological)\n\n"+"\n\n---\n\n".join(bodies)
            +f"\n\nReturn the complete replacement def {fn} in the JSON answer string, including any docstring "
            "and body, without Markdown fences. You can return UNCHANGED if the method should stay as written.").replace("\r\n","\n")


def schedule(qualified):
    rng = {case:random.Random(SEEDS[case]) for case in qualified}
    result = []
    for block in range(1,7):
        for case in qualified:
            order = list(ARMS)
            rng[case].shuffle(order)
            for arm in order:
                result.append(dict(id=f"{case}-b{block:02}-{arm}",case=case,block=block,arm=arm))
    return result


def freeze():
    sources, material = read(OUT/"formatting-sources.json"), read(OUT/"formatting-methods.json")
    controls = read(OUT/"formatting-controls.json")
    qualified = [case for case in CASES if controls[case]["qualified"]]
    packet_dir = OUT/"packets"
    packet_dir.mkdir(exist_ok=True)
    manifest = dict(seeds=SEEDS,qualified=qualified,schedule=schedule(qualified),packets={})
    for case in qualified:
        for arm in ARMS:
            key = f"{case}-{arm}"
            raw = render(case,sources[case],material[case]["start"]["method"],arm).encode()
            path = packet_dir/(key+".txt")
            if path.exists():
                assert path.read_bytes() == raw
            else:
                path.write_bytes(raw)
            manifest["packets"][key] = dict(sha256=sha(raw), bytes=len(raw))
    path = OUT/"formatting-freeze.json"
    if path.exists():
        assert read(path)==manifest
    else:
        save(path, manifest)
    return manifest


if __name__=="__main__":
    path = OUT/"formatting-methods.json"
    if path.exists():
        assert read(path) == sections()
    else:
        save(path,sections())
    if (OUT/"formatting-controls.json").exists():
        print(freeze()["qualified"])

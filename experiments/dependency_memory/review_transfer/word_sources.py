"""Pin both sides of the only new wording constraint and the borderline review source."""
from ..repair_check_pilot.intake import read, save
from ..trace_repair.sources import pinned
from .blobs import fetch
from .capture import unpack
from .frame import OUT


def main():
    rows = {r["task"]["id"]:r for r in unpack(OUT/"discussions.json.gz")}
    contracts = read(OUT/"test-contracts.json")
    message_prs = [r["id"] for r in contracts if any(
        not a["equivalent_in_parent"] and (a["pattern"] or a["captured_checks"])
        for f in r["files"].values() for a in f["assertions"])]
    assert message_prs == ["sympy-28231"]
    for name in message_prs:
        task = rows[name]["task"]
        for rev in ("base","head"):
            pinned(task, rev)
    borderline = rows["sympy-28227"]
    task = borderline["task"]
    pins = [c["sha"] for c in borderline["commits"]]
    data = fetch(task["repo"], [(pin,task["file"]) for pin in pins])
    import ast
    for b in data:
        cls, = [v for v in ast.parse(b["text"]).body if isinstance(v,ast.ClassDef) and v.name == "BlockDiagMatrix"]
        method, = [v for v in cls.body if isinstance(v,ast.FunctionDef) and v.name == "__new__"]
        b["method"] = ast.get_source_segment(b.pop("text"),method)
    path = OUT/"borderline-validation.json"
    if path.exists():
        assert read(path) == data
    else:
        save(path,data)


if __name__ == "__main__":
    main()

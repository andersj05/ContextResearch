"""Run the unchanged historical wording test and its one-keyword ablation on real inputs."""
import hashlib
import tempfile
from pathlib import Path
from zipfile import ZipFile

from ..issue_checks.replay import extract_checkout, runtime_check, suite_run
from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.runtime import replace
from ..trace_repair.sources import archive, members
from .capture import unpack
from .frame import OUT, WORK

NEW = "Cannot convert non-comparable expression to int"
OLD = "Cannot convert complex to int"


def once(data, old, new):
    old, new = old.encode(), new.encode()
    if data.count(old) != 1:
        raise ValueError("expected a unique intervention site")
    return data.replace(old, new)


def main():
    runtime_check()
    row, = [r for r in unpack(OUT/"discussions.json.gz") if r["task"]["id"]=="sympy-28231"]
    t = row["task"]
    path = OUT/"wording.json"
    test_path, = t["tests"]
    test_node = test_path+"::test_issue_28221"
    pins = {}
    modules = {}
    prior = {}
    with tempfile.TemporaryDirectory(dir=WORK, prefix="word-") as tmp:
        root = Path(tmp)
        for rev in ("base", "head"):
            source = archive(t, rev)
            with source.open("rb") as f:
                pins[rev] = {"commit":t[rev], "archive_sha256":hashlib.file_digest(f,"sha256").hexdigest()}
            with ZipFile(source) as z:
                entries = members(z)
                modules[rev] = z.read(entries[t["file"]])
                if rev == "head":
                    extract_checkout(z, entries, root)
                else:
                    for rel, item in entries.items():
                        if rel.endswith(".py") and rel.startswith("sympy/"):
                            if NEW.encode() in z.read(item):
                                prior[rel] = True
        accepted = modules["head"]
        original = (root/test_path).read_bytes()
        relaxed = once(original, f', match="{NEW}"', "")
        variants = dict(parent=modules["base"], accepted=accepted, spacing=once(accepted,NEW,NEW.replace(" ","  ")),
                        issue_message=once(accepted,NEW,OLD),
                        wrong_type=once(accepted,f'raise TypeError("{NEW}")',f'raise ValueError("{NEW}")'))
        records = {}
        for key, data in variants.items():
            replace(root/t["file"], data)
            record = {"module_sha256":sha(data)}
            for name, test in (("upstream",original),("type_only",relaxed)):
                replace(root/test_path, test)
                result = suite_run(t,root,[test_node])
                if len(result["cases"]) != 2 or not set(result["cases"].values()) <= {"passed","failure"}:
                    raise ValueError((key,name,result))
                record[name] = result
            records[key] = record
        output = {"id":t["id"],"pins":pins,"function":"Expr.__int__", "test":test_node,
                  "original_test_sha256":sha(original),"type_only_test_sha256":sha(relaxed),
                  "parent_exact_text_in_python":sorted(prior),"runs":records}
        if path.exists():
            old = read(path)
            for target in (old,output):
                for entry in target["runs"].values():
                    for name in ("upstream","type_only"):
                        entry[name] = {k:v for k,v in entry[name].items() if k in ("rc","cases")}
            if old != output:
                raise ValueError("wording rerun differs")
        else:
            save(path,output)
        print({k:[list(v[m]["cases"].values()).count("passed") for m in ("upstream","type_only")] for k,v in records.items()})


if __name__ == "__main__":
    main()

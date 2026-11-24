"""Inspect the final source excerpts on the two unresolved Russian-locale issues."""
import ast
import difflib
import gzip
import json
import re

from .actors import edit
from .intake import OUT, read, sha


def audit():
    issues = read(OUT / "all-results.json")["corrected_issues"]
    flagged = []
    for row in issues:
        check = row["checks"]["reader"]
        failures = {"assertion failed", "exception"}
        if (not row["pass"]["first"] and check["base"] in failures
                and check["first"] in failures and check["reference"] == "pass"):
            flagged.append(row)
    unresolved = [r for r in flagged if not any(r["pass"].values())]
    if {r["id"] for r in unresolved} != {"arrow-1057", "arrow-1063"}:
        raise ValueError("Unexpected unresolved issues for this retrospective audit")

    sources = json.loads(gzip.decompress((OUT / "source-files.json.gz").read_bytes()))
    prompts = json.loads(gzip.decompress((OUT / "packets/final.json.gz").read_bytes()))["prompts"]
    tasks = read(OUT / "intake.json")["tasks"]
    output = {}
    for row in unresolved:
        name = row["id"]
        task = tasks[name]
        if "russian" not in task["title"].lower():
            raise ValueError(f"Public issue title does not supply the search word for {name}")
        base = sources[name]["base"]["source"]
        accepted = sources[name]["head"]["source"]
        first_edits = read(OUT / "episodes" / f"{name}.first.json")["answer"]["edits"]
        first = edit(base, first_edits)[0]
        grade = read(OUT / "grades" / f"{name}.json")["states"]["first"]
        if (sha(first.encode()) != grade["source_sha256"] or sha(base.encode()) != task["base_source_sha256"]
                or sha(accepted.encode()) != task["head_source_sha256"]):
            raise ValueError(f"Source identity differs for {name}")
        found = [(n, line) for n, line in enumerate(base.splitlines(), 1)
                 if re.match(r"^class .*russian", line, re.IGNORECASE)]
        target, = [node for node in ast.parse(first).body
                   if isinstance(node, ast.ClassDef) and node.name == "RussianLocale"]
        span = set(range(target.lineno, target.end_lineno + 1))
        lines = first.splitlines()
        exposure = {}
        for arm in "ABC":
            identity = f"{name}.{arm}"
            prompt = prompts[identity]
            if sha(prompt.encode()) != read(OUT / "episodes" / f"{identity}.json")["prompt_sha256"]:
                raise ValueError(f"Prompt differs from the model receipt for {identity}")
            after_header = prompt.split(f"\n\nProduction file {task['file']}\n", 1)[1]
            excerpt = re.split(r"\n\n(?:Handoff check|Command log and review)\n", after_header, maxsplit=1)[0]
            visible = set()
            for numbered in excerpt.splitlines():
                lineno, text = numbered.split(": ", 1)
                number = int(lineno)
                if not 1 <= number <= len(lines) or number in visible or lines[number - 1] != text:
                    raise ValueError(f"Source excerpt differs for {name}.{arm} line {number}")
                visible.add(number)
            exposure[arm] = {"visible_file_lines": len(visible), "visible_class_lines": len(visible & span)}
        diffs = difflib.SequenceMatcher(None, base.splitlines(), accepted.splitlines(), autojunk=False)
        output[name] = {"issue": task["issue"], "base_class_search": found,
                        "first_class_span_inclusive": [target.lineno, target.end_lineno],
                        "editor_excerpts": exposure,
                        "accepted_edits_zero_based_half_open": [d for d in diffs.get_opcodes() if d[0] != "equal"]}
    return {"flagged_incorrect_first_patches": sorted(r["id"] for r in flagged), "unresolved": output}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))

"""Reduce the November 16 repair cohort to auditable, bounded derived evidence."""

import json
import tarfile

from . import inputs

PILOT = inputs.RESULT.parent / "mcp_policy_transfer_launch_2026-11-16"
INTAKE = inputs.RESULT.parent / "mcp_policy_transfer_2026-11-08"
MARKDOWN_CASES = ("test_indented_reference_definitions_short_tab_length",
                  "test_consecutive_footnotes_before_setext_underline")


def production(archive, folder):
    files = {}
    with tarfile.open(archive) as source:
        for member in source:
            relative = member.name.partition("/")[2]
            if member.isfile() and relative.startswith(folder + "/"):
                files[relative] = inputs.digest(source.extractfile(member).read())
    return files


def reference_changes():
    cohort = json.loads((INTAKE / "intake" / "cohort-selection.json").read_bytes())
    references = {}
    for task in cohort["selected"]:
        trees = {}
        for label, record in task["archives"].items():
            archive = INTAKE / record["path"]
            if inputs.digest(archive.read_bytes()) != record["sha256"]:
                raise ValueError("Changed source archive")
            trees[label] = production(archive, task["source_root"])
        before, after = trees["base"], trees["reference"]
        references[task["identity"]] = sorted(path for path in before.keys() | after.keys()
                                              if before.get(path) != after.get(path))
    return references


def supporting_examples():
    identity = "cachetools-445--r2--bundle"
    journal = (PILOT / "episodes" / identity / "events.jsonl").read_bytes()
    lines = journal.splitlines()
    checks = []
    for line_number, expression in ((30, "create_autospec(c,instance=True)"),
                                    (32, "create_autospec(C,instance=True)"),
                                    (47, "create_autospec(C,instance=True)")):
        event = json.loads(lines[line_number - 1])
        operation = event["item"]
        if event["type"] != "item.completed" or expression not in operation["command"]:
            raise ValueError("Original scope example changed")
        output = operation["aggregated_output"].splitlines()
        diagnosis = next((line for line in output if line.startswith("TypeError:")), "")
        checks.append({"line": line_number, "invocation": expression, "exit_code": operation["exit_code"],
                       "exception": diagnosis, "event_sha256": inputs.digest(lines[line_number - 1])})
    # The two successful/failed commands are consecutive completed operations.
    if [row["exit_code"] for row in checks] != [0, 1, 0] or not checks[1]["exception"]:
        raise ValueError("Scoped outcome example changed")
    markdown = (PILOT / "episode-prompts" / "markdown-1678--r1--native.txt").read_bytes()
    prompt = markdown.decode("utf-8")
    cues = ("A two-space-indented later definition with tab_length=2 is still a definition.",
            "A final === belongs inside the last footnote")
    if any(cue not in prompt for cue in cues):
        raise ValueError("Original Markdown issue cues changed")
    return {"cachetools_episode": identity, "episode_sha256": inputs.digest(journal), "checks": checks,
            "markdown_prompt_sha256": inputs.digest(markdown), "markdown_public_phrases": list(cues)}


def extract():
    closeout = (PILOT / "closeout-audit.json").read_bytes()
    study = json.loads(closeout)
    failing_cases = {r["identity"]: [case[0] for case in r["cases"]] for r in study["failed_repairs"]}
    references = reference_changes()
    episodes = []
    for episode in study["episode_metrics"]:
        identity, task = episode["identity"], episode["task"]
        patch = (PILOT / "episodes" / identity / "changes.json").read_bytes()
        grading = (PILOT / "grading" / identity / "trusted" / "grade.json").read_bytes()
        grade = json.loads(grading)
        if not grade["known"] or grade["passed"] != episode["passed"] or (identity in failing_cases) == grade["passed"]:
            raise ValueError(f"Inconsistent grade for {identity}")
        changed = {f["path"] for f in json.loads(patch) if f.get("before_b64") != f.get("after_b64")}
        episodes.append({"identity": identity, "task": task, "passed": grade["passed"],
                         "overlap": sorted(set(references[task]) & changed), "trusted_seconds": grade["seconds"],
                         "failing_cases": failing_cases.get(identity, []), "changes_sha256": inputs.digest(patch),
                         "grade_sha256": inputs.digest(grading)})
    return {"closeout_sha256": inputs.digest(closeout), "reference_files": references,
            "episodes": episodes, "examples": supporting_examples()}


def counts(export):
    rows, references = export["episodes"], export["reference_files"]
    failed = [row for row in rows if not row["passed"]]
    return {
        "episodes": len(rows),
        "any_overlap": sum(bool(row["overlap"]) for row in rows),
        "failures": len(failed),
        "failures_with_all_reference_files": sum(row["overlap"] == references[row["task"]] for row in failed),
        "any_named_markdown_failure": sum(row["task"] == "markdown-1678" and
                                          any(case.endswith(MARKDOWN_CASES) for case in row["failing_cases"])
                                          for row in rows),
        "all_seconds": sum(row["trusted_seconds"] for row in rows),
        "failed_seconds": sum(row["trusted_seconds"] for row in failed),
        "failed_markdown_seconds": sum(row["trusted_seconds"] for row in failed if row["task"] == "markdown-1678"),
    }


if __name__ == "__main__":
    data = extract()
    inputs.write_json(inputs.RESULT / "prior-repairs.json", data)
    print(json.dumps(counts(data), indent=2))

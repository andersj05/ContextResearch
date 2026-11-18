"""Independently reconstruct the information each model could use."""

import json
import random
from itertools import product

from . import analysis, inputs, online, prior_audit, rule


def eligible_rows(case, observed):
    """Rebuild the scoped alias mapping independently of the notebook generator."""
    scenario_index = online.SCENARIOS.index(case["scenario"])
    generator = random.Random(f"{online.SEED}-{case['project']}-{scenario_index}")
    aliases = list(range(10, 100))
    generator.shuffle(aliases)
    commands = {tuple(row["command"]): f"Q{aliases.pop()}" for row in observed}
    query = tuple(case["query"])
    if query not in commands:
        commands[query] = f"Q{aliases.pop()}"
    source = f"S{aliases.pop()}"
    environment = f"E{aliases.pop()}"
    _, old_version, _ = inputs.RELEASES[case["project"]]
    current_source = source if case["config"]["version"] == old_version else f"S{aliases.pop()}"
    current_environment = environment if case["config"]["offset"] == 11 else f"E{aliases.pop()}"
    target = [current_source, current_environment, commands[query]]
    if target != case["target"]:
        raise ValueError("Requested key differs from source, configuration or command")

    rows = []
    for observation in observed:
        if case["arm"] == "log" or observation["elapsed_ns"] >= rule.MIN_OBSERVED_NS:
            command = commands[tuple(observation["command"])]
            rows.append([source, environment, command, online.token(observation["outcome"])])
    return target, rows


def check_notebook(case, observed):
    target, rows = eligible_rows(case, observed)
    # A stable partition followed by one tail slice independently tests *each*
    # boundary against the original rows, including the single-cut counterfactual.
    recency_order = sorted(rows, key=lambda row: case["timing"] == "early" and row[:3] == target)
    for field, capacity in (("first_rows", 4), ("final_rows", 2)):
        if recency_order[-capacity:] != case[field]:
            raise ValueError(f"Independent single cut disagrees with {field}")
    surviving = {row[3] for row in case["final_rows"] if row[:3] == target}
    if bool(surviving) != case["exact_available"] or (surviving and surviving != {case["gold"]}):
        raise ValueError("Scoped notebook disagrees with direct gold or declared availability")
    return surviving


def check_reply(path, case, surviving):
    events = [json.loads(line) for line in path.read_bytes().splitlines()]
    if [event["event"] for event in events] != ["admitted", "reply", "grade"]:
        raise ValueError(f"Missing terminal evidence in {path.name}")
    admission, reply, grade = events
    if (admission["identity"] != case["identity"] or admission["prompt_sha256"] != case["prompt_sha256"]
            or any(admission[key] for key in ("prior_turns", "active_mcp", "project_instructions"))):
        raise ValueError("Admission differs from the frozen access or prompt")
    answer = json.loads(reply["text"])["answer"]
    rerun = answer == "RERUN"
    if answer != grade["action"] or rerun != (grade["rerun_ns"] > 0):
        raise ValueError("Reply differs from the recorded operation")
    correct = grade["actual"] == case["gold"] and (rerun or answer in surviving)
    if (not rerun and grade["actual"] != answer) or correct != grade["correct"]:
        raise ValueError("Terminal grade does not follow from the record or recovery")
    usage = reply["usage"]
    if (usage["inputTokens"] + usage["outputTokens"] != usage["totalTokens"]
            or not 0 <= usage["cachedInputTokens"] <= usage["inputTokens"]
            or not 0 <= usage["reasoningOutputTokens"] <= usage["outputTokens"]):
        raise ValueError("Inconsistent reported token buckets")
    baseline = next(iter(surviving), "RERUN")
    return admission["thread_id"], answer == baseline


def verify():
    local = analysis.analyze()
    if local != json.loads((inputs.RESULT / "summary.json").read_bytes()):
        raise ValueError("Offline analysis does not reproduce")
    if online.summarize() != json.loads((online.OUT / "summary.json").read_bytes()):
        raise ValueError("Metered analysis does not reproduce")
    frozen = json.loads((online.OUT / "freeze.json").read_bytes())
    cases = frozen["cases"]
    expected = set(product(inputs.RELEASES, online.SCENARIOS, online.TIMINGS, online.ARMS))
    order = frozen["packet_order"]
    if len(order) != len(expected) or set(order) != set(cases) or len(cases) != len(expected):
        raise ValueError("Model allocation is incomplete or contains duplicate entries")
    observations = online.OUT / "observations"
    if {p.stem for p in observations.glob("*.jsonl")} != set(cases):
        raise ValueError("Model receipt identities differ from the manifest")
    threads, covered = set(), set()
    matcher_agreements = 0
    for name, case in cases.items():
        prior = inputs.RESULT / "sessions" / (case["project"] + ".repeat.1.jsonl")
        journal = prior.read_bytes()
        if inputs.digest(journal) != case["source_block_sha256"]:
            raise ValueError("Changed prior handoff")
        source_checks = json.loads(journal.splitlines()[1])["checks"]
        surviving = check_notebook(case, source_checks)
        thread, agreement = check_reply(observations / (name + ".jsonl"), case, surviving)
        if thread in threads or name != case["identity"]:
            raise ValueError("Repeated thread or identity mismatch")
        threads.add(thread)
        matcher_agreements += agreement
        covered.add((case["project"], case["scenario"], case["timing"], case["arm"]))
    if covered != expected:
        raise ValueError("Missing matched contrast")
    return {
        "offline_blocks": local["blocks"],
        "model_decisions": len(cases),
        "distinct_threads": len(threads),
        "exact_matcher_agreements": matcher_agreements,
        "single_cut_equivalent": len(covered),
        "prior_audit": prior_audit.counts(json.loads((inputs.RESULT / "prior-repairs.json").read_bytes())),
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))

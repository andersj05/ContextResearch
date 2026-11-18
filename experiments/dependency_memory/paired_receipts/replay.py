"""Retrospective splits of previously captured, scope-bound execution grades."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from .model import Receipt, first_literal, fit_receipt
from ..handoff_reuse import analysis as handoff


PACKAGE = Path(__file__).resolve().parent
RESULTS = PACKAGE.parent / "results"
OUT = RESULTS / "paired_receipts_2026-11-18"
HANDOFF = RESULTS / "handoff_reuse_2026-11-18"
GRADES = RESULTS / "mcp_policy_transfer_launch_2026-11-16" / "grading"
ARMS = ("bundle", "cost", "native", "reader")
BINARY = {"passed": "P", "failure": "F", "failed": "F"}


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def byte_size(obj):
    return len(json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode())


def extract_grades():
    """Optional hydration from historical raw files. Normal replay uses the compact export."""
    prior_file = HANDOFF / "prior-repairs.json"
    bound = {row["identity"]: row for row in read(prior_file)["episodes"]}
    issues = sorted({row["task"] for row in bound.values()})
    data = {}
    for issue in issues:
        rows = {}
        for repeat in (1, 2):
            for arm in ARMS:
                name = f"{issue}--r{repeat}--{arm}"
                raw = (GRADES / name / "trusted" / "grade.json").read_bytes()
                record = json.loads(raw)
                if sha256(raw).hexdigest() != bound[name]["grade_sha256"] or not record["known"]:
                    raise ValueError(f"Unbound or unknown grade for {name}")
                states = defaultdict(list)
                for key, status in record["cases"]:
                    states[key].append(status)
                rows[name] = states
        training_keys = []
        for arm in ARMS:
            states = rows[f"{issue}--r1--{arm}"]
            training_keys.append({k for k, v in states.items() if len(v) == 1 and v[0] in BINARY})
        dictionary = sorted(set.intersection(*training_keys))
        scope = set(dictionary)
        encoded = {}
        for name, states in rows.items():
            vector = []
            exceptions = {}
            for key in dictionary:
                values = states.get(key, [])
                if len(values) == 1 and values[0] in BINARY:
                    vector.append(BINARY[values[0]])
                else:
                    vector.append("?")
                    exceptions[key] = values
            encoded[name] = {
                "grade_sha256": bound[name]["grade_sha256"], "vector": "".join(vector),
                "nonbinary_or_missing": exceptions,
                "outside_dictionary": {k: states[k] for k in sorted(states.keys() - scope)},
            }
        data[issue] = {"dictionary": dictionary, "patches": encoded}
    if len(bound) != len(issues) * 8 or len(issues) != 8:
        raise ValueError("Unexpected prior allocation")
    return {"prior_audit_sha256": sha256(prior_file.read_bytes()).hexdigest(), "issues": data}


def available_companions():
    handoff.analyze()  # Verify original scope, independent answers, checksums and arm order.
    counts = {"small": Counter(), "large": Counter()}
    for path in sorted((HANDOFF / "sessions").glob("*.jsonl")):
        events = [json.loads(line) for line in path.read_bytes().splitlines()]
        sender, gold = events[1], events[-1]
        previous = {tuple(row["command"]) for row in sender["checks"]}
        log = next(event for event in events if event["event"] == "response" and event["arm"] == "log")
        seen = set()
        for command, hit in zip(gold["commands"], log["hits"], strict=True):
            op, size, variant = command
            count = counts["small" if size == 5 else "large"]
            count["requested"] += 1
            valid = sender["config"] == gold["config"] and tuple(command) in previous
            if valid != hit:
                raise ValueError("Reconstructed scope disagrees with the measured plain log")
            if valid:
                count["eligible"] += 1
                companion = (op, 50_003 if size == 5 else 5, variant)
                count["earlier_companion"] += companion in previous and companion in seen
            seen.add(tuple(command))
    return {group: dict(values) for group, values in counts.items()}


def all_pass(indices):
    return Receipt(False, tuple((i, "P") for i in indices))


def score(policy, row, targets):
    # The published cohort is checked for binary scope below. Never coerce an
    # unobserved outcome to a binary literal or credit its opposite as a fact.
    bit = policy.encode(row)
    answers = policy.decode(bit)
    relevant = {index: answers[index] for index in targets if index in answers}
    return {
        "requests": len(targets), "known": sum(row[i] in "PF" for i in targets),
        "resolved": len(relevant), "wrong": sum(row[i] != sign for i, sign in relevant.items()),
        "failed_requests": sum(row[i] == "F" for i in targets),
        "resolved_failures": sum(row[i] == sign == "F" for i, sign in relevant.items()),
    }


def grade_replay(export):
    bound = read(HANDOFF / "prior-repairs.json")
    if sha256((HANDOFF / "prior-repairs.json").read_bytes()).hexdigest() != export["prior_audit_sha256"]:
        raise ValueError("Earlier cohort evidence changed")
    hashes = {row["identity"]: row["grade_sha256"] for row in bound["episodes"]}
    details = {}
    totals = defaultdict(Counter)
    rates = defaultdict(list)
    for issue, data in export["issues"].items():
        names = data["dictionary"]
        patches = data["patches"]
        if names != sorted(set(names)) or not names:
            raise ValueError(f"Invalid dictionary in {issue}")
        for ident, record in patches.items():
            if record["grade_sha256"] != hashes[ident] or len(record["vector"]) != len(names):
                raise ValueError(f"Grade binding mismatch in {ident}")
        train = [patches[f"{issue}--r1--{arm}"]["vector"] for arm in ARMS]
        holdout = [patches[f"{issue}--r2--{arm}"] for arm in ARMS]
        columns = list(zip(*train))
        stable = [i for i, col in enumerate(columns) if set(col) == {"P"}]
        focused = [i for i, col in enumerate(columns) if "F" in col]
        broad = fit_receipt(train, [1] * len(names))
        information = {"dictionary_entries": len(names), "dictionary_bytes": byte_size(names),
                       "focus_entries": len(focused), "training_stable": len(stable),
                       "holdout_nonbinary": sum(row["vector"].count("?") for row in holdout),
                       "outside_per_patch": [len(row["outside_dictionary"]) for row in holdout],
                       "new_names_per_patch": [], "demands": {}}
        earlier_names = set(names).union(*(patches[f"{issue}--r1--{arm}"]["outside_dictionary"] for arm in ARMS))
        for record in holdout:
            information["new_names_per_patch"].append(len(record["outside_dictionary"].keys() - earlier_names))
        for label, targets in (("broad", list(range(len(names)))), ("focused", focused)):
            if not targets:
                continue
            target_set = set(targets)
            weights = [int(i in target_set) for i in range(len(names))]
            fitted = broad if label == "broad" else fit_receipt(train, weights)
            policies = {"literal": first_literal(weights), "all_pass": all_pass(range(len(names))),
                        "training_stable": all_pass(stable), "requested_all_pass": all_pass(targets),
                        "fitted": fitted, "broad_fit": broad}
            cells = {}
            for strategy, policy in policies.items():
                aggregate = Counter()
                for record in holdout:
                    obs = score(policy, record["vector"], targets)
                    aggregate.update(obs)
                    rates[label, strategy].append(Fraction(obs["resolved"], obs["requests"]))
                if aggregate["wrong"]:
                    raise ValueError(f"False certification in {issue}, {label}, {strategy}")
                totals[label, strategy].update(aggregate)
                cells[strategy] = {**aggregate, "literal": policy.literal, "group_size": len(policy.pattern),
                                   "descriptor_bytes": byte_size([policy.literal, policy.pattern])}
            bitmap = Counter()
            for record in holdout:
                row = record["vector"]
                known = sum(row[i] in "PF" for i in targets)
                failed = sum(row[i] == "F" for i in targets)
                bitmap.update(requests=len(targets), known=known, resolved=known, wrong=0,
                              failed_requests=failed, resolved_failures=failed)
                rates[label, "bitmap"].append(Fraction(known, len(targets)))
            totals[label, "bitmap"].update(bitmap)
            cells["bitmap"] = {**bitmap, "payload_bits": len(names)}
            information["demands"][label] = cells
        details[issue] = information
    groups = {}
    for (label, strategy), counts in totals.items():
        avg = sum(rates[label, strategy]) / len(rates[label, strategy])
        groups.setdefault(label, {})[strategy] = {
            **counts, "patches": len(rates[label, strategy]), "equal_patch_rate": str(avg),
        }
    return {"by_issue": details, "groups": groups}

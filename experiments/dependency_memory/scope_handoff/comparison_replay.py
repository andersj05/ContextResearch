"""Price a fixed test-run receipt and its recovery on two archived controller cohorts."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
import json

from ..paired_receipts import replay
from . import equality


COHORTS = {"context_controller_2026-11-06": 24, "context_controller_v2_2026-11-06": 32}
FIXED = ("green", "count", "dictionary")
METHODS = (*FIXED, "plain", "eager_dictionary")
BINARY = {"passed": 0, "failure": 1, "error": 1}


def load_bound(root, relative, bindings):
    data = (root / relative).read_bytes()
    bindings[relative] = sha256(data).hexdigest()
    return json.loads(data)


def case_states(grade):
    """Only replace the actual workspace prefix, preserving other case-name text."""
    root = grade["workspace"].rstrip("/\\")
    prefixes = [root.replace("\\", "/") + "/", root.replace("/", "\\") + "\\"]
    cases = defaultdict(list)
    for case in grade.get("cases", []):
        name = case["name"]
        for prefix in prefixes:
            name = name.replace(prefix, "<run>/")
        cases[name].append(case["status"])
    return cases


def project(grade, names):
    states = case_states(grade)
    failed = []
    missing = []
    for i, name in enumerate(names):
        values = states.get(name, ())
        if len(values) != 1 or values[0] not in BINARY:
            missing.append(name)
        elif BINARY[values[0]]:
            failed.append(i)
    complete = grade["exit_code"] in (0, 1) and bool(names) and not missing
    return {"usable": complete, "exit": grade["exit_code"], "unresolved": missing,
            "outside_names": len(states.keys() - set(names)), "failed_ids": failed if complete else None}


def octets(bits):
    return (bits + 7) // 8


def traffic(primary_bits, fallback_bits):
    return {"bits": primary_bits + fallback_bits, "bytes": octets(primary_bits) + octets(fallback_bits),
            "retrievals": int(fallback_bits > 0)}


def study_issue(code, grades, base):
    n = code.n
    masks = {ident: equality.bitmask(row["failed_ids"]) for ident, row in grades.items() if row["usable"]}
    lists = {ident: equality.failure_list(n, x) for ident, x in masks.items()}
    eager = {ident: code.eager(x, lists[ident]) for ident, x in masks.items()}
    for ident, x in masks.items():
        if equality.read_list(n, lists[ident]) != x or code.read_eager(eager[ident]) != x:
            raise AssertionError("An eager message failed lossless decoding")
    decisions = {m: Counter() for m in METHODS}
    independent = {m: Counter() for m in METHODS}
    fanout = {m: Counter() for m in METHODS}
    rows = []
    pending = {m: {} for m in METHODS}
    unequal = set()
    patterns = set()
    for sender, ref in permutations(sorted(grades), 2):
        row = {"source": sender, "reference": ref}
        rows.append(row)
        if sender not in masks or ref not in masks:
            row["status"] = "invalid"
            continue
        x, y = masks[sender], masks[ref]
        truth = "equal" if x == y else "different"
        red_pair = bool(x and y)
        patterns.add(tuple(sorted((x, y))))
        if x != y:
            unequal.add(tuple(sorted((x, y))))
        row.update(status=truth, changed_tests=(x ^ y).bit_count(), both_failing=red_pair, methods={})
        for method in METHODS:
            if method in FIXED:
                word = code.word(method, x)
                answer = code.decide(method, word, y)
                size = 1 if method == "green" else 2
                value = equality.read_list(n, lists[sender]) if answer == "fetch" else None
            else:
                payload = lists[sender] if method == "plain" else eager[sender]
                value = equality.read_list(n, payload) if method == "plain" else code.read_eager(payload)
                answer = "equal" if value == y else "different"
                size = len(payload)
            fetch = answer == "fetch"
            final = ("equal" if value == y else "different") if fetch else answer
            if final != truth:
                raise AssertionError(f"False answer by {method} on {sender}/{ref}")
            counts = decisions[method]
            counts[answer] += 1
            counts["wrong"] += int(final != truth)
            counts["changed_fetched"] += int(fetch and x != y)
            if red_pair:
                counts["both_failing_" + answer] += 1
            recovery = len(lists[sender]) if fetch else 0
            independent[method].update(traffic(size, recovery))
            previous = pending[method].get(sender)
            if previous and previous[0] != size:
                raise AssertionError("Source message length depends on the reference")
            pending[method][sender] = (size, max(previous[1] if previous else 0, recovery))
            row["methods"][method] = answer
    for method in METHODS:
        for size, recovery in pending[method].values():
            fanout[method].update(traffic(size, recovery))
    setup = len(equality.failure_list(n, base)) if base not in (0, (1 << n) - 1) else 0
    for table in (independent, fanout):
        for method, counts in table.items():
            shared = setup if method in ("dictionary", "eager_dictionary") else 0
            counts.update(setup_bits=shared, setup_bytes=octets(shared),
                          charged_bits=counts["bits"] + shared, charged_bytes=counts["bytes"] + octets(shared))
    return {"pairs": rows, "unique_vectors": len(set(masks.values())), "distinct_vector_pairs": len(patterns),
            "distinct_unequal_vector_pairs": len(unequal), "decisions": decisions, "independent": independent,
            "fanout": fanout, "plain_bits_by_candidate": {k: len(v) for k, v in lists.items()}}


def cohort(name, allocation):
    root = replay.RESULTS / name
    bindings = {}
    manifest = load_bound(root, "manifest.json", bindings)
    validation = load_bound(root, "task_validation.json", bindings)
    accepted = {row["task_id"]: row for row in validation["tasks"]}
    schedule = manifest["schedule"]
    if not validation["passed"] or len(schedule) != allocation or len(accepted) != 8:
        raise ValueError("The declared controller allocation or qualification changed")
    actual = {p.parent.name for p in (root / "episodes").glob("*/grade.json")}
    if actual != {job["id"] for job in schedule} or len(actual) != allocation:
        raise ValueError("A primary grade is missing or unscheduled")
    issues = {}
    for task in manifest["tasks"]:
        key = task["id"]
        qualification = accepted[key]
        if not qualification["valid"]:
            raise ValueError(f"Unqualified task {key}")
        path = qualification["heldout_base"].get("record", f"task_validation/{key}-heldout_base.json")
        base = load_bound(root, path, bindings)
        if base["task_id"] != key or base["reference"] or base["public"]:
            raise ValueError("Incorrect base grade")
        names = sorted(k for k, v in case_states(base).items() if len(v) == 1 and v[0] in BINARY)
        baseline = project(base, names)
        grades = {}
        for job in schedule:
            if job["task_id"] != key:
                continue
            ident = job["id"]
            record = load_bound(root, f"episodes/{ident}/grade.json", bindings)
            if record["task_id"] != key or record["reference"] or record["public"]:
                raise ValueError(f"Primary grade identity differs at {ident}")
            grades[ident] = project(record, names)
        out = {"repo": task["repo"], "pr": task["pr"], "base_commit": task["base"], "base_path": path,
               "base_grade": baseline, "tests": len(names), "grades": grades,
               "names_sha256": sha256(json.dumps(names, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()}
        if baseline["usable"]:
            mask = equality.bitmask(baseline["failed_ids"])
            out.update(study_issue(equality.ComparisonCode(len(names), mask), grades, mask))
        else:
            out["pairs"] = [{"source": x, "reference": y, "status": "invalid"} for x, y in permutations(sorted(grades), 2)]
        issues[key] = out
    summaries = {}
    for column in ("decisions", "independent", "fanout"):
        summaries[column] = {method: dict(sum((Counter(issue[column][method]) for issue in issues.values()
                                              if column in issue), Counter())) for method in METHODS}
    pairs = [pair for issue in issues.values() for pair in issue["pairs"]]
    tally = Counter(row["status"] for row in pairs)
    fan = summaries["fanout"]
    primary = fan["dictionary"].get("charged_bytes")
    gate = (primary is not None and not summaries["decisions"]["dictionary"].get("wrong", 0)
            and all(primary < fan[m]["charged_bytes"] for m in ("green", "plain")))
    return {"bindings": bindings, "issues": issues, "totals": summaries,
            "candidates": allocation, "ordered": dict(tally), "unordered": {k: v // 2 for k, v in tally.items()},
            "distinct_unequal_by_issue": sum(i.get("distinct_unequal_vector_pairs", 0) for i in issues.values()),
            "both_failing": sum(row.get("both_failing", False) for row in pairs), "meets_traffic_gate": gate}


def build():
    return {key: cohort(key, count) for key, count in COHORTS.items()}

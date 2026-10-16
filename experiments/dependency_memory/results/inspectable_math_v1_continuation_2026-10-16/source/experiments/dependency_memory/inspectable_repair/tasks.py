"""Human-readable tasks; evaluator answers never enter actor requests."""
import itertools
import random
import re

from ..rollback_pilot.records import strict_loads, wire

SCHEMA = {"type": "object", "properties": {
    "answer": {"type": "string"},
    "explanation": {"type": "string"},
}, "required": ["answer", "explanation"], "additionalProperties": False}
INSTRUCTION = ("Solve the supplied task. Return only JSON with answer and explanation. "
               "Give a brief explanation of the result in at most three sentences. "
               "Use only the supplied facts; do not call tools.")
FEEDBACK = "The exact checker rejected the answer. Recheck the rules and return one corrected answer."


def oracle(task):
    """Exact evaluators with compact, human-readable verification receipts."""
    data = task["data"]
    if task["family"] == "ledger":
        active = {}
        for event in data["events"]:
            if event["kind"] == "void":
                active.pop(event["target"], None)
            else:
                active[event["id"]] = event["amount"] * (1 if event["kind"] == "credit" else -1)
        answer = data["opening"] + sum(active.values())
        checks = [f"Opening balance: {data['opening']}"]
        checks += [f"Active {key}: {value:+d}" for key, value in active.items()]
        checks += [f"Final balance: {answer}"]
        return str(answer), checks
    if task["family"] == "schedule":
        feasible = []
        for mask in range(1 << len(data["jobs"])):
            selected = [j for i, j in enumerate(data["jobs"]) if mask & (1 << i)]
            if all(a["end"] <= b["start"] or b["end"] <= a["start"]
                   for a, b in itertools.combinations(selected, 2)):
                feasible.append((sum(j["value"] for j in selected), ",".join(sorted(j["id"] for j in selected))))
        best = sorted(feasible, key=lambda row: (-row[0], row[1]))[0]
        return best[1], [f"Enumerated {len(feasible)} feasible subsets.",
                         f"Maximum value: {best[0]}", f"Lexicographically first optimal set: {best[1]}"]
    if task["family"] == "dependencies":
        feasible = []
        for versions in itertools.product((1, 2, 3), repeat=3):
            state = dict(zip(("A", "B", "C"), versions))
            if all(state[r["if_package"]] != r["if_version"] or
                   state[r["then_package"]] in r["allowed"] for r in data["rules"]):
                feasible.append(versions)
        best = max(feasible)
        answer = ",".join(f"{name}{v}" for name, v in zip(("A", "B", "C"), best))
        return answer, [f"Checked all 27 assignments; {len(feasible)} are valid.",
                        "Maximize A first, then B, then C.", f"Selected: {answer}"]
    raise ValueError("Unknown task family")


def generate(seed=20261016, per_family=8):
    if type(per_family) is not int or not 1 <= per_family <= 8:
        raise ValueError("Use 1–8 tasks per family")
    rng, tasks = random.Random(seed), []
    for index in range(per_family):
        amounts = [rng.randrange(10, 90) for _ in range(4)]
        events = [{"id": f"T{i+1}", "kind": kind, "amount": amounts[i]}
                  for i, kind in enumerate(("credit", "debit", "debit", "credit"))]
        # A later void cancels exactly one transaction; repeating it has no effect.
        target = f"T{rng.randrange(1, 5)}"
        events += [{"id": "V1", "kind": "void", "target": target},
                   {"id": "V2", "kind": "void", "target": target}]
        opening = rng.randrange(50, 200)
        lines = [f"Opening balance: {opening}.", "Credit adds; debit subtracts.",
                 "A void cancels the named transaction. Repeated voids do nothing."]
        lines += [f"{e['id']}: {e['kind']} " + (e.get("target") or str(e["amount"])) for e in events]
        lines += ["Return the final balance as an integer string (for example, \"42\")."]
        tasks.append({"id": f"ledger-{index+1:02}", "family": "ledger", "title": f"Ledger with a repeated void · {index+1:02}",
                      "prompt": "\n".join(lines), "data": {"opening": opening, "events": events}})
        jobs = []
        for i in range(5):
            start = rng.randrange(0, 8)
            jobs.append({"id": chr(65+i), "start": start, "end": start+rng.randrange(1, 5), "value": rng.randrange(2, 15)})
        lines = ["Choose non-overlapping jobs with maximum total value.",
                 "Intervals are [start, end): touching endpoints do not overlap.",
                 "Break ties by the lexicographically smallest comma-separated sorted ID list."]
        lines += [f"{j['id']}: [{j['start']}, {j['end']}), value {j['value']}" for j in jobs]
        lines += ["Return only sorted IDs in answer, for example \"A,C\"."]
        tasks.append({"id": f"schedule-{index+1:02}", "family": "schedule", "title": f"Five-job schedule · {index+1:02}",
                      "prompt": "\n".join(lines), "data": {"jobs": jobs}})
        rules = []
        # Version 1 is always valid, so every generated problem is solvable.
        for package, other in (("A", "B"), ("B", "C"), ("C", "A")):
            for version in (2, 3):
                rules.append({"if_package": package, "if_version": version,
                              "then_package": other, "allowed": sorted(rng.sample([1, 2, 3], rng.randrange(1, 3)))})
        lines = ["Choose one version (1, 2 or 3) for each of A, B and C.",
                 "All implications must hold. Maximize A's version first, then B's, then C's."]
        lines += [f"If {r['if_package']}{r['if_version']}, {r['then_package']} must be in {r['allowed']}." for r in rules]
        lines += ["Return versions in A,B,C order, for example \"A1,B2,C3\"."]
        tasks.append({"id": f"dependencies-{index+1:02}", "family": "dependencies", "title": f"Three-package selection · {index+1:02}",
                      "prompt": "\n".join(lines), "data": {"rules": rules}})
    return tasks


def parse_answer(text, family):
    if type(text) is not str or len(text.encode("utf-8")) > 8192:
        raise ValueError("Response must be at most 8192 UTF-8 bytes")
    value = strict_loads(text)
    if type(value) is not dict or set(value) != {"answer", "explanation"}:
        raise ValueError("Expected answer and explanation only")
    if any(type(value[key]) is not str for key in value):
        raise ValueError("Response fields must be strings")
    patterns = {"ledger": r"-?(?:0|[1-9][0-9]*)", "schedule": r"[A-E](?:,[A-E])*", "dependencies": r"A[1-3],B[1-3],C[1-3]"}
    if not re.fullmatch(patterns[family], value["answer"]):
        raise ValueError("Answer format does not match the task")
    if family == "schedule" and value["answer"].split(",") != sorted(set(value["answer"].split(","))):
        raise ValueError("Schedule IDs must be sorted and unique")
    return value


def grade(task, text):
    expected, checks = oracle(task)
    try:
        value = parse_answer(text, task["family"])
    except ValueError as error:
        return {"status": "invalid", "correct": False, "answer": None, "expected": expected, "checks": checks, "detail": str(error)}
    return {"status": "correct" if value["answer"] == expected else "incorrect", "correct": value["answer"] == expected,
            "answer": value["answer"], "expected": expected, "checks": checks, "explanation": value["explanation"]}


def render(task, stage="initial", failed_text=None):
    if stage not in {"initial", "keep", "remove"}:
        raise ValueError("Unknown stage")
    if stage != "initial" and failed_text is None:
        raise ValueError("A repair requires a shared failed attempt")
    # Only this allowlisted actor representation is sent. No evaluator fields.
    result = {"instruction": INSTRUCTION, "task": task["prompt"]}
    if stage != "initial":
        result["feedback"] = FEEDBACK
        result["failed_attempt"] = failed_text if stage == "keep" else None
    return wire(result)

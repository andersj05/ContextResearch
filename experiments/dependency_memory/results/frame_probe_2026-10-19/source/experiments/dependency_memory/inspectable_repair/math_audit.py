"""Independent prompt-derived math checks; never imports the task generators."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import json
import re


def solve(family, prompt):
    """Read only actor-visible task text and use a different counting method."""
    if family == "paths":
        east, north = map(int, re.search(r"to \((\d+),(\d+)\)", prompt).groups())
        blocked = {tuple(map(int, p)) for p in re.findall(r"\((\d+),(\d+)\)", prompt.splitlines()[1])}
        turns = int(re.search(r"exactly (\d+) turns", prompt)[1])
        count = 0
        for positions in combinations(range(east+north), east):
            east_positions = set(positions)
            steps = [int(i in east_positions) for i in range(east+north)]
            if sum(a != b for a,b in zip(steps,steps[1:])) != turns:
                continue
            x = y = 0
            for direction in steps:
                x += direction
                y += 1-direction
                if (x,y) in blocked:
                    break
            else:
                count += 1
        return str(count), {"method": "enumerated E-step positions", "valid_paths": count}
    if family == "subsets":
        k, n = map(int, re.search(r"(\d+)-element subsets S of \{1,2,\.\.\.,(\d+)\}", prompt).groups())
        residue, modulus = map(int, re.search(r"congruent to (\d+) modulo (\d+)", prompt).groups())
        residues = Counter(sum(s)%modulus for s in combinations(range(1,n+1), k)
                           if all(b-a > 1 for a,b in zip(s,s[1:])))
        return str(residues[residue]), {"method": "direct unordered subsets", "counts_by_residue": [residues[i] for i in range(modulus)]}
    if family == "probability":
        groups = re.findall(r"(\d+) (\w+) balls \(value (\d+) each\)", prompt)
        balls = [(color, int(value)) for count,color,value in groups for _ in range(int(count))]
        draw = int(re.search(r"Choose (\d+) balls", prompt)[1])
        threshold = int(re.search(r"at least (\d+)", prompt)[1])
        parity = int("is odd" in prompt)
        red = int(re.search(r"exactly (\d+) of", prompt)[1])
        denominator = numerator = 0
        for indices in combinations(range(len(balls)), draw):
            chosen = [balls[i] for i in indices]
            if sum(value for _,value in chosen) >= threshold and sum(color == "blue" for color,_ in chosen)%2 == parity:
                denominator += 1
                numerator += sum(color == "red" for color,_ in chosen) == red
        p = Fraction(numerator,denominator)
        return f"{p.numerator}/{p.denominator}", {"method": "enumerated labeled physical-ball subsets", "numerator": numerator, "denominator": denominator}
    if family == "necklaces":
        counts = [int(n) for n in re.findall(r"(\d+) (?:red|blue|green)", prompt.splitlines()[0])]
        n = sum(counts)
        all_colors = "same color" in prompt.splitlines()[1]
        fixed = [0]*n
        # Choose red positions, then blue; the remaining positions are green.
        for red in combinations(range(n), counts[0]):
            red = set(red)
            rest = [i for i in range(n) if i not in red]
            for blue in combinations(rest, counts[1]):
                blue = set(blue)
                word = [0 if i in red else 1 if i in blue else 2 for i in range(n)]
                if any(word[i] == word[(i+1)%n] and (all_colors or word[i] == 0) for i in range(n)):
                    continue
                for shift in range(n):
                    fixed[shift] += all(word[i] == word[(i+shift)%n] for i in range(n))
        assert sum(fixed)%n == 0
        return str(sum(fixed)//n), {"method": "Burnside rotation fixed counts", "fixed_by_rotation": fixed, "group_size": n}
    raise ValueError("Unknown family")


def audit(folder):
    from . import runner
    from ..rollback_pilot.records import digest, strict_loads
    folder = Path(folder)
    manifest = runner.check_bundle(folder)
    if manifest.get("suite") not in {"math-v1","math-batch-v1"}:
        raise ValueError("Audit requires a supported math suite")
    calls = runner.receipts(folder)
    rows = []
    for task in manifest["tasks"]:
        expected, certificate = solve(task["family"],task["prompt"])
        for stage in ("initial", "keep", "remove"):
            receipt = calls.get(task["id"]+"--"+stage)
            if not receipt or receipt["status"] != "received":
                continue
            assert strict_loads(receipt["request"])["task"] == task["prompt"]
            # Independent response parser: do not reuse the production grade.
            try:
                parsed = strict_loads(receipt["text"])
                valid = (len(receipt["text"].encode("utf-8")) <= 8192 and type(parsed) is dict
                         and set(parsed) == {"answer","explanation"} and all(type(v) is str for v in parsed.values()))
                pattern = r"(?:0|[1-9][0-9]{0,29})/[1-9][0-9]{0,29}" if task["family"] == "probability" else r"(?:0|[1-9][0-9]{0,29})"
                valid = valid and re.fullmatch(pattern, parsed["answer"]) is not None
                correct = valid and Fraction(parsed["answer"]) == Fraction(expected)
            except (ValueError, TypeError, KeyError):
                valid = correct = False
            grade = receipt["grade"]
            assert grade["expected"] == expected
            assert grade["status"] == ("correct" if correct else "incorrect" if valid else "invalid")
        rows.append({"task_id": task["id"], "expected": expected, **certificate})
    return {"passed": True, "tasks_checked": len(rows), "received_grades_checked": sum(c["status"] == "received" for c in calls.values()),
            "real_model_calls": 0, "audit_source_sha256": digest(Path(__file__).read_bytes()), "tasks": rows}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.run)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps({k:v for k,v in result.items() if k != "tasks"}))

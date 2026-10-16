"""Offline cross-check from visible prompt text, without importing the live grader."""
import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import re


def expected_from_prompt(task):
    prompt = task["prompt"]
    if task["family"] == "ledger":
        opening = int(re.search(r"Opening balance: (\d+)\.", prompt)[1])
        canceled = set(re.findall(r"^V\d+: void (T\d+)$", prompt, re.M))
        transactions = re.findall(r"^(T\d+): (credit|debit) (\d+)$", prompt, re.M)
        return str(opening + sum(int(n) * (1 if kind == "credit" else -1)
                                 for identity, kind, n in transactions if identity not in canceled))
    if task["family"] == "schedule":
        jobs = [(name, int(start), int(end), int(value)) for name, start, end, value in
                re.findall(r"^([A-E]): \[(\d+), (\d+)\), value (\d+)$", prompt, re.M)]
        jobs.sort(key=lambda job: (job[2], job[0]))
        solutions = [(0, ())]
        for index, (name, start, _, value) in enumerate(jobs):
            prior = max((i+1 for i in range(index) if jobs[i][2] <= start), default=0)
            take = (solutions[prior][0] + value, tuple(sorted(solutions[prior][1] + (name,))))
            solutions.append(min((solutions[-1], take), key=lambda row: (-row[0], row[1])))
        return ",".join(solutions[-1][1])
    if task["family"] == "dependencies":
        allowed = set(itertools.product((1, 2, 3), repeat=3))
        rules = re.findall(r"^If ([ABC])([123]), ([ABC]) must be in (\[[^\]]+\])\.$", prompt, re.M)
        for package, version, other, values in rules:
            valid_values = json.loads(values)
            allowed -= {v for v in allowed if v[ord(package)-65] == int(version)
                        and v[ord(other)-65] not in valid_values}
        return ",".join(f"{p}{v}" for p, v in zip("ABC", max(allowed)))
    raise ValueError("Unknown family")


def audit(folder):
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    tasks = {t["id"]: t for t in manifest["tasks"]}
    expected = {identity: expected_from_prompt(task) for identity, task in tasks.items()}
    rows, repeated = [], {"keep": 0, "remove": 0}
    receipts = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (folder / "calls").glob("*.json")}
    for identity, receipt in sorted(receipts.items()):
        if receipt["status"] != "received":
            continue
        answer = json.loads(receipt["text"])
        if set(answer) != {"answer", "explanation"} or any(type(v) is not str for v in answer.values()):
            raise ValueError("This audit supports schema-valid recorded replies only")
        task_id = receipt["task_id"]
        correct = answer["answer"] == expected[task_id]
        if receipt["grade"]["correct"] != correct or receipt["grade"]["expected"] != expected[task_id]:
            raise ValueError("Prompt-derived answer disagrees with saved grade: " + identity)
        request = json.loads(receipt["request"])
        if request["task"] != tasks[task_id]["prompt"]:
            raise ValueError("Actor prompt differs from declared task")
        if receipt["stage"] != "initial":
            initial = receipts[task_id + "--initial"]
            keep = json.loads(receipts[task_id + "--keep"]["request"])
            remove = json.loads(receipts[task_id + "--remove"]["request"])
            if keep.pop("failed_attempt") != initial["text"] or remove.pop("failed_attempt") is not None or keep != remove:
                raise ValueError("Treatment changed more than the failed attempt")
            repeated[receipt["stage"]] += answer["answer"] == json.loads(initial["text"])["answer"]
        rows.append({"call_id": identity, "expected": expected[task_id], "answer": answer["answer"], "correct": correct})
    return {"passed": True, "verified_utc": datetime.now(timezone.utc).isoformat(), "new_model_calls": 0,
            "scope": "Independent prompt parsing, canceled-set ledger sum, weighted-interval dynamic program, forbidden dependency assignments, and paired input equality. Receipt integrity is checked separately by verify.",
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "manifest_sha256": hashlib.sha256((folder / "manifest.json").read_bytes()).hexdigest(),
            "task_answers": expected, "received_checked": len(rows), "repeated_initial_answer": repeated, "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = audit(args.run)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("passed", "received_checked", "repeated_initial_answer", "new_model_calls")}))


if __name__ == "__main__":
    main()

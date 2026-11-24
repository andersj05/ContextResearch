"""Collect the preregistered review recruitment frame without retrieving patches or executing code."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..repair_check_pilot.intake import read, save, sha
from ..trace_repair.frame import OUT as TRACE
from .review import discussion


def selection():
    attempted = {(e["task"]["repo"], e["task"]["pr"]) for e in read(TRACE/"attempts.json")}
    candidates = read(TRACE/"screening.json")
    selected = []
    for repo in ("sympy/sympy", "networkx/networkx", "pallets/click"):
        available = [r for r in candidates if r["repo"] == repo and r["reason"] == "candidate"
                     and (repo, r["pr"]) not in attempted]
        selected.extend(sorted(available, key=lambda r: (r["created"], r["pr"]), reverse=True)[:4])
    return selected


def message_scope(m, merged):
    # The self-identified SymPy release-notes bot uses a GitHub User account.
    if m["account_type"] == "Bot" or m["author"] == "sympy-bot":
        return "automated"
    if m["created"] >= merged or (m["updated"] and m["updated"] > merged):
        return "outside pre-merge text"
    return "human text" if m["body"].strip() else "empty body"


JUDGMENTS = {
    ("sympy/sympy", 28773): ([2624458431, 2626921201, 3674793871],
        "An internal solver-flag proposal was followed by an explicit request to raise and agreement. "
        "The earlier human message did not request a concrete return value on the same input. "
        "The release-note bot quoted a different expectation."),
    ("sympy/sympy", 28771): ([], "The only substantive body came from the release-note bot."),
    ("sympy/sympy", 28759): ([2615882932, 2615885137], "The human exchange concerned author attribution."),
    ("sympy/sympy", 28738): ([3635515497, 3636696712, 2606593583],
        "Discussion corrected a reading of the implementation and considered alternative predicates. "
        "The expected zero-matrix result stayed the same."),
    ("networkx/networkx", 8048): ([2093805699, 2847839382, 2888371756],
        "A reviewer who considered a single ordinary CI seed sufficient supplied a newly found failing seed. "
        "Adding a convergence check at another input did not reverse the expected result on the same input."),
    ("networkx/networkx", 7804): ([2605394685, 1924261677, 1924622903],
        "A flaky probabilistic test was removed. The exchange did not adopt the opposite library output for a fixed input."),
    ("networkx/networkx", 7729): ([2491276175, 2491730817], "The author implemented the requested subgraph assertions."),
    ("networkx/networkx", 7721): ([2439146119, 2479732399],
        "The participants discussed which test weights would exercise an existing expectation."),
    ("pallets/click", 3013): ([3157647559, 3162180855], "The request and response concerned a rebase."),
    ("pallets/click", 2940): ([2105687974, 2105885151],
        "One reviewer recalled an earlier intuition about aborting, then proposed clean end-of-input handling. "
        "The author agreed. The two messages did not request incompatible outcomes."),
    ("pallets/click", 2724): ([], "No eligible pre-merge human body."),
    ("pallets/click", 2607): ([], "No eligible pre-merge human body."),
}


def adjudicate(rows):
    ids = [(r["repo"], r["pr"]) for r in rows]
    if ids != [(r["repo"], r["pr"]) for r in selection()] or set(ids) != set(JUDGMENTS):
        raise ValueError("Unexpected replication frame")
    output = []
    for row in rows:
        refs, reason = JUDGMENTS[row["repo"], row["pr"]]
        messages = []
        for m in row["messages"]:
            if sha(m["body"].encode()) != m["body_sha256"]:
                raise ValueError("Discussion text hash mismatch")
            messages.append({k:v for k,v in m.items() if k != "body"} | {"scope": message_scope(m, row["merged"])})
        human = {m["id"] for m in messages if m["scope"] == "human text"}
        if not set(refs) <= human or row["truncated"]:
            raise ValueError("Missing pre-merge evidence for " + str(row["pr"]))
        output.append({"repo": row["repo"], "pr": row["pr"], "issue": row["issue"], "merged": row["merged"],
                       "qualifies": False, "reason": reason, "supporting_messages": refs,
                       "human_bodies": len(human), "messages": messages})
    return {"protocol_commit":"fa9e740d", "qualifying_pairs":0, "reviewed_prs":len(output),
            "human_bodies":sum(r["human_bodies"] for r in output), "rows":output}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New output file")
    parser.add_argument("--summarize", type=Path, help="Adjudicate previously collected text without network access")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new output path")
    if args.summarize:
        result = adjudicate(read(args.summarize))
        save(args.output, result)
        print(result["qualifying_pairs"], "qualifying pairs from", result["human_bodies"], "human messages")
        return
    def fetch(row):
        return {**row, **discussion(row["repo"], row["pr"])}
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(fetch, selection()))
    save(args.output, rows)
    for r in rows:
        print(r["repo"], r["pr"], sum(message_scope(m, r["merged"]) == "human text" for m in r["messages"]), "human messages")


if __name__ == "__main__":
    main()

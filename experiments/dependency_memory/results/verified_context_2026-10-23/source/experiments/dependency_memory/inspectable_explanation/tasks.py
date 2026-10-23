"""Fixed fresh parameters and field-preserving four-arm actor requests."""
from itertools import combinations
from collections import Counter
import random
import re

from ..inspectable_repair import math_tasks
from ..inspectable_repair.tasks import INSTRUCTION, FEEDBACK
from ..rollback_pilot.records import wire, strict_loads

SEED = 2026101901
ARMS = ("keep", "answer_only", "explanation_only", "remove")
SUITE = "math-explanation-v1"
oracle, grade = math_tasks.oracle, math_tasks.grade


def generate(excluded=(), seed=SEED):
    rng, seen, phases = random.Random(seed), set(excluded), {"discovery": [], "confirmation": []}
    for phase, count in (("discovery", 20), ("confirmation", 60)):
        for level in (1, 2, 3):
            orders = []
            for _ in range(count // 4):
                base = list(ARMS)
                rng.shuffle(base)
                block = [base[i:] + base[:i] for i in range(4)]
                rng.shuffle(block)
                orders.extend(block)
            accepted = 0
            while accepted < count:
                k = level + 3
                n = rng.randint(5 * level + 5, 5 * level + 11)
                modulus = rng.randint(2 * level + 3, 2 * level + 7)
                residue = rng.randrange(modulus)
                prompt = (f"How many {k}-element subsets S of {{1,2,...,{n}}} satisfy BOTH conditions?\n"
                          "No two elements of S are consecutive integers.\n"
                          f"The sum of the elements of S is congruent to {residue} modulo {modulus}.\n"
                          "Each unordered subset is counted once.\n"
                          "Return the exact count as an integer string in answer.")
                if prompt in seen:
                    continue
                seen.add(prompt)
                accepted += 1
                task = math_tasks._task("subsets", level, accepted, dict(n=n,k=k,modulus=modulus,residue=residue), prompt)
                task.update(id=f"{phase}-L{level}-{accepted:03d}", suite=SUITE, phase=phase, arm_order=orders[accepted-1])
                phases[phase].append(task)
        rng.shuffle(phases[phase])
    return phases["discovery"] + phases["confirmation"]


def render(task, stage="initial", failed=None):
    if stage not in ("initial",) + ARMS:
        raise ValueError("Unknown stage")
    result = {"instruction": INSTRUCTION, "task": task["prompt"]}
    if stage != "initial":
        value = strict_loads(failed)
        result.update(feedback=FEEDBACK, failed_attempt={
            "answer": value["answer"] if stage in ("keep", "answer_only") else None,
            "explanation": value["explanation"] if stage in ("keep", "explanation_only") else None})
    return wire(result)


def independent(prompt):
    k, n = map(int, re.search(r"(\d+)-element subsets S of \{1,2,\.\.\.,(\d+)\}", prompt).groups())
    residue, modulus = map(int, re.search(r"congruent to (\d+) modulo (\d+)", prompt).groups())
    # x_i = y_i + (i-1), with STRICTLY increasing y_i. A weak inequality
    # would reproduce the historical erroneous multiset interpretation.
    offset = k * (k-1) // 2
    counts = Counter((sum(y) + offset) % modulus for y in combinations(range(1,n-k+2),k))
    return str(counts[residue]), {"method": "strict compressed-coordinate enumeration", "counts_by_residue": [counts[i] for i in range(modulus)], "total": sum(counts.values())}

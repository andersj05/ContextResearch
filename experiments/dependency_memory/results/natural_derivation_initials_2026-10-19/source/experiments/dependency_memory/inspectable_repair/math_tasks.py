"""Versioned, text-only math ladder with exact finite evaluators."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb, prod
import random
import re

from ..rollback_pilot.records import strict_loads, wire
from .tasks import render, SCHEMA

SUITE = "math-v1"
SEED = 2026101602
FAMILIES = {"paths": "Lattice paths", "subsets": "Modular counting",
            "probability": "Conditional probability", "necklaces": "Rotational colorings"}
LEVELS = {1: "Core", 2: "Stretch", 3: "Challenge"}


def generate(seed=SEED, per_family=6):
    """Two variants at each of three fixed levels; no outcome-driven selection."""
    if per_family != 6:
        raise ValueError("math-v1 freezes six tasks per family (two at each of three levels)")
    rng, cohort = random.Random(seed), []
    integer = 'Return the exact count as an integer string in answer.'
    for level in (1, 2, 3):
        for variant in (1, 2):
            east, north, turns = ((5, 5, 4), (7, 6, 6), (8, 8, 8))[level-1]
            east += variant-1
            blocked = sorted(rng.sample([(x, y) for x in range(1, east) for y in range(1, north)], level))
            data = {"east": east, "north": north, "turns": turns, "blocked": [list(p) for p in blocked]}
            prompt = (f"Count paths from (0,0) to ({east},{north}) using only E=(1,0) and N=(0,1).\n"
                      f"Never visit these vertices: {'; '.join(f'({x},{y})' for x,y in blocked)}.\n"
                      f"Use exactly {turns} turns. A turn is a change between consecutive step directions.\n"
                      "The first step is not a turn. Different E/N step sequences are distinct paths.\n" + integer)
            cohort.append(_task("paths", level, variant, data, prompt))

            n, k, modulus = ((12, 4, 5), (17, 5, 7), (23, 6, 9))[level-1]
            n += variant-1
            residue = rng.randrange(modulus)
            data = {"n": n, "k": k, "modulus": modulus, "residue": residue}
            prompt = (f"How many {k}-element subsets S of {{1,2,...,{n}}} satisfy BOTH conditions?\n"
                      "No two elements of S are consecutive integers.\n"
                      f"The sum of the elements of S is congruent to {residue} modulo {modulus}.\n"
                      "Each unordered subset is counted once.\n" + integer)
            cohort.append(_task("subsets", level, variant, data, prompt))

            counts = ([4, 4, 3], [4, 4, 3, 3], [5, 4, 4, 3])[level-1].copy()
            counts[variant-1] += variant-1
            values = [1, 2, 4, 7][:len(counts)]
            draw = level+3
            threshold = (10, 17, 23)[level-1]+variant-1
            red = 1 if level == 1 else 2
            data = {"counts": counts, "values": values, "draw": draw, "threshold": threshold,
                    "blue_parity": variant-1, "red": red}
            colors = ["red", "blue", "green", "gold"][:len(counts)]
            prompt = ("An urn contains " + ", ".join(f"{c} {name} balls (value {v} each)" for name,c,v in zip(colors,counts,values)) + ".\n"
                      f"Choose {draw} balls uniformly without replacement; all physical balls are distinguishable.\n"
                      f"Condition on: their total value is at least {threshold} AND the number of blue balls is {'even' if variant == 1 else 'odd'}.\n"
                      f"What is the conditional probability that exactly {red} of the chosen balls are red?\n"
                      'Return an exact fraction "p/q" in answer, not a decimal; equivalent fractions are accepted.')
            cohort.append(_task("probability", level, variant, data, prompt))

            counts = ([3, 5+variant-1], [3, 3, 3+variant-1], [4, 4, 4+variant-1])[level-1]
            restriction = "red" if level < 3 else "all"
            data = {"counts": counts, "restriction": restriction}
            prompt = (f"Arrange {sum(counts)} beads on a circle: " + ", ".join(f"{c} {color}" for c,color in zip(counts,["red","blue","green"])) + ".\n"
                      + ("No two red beads may be adjacent." if restriction == "red" else "No adjacent beads may have the same color.") + " This includes the last and first positions.\n"
                      "Beads of the same color are indistinguishable. Two arrangements are equivalent exactly when one is a rotation of the other.\n"
                      "Reflections are NOT identified unless they are also rotations. Count equivalence classes.\n" + integer)
            cohort.append(_task("necklaces", level, variant, data, prompt))
    return cohort


def _task(family, level, variant, data, prompt):
    return {"id": f"{family}-L{level}-{variant:02}", "suite": SUITE, "family": family,
            "level": level, "difficulty": LEVELS[level],
            "title": f"{FAMILIES[family]} · {LEVELS[level]} {variant}", "data": data, "prompt": prompt}


def oracle(task):
    answer, checks = _oracle(task["family"], wire(task["data"]))
    return answer, list(checks)


@lru_cache(maxsize=512)
def _oracle(family, serialized):
    d = strict_loads(serialized)
    if family == "paths":
        blocked = {tuple(p) for p in d["blocked"]}
        states = {(0, 0, "", 0): 1}
        for _ in range(d["east"]+d["north"]):
            following = defaultdict(int)
            for (x, y, last, turns), count in states.items():
                for direction, nx, ny in (("E", x+1, y), ("N", x, y+1)):
                    nt = turns+int(bool(last) and last != direction)
                    if nx <= d["east"] and ny <= d["north"] and (nx,ny) not in blocked and nt <= d["turns"]:
                        following[nx,ny,direction,nt] += count
            states = following
        by_last = {last: states.get((d["east"],d["north"],last,d["turns"]), 0) for last in ("E","N")}
        answer = sum(by_last.values())
        return str(answer), (f"Count prefixes by (x, y, last direction, turns), discarding blocked vertices.",
                             f"Valid paths ending in E: {by_last['E']}; ending in N: {by_last['N']}.", f"Total: {answer}.")
    if family == "subsets":
        states = {(0, 0, False): 1}
        for value in range(1, d["n"]+1):
            following = defaultdict(int)
            for (size, remainder, previous), count in states.items():
                following[size,remainder,False] += count
                if not previous and size < d["k"]:
                    following[size+1,(remainder+value)%d["modulus"],True] += count
            states = following
        counts = [sum(states.get((d["k"],r,p),0) for p in (False,True)) for r in range(d["modulus"])]
        return str(counts[d["residue"]]), (f"Process integers in order, tracking subset size, sum remainder and whether the previous integer was chosen.",
                                           f"Counts by remainder 0..{d['modulus']-1}: {counts}.",
                                           f"All nonconsecutive subsets: {sum(counts)} = C({d['n']-d['k']+1},{d['k']}).")
    if family == "probability":
        numerator = denominator = 0
        for amounts in product(*(range(c+1) for c in d["counts"])):
            if sum(amounts) != d["draw"] or amounts[1]%2 != d["blue_parity"] or sum(a*v for a,v in zip(amounts,d["values"])) < d["threshold"]:
                continue
            ways = prod(comb(c,a) for c,a in zip(d["counts"],amounts))
            denominator += ways
            numerator += ways*(amounts[0] == d["red"])
        if not denominator:
            raise ValueError("Empty conditioning event")
        p = Fraction(numerator, denominator)
        return f"{p.numerator}/{p.denominator}", ("Weight each color-count vector by the product of binomial coefficients.",
                                                f"Conditioning event: {denominator} physical subsets.",
                                                f"Event with exactly {d['red']} red balls: {numerator} subsets.",
                                                f"Conditional probability: {numerator}/{denominator} = {p.numerator}/{p.denominator}.")
    if family == "necklaces":
        remaining, representatives = d["counts"].copy(), set()
        labeled = 0
        def forbidden(a, b):
            return a == b and (d["restriction"] == "all" or a == 0)
        def visit(word):
            nonlocal labeled
            if not any(remaining):
                if forbidden(word[-1],word[0]):
                    return
                labeled += 1
                representatives.add(min(word[i:]+word[:i] for i in range(len(word))))
                return
            for color, count in enumerate(remaining):
                if count and (not word or not forbidden(word[-1],color)):
                    remaining[color] -= 1
                    visit(word+(color,))
                    remaining[color] += 1
        visit(())
        return str(len(representatives)), (f"Valid colorings of labeled circular positions: {labeled}.",
                                          "Map each coloring to its lexicographically smallest rotation; retain distinct representatives.",
                                          f"Rotation classes: {len(representatives)}. Reflections are not merged.")
    raise ValueError("Unknown math family")


def parse_answer(text, family):
    if type(text) is not str or len(text.encode("utf-8")) > 8192:
        raise ValueError("Response must be at most 8192 UTF-8 bytes")
    value = strict_loads(text)
    if type(value) is not dict or set(value) != {"answer", "explanation"} or any(type(v) is not str for v in value.values()):
        raise ValueError("Expected answer and explanation strings only")
    pattern = r"(?:0|[1-9][0-9]{0,29})/[1-9][0-9]{0,29}" if family == "probability" else r"(?:0|[1-9][0-9]{0,29})"
    if family not in FAMILIES or not re.fullmatch(pattern, value["answer"]):
        raise ValueError("Answer must be an exact nonnegative count or fraction in the task's format")
    if family == "probability":
        p = Fraction(value["answer"])
        value["answer"] = f"{p.numerator}/{p.denominator}"
    return value


def grade(task, text):
    expected, checks = oracle(task)
    try:
        value = parse_answer(text, task["family"])
    except ValueError as error:
        return {"status": "invalid", "correct": False, "answer": None, "expected": expected, "checks": checks, "detail": str(error)}
    correct = value["answer"] == expected
    return {"status": "correct" if correct else "incorrect", "correct": correct,
            "answer": value["answer"], "expected": expected, "checks": checks, "explanation": value["explanation"]}


def fixture_answer(task, repair, is_keep):
    expected = oracle(task)[0]
    correct = repair and (task["family"] in {"paths", "necklaces"} or (task["family"] == "subsets") == is_keep)
    wrong = "0/1" if task["family"] == "probability" else "0"
    if wrong == expected:
        wrong = "1/1" if task["family"] == "probability" else "1"
    return expected if correct else wrong

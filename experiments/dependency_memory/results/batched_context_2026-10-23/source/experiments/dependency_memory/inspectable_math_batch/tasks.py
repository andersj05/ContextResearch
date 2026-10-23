"""New parameter draws; preserve the pilot's four visible problem types."""
import random

from ..inspectable_repair import math_tasks as pilot
from ..inspectable_repair.math_tasks import oracle, grade, render, parse_answer, fixture_answer

SUITE = "math-batch-v1"
SEED = 2026101603
FAMILIES, LEVELS = pilot.FAMILIES, pilot.LEVELS


def generate(seed=SEED, per_cell=10):
    if per_cell != 10:
        raise ValueError("The batch freezes ten tasks per family and level")
    rng, cohort = random.Random(seed), []
    seen = {t["prompt"] for t in pilot.generate()}
    # All-color necklace counts are unordered up to relabeling; exclude pilot
    # structures as well as exact prompt strings and avoid new relabel duplicates.
    def necklace_key(counts,level):
        return (level,tuple(sorted(counts)) if level == 3 else (counts[0],*sorted(counts[1:])))
    necklace_keys = {necklace_key(t["data"]["counts"],t["level"]) for t in pilot.generate() if t["family"] == "necklaces"}
    integer = "Return the exact count as an integer string in answer."
    for level in LEVELS:
        for family in FAMILIES:
            orders = ["keep"]*5 + ["remove"]*5
            rng.shuffle(orders)
            accepted = 0
            for _ in range(10000):
                if accepted == per_cell:
                    break
                if family == "paths":
                    base = (5, 6, 7)[level-1]
                    east, north = rng.randint(base, base+1), rng.randint(base, base+1)
                    turns = rng.choice((2*level+1, 2*level+2, 2*level+3))
                    blocked = sorted(rng.sample([(x,y) for x in range(1,east) for y in range(1,north)], level))
                    data = dict(east=east,north=north,turns=turns,blocked=[list(p) for p in blocked])
                    prompt = (f"Count paths from (0,0) to ({east},{north}) using only E=(1,0) and N=(0,1).\n"
                              f"Never visit these vertices: {'; '.join(f'({x},{y})' for x,y in blocked)}.\n"
                              f"Use exactly {turns} turns. A turn is a change between consecutive step directions.\n"
                              "The first step is not a turn. Different E/N step sequences are distinct paths.\n"+integer)
                elif family == "subsets":
                    base, k = ((12,4),(17,5),(23,6))[level-1]
                    n, modulus = rng.randint(base-1,base+1), rng.randint(3+2*level,5+2*level)
                    residue = rng.randrange(modulus)
                    data = dict(n=n,k=k,modulus=modulus,residue=residue)
                    prompt = (f"How many {k}-element subsets S of {{1,2,...,{n}}} satisfy BOTH conditions?\n"
                              "No two elements of S are consecutive integers.\n"
                              f"The sum of the elements of S is congruent to {residue} modulo {modulus}.\n"
                              "Each unordered subset is counted once.\n"+integer)
                elif family == "probability":
                    colors = ["red","blue","green","gold"][:3 if level == 1 else 4]
                    counts = [rng.randint(3,4) for _ in colors]
                    values = [1, rng.randint(2,3), rng.randint(4,5), rng.randint(6,8)][:len(colors)]
                    draw, parity, red = level+3, rng.randrange(2), (1 if level == 1 else 2)
                    threshold = round(draw*sum(c*v for c,v in zip(counts,values))/sum(counts))+rng.randint(-2,2)
                    data = dict(counts=counts,values=values,draw=draw,threshold=threshold,blue_parity=parity,red=red)
                    prompt = ("An urn contains "+", ".join(f"{c} {color} balls (value {v} each)" for color,c,v in zip(colors,counts,values))+".\n"
                              f"Choose {draw} balls uniformly without replacement; all physical balls are distinguishable.\n"
                              f"Condition on: their total value is at least {threshold} AND the number of blue balls is {'odd' if parity else 'even'}.\n"
                              f"What is the conditional probability that exactly {red} of the chosen balls are red?\n"
                              'Return an exact fraction "p/q" in answer, not a decimal; equivalent fractions are accepted.')
                else:
                    if level == 1:
                        counts = [rng.randint(2,4),rng.randint(4,9)]
                    elif level == 2:
                        counts = [rng.randint(2,4),rng.randint(2,4),rng.randint(2,4)]
                    else:
                        counts = sorted(rng.randint(3,6) for _ in range(3))
                        if sum(counts) > 15:
                            continue
                    if necklace_key(counts,level) in necklace_keys:
                        continue
                    restriction = "all" if level == 3 else "red"
                    data = dict(counts=counts,restriction=restriction)
                    prompt = (f"Arrange {sum(counts)} beads on a circle: "+", ".join(f"{c} {color}" for c,color in zip(counts,["red","blue","green"]))+".\n"
                              +("No two red beads may be adjacent." if restriction == "red" else "No adjacent beads may have the same color.")+" This includes the last and first positions.\n"
                              "Beads of the same color are indistinguishable. Two arrangements are equivalent exactly when one is a rotation of the other.\n"
                              "Reflections are NOT identified unless they are also rotations. Count equivalence classes.\n"+integer)
                if prompt in seen:
                    continue
                seen.add(prompt)
                if family == "necklaces":
                    necklace_keys.add(necklace_key(counts,level))
                accepted += 1
                task = pilot._task(family,level,accepted,data,prompt)
                task.update(suite=SUITE, first_arm=orders[accepted-1])
                cohort.append(task)
            if accepted != per_cell:
                raise ValueError("Parameter space exhausted")
    rng.shuffle(cohort)
    return cohort

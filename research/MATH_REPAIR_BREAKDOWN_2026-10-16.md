# Math repair results by task type and difficulty

The 120-task GPT-5.6 Luna low batch shows different descriptive patterns across
task families: removal repairs more modular-counting failures, while keeping
repairs all three failed rotational-coloring tasks. The overall comparison is
still inconclusive: keep **17/55**, remove **20/55**, with nine keep-only and
twelve remove-only successes (exact paired p = 0.663624).

This is a **post hoc inspection dated October 16, 2026**, using the completed
[batch report](../experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/README.md),
[frozen tasks](../experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/manifest.json),
and saved responses. No new model calls were made. The original protocol,
allocation, grades and analysis are unchanged. All 21 pairs with different
correctness outcomes were inspected; the four detailed examples below were
selected afterward to cover every family and two wins in each direction.
They do not estimate how often a particular reasoning failure occurs.

## By task type

Repair denominators include only tasks whose initial answer was wrong. Both
conditions receive the same task and rejection feedback. Keep also receives
the failed answer **and its explanation**; remove receives neither. Each
condition gets one response in a fresh isolated session.

| Task type | Initial correct | Keep repairs | Remove repairs | Keep-only / remove-only |
|---|---:|---:|---:|---:|
| Lattice paths | 1/30 (3.3%) | 4/29 (13.8%) | 4/29 (13.8%) | 3 / 3 |
| Modular counting | 16/30 (53.3%) | 4/14 (28.6%) | 9/14 (64.3%) | 1 / 6 |
| Conditional probability | 21/30 (70.0%) | 6/9 (66.7%) | 7/9 (77.8%) | 2 / 3 |
| Rotational colorings | 27/30 (90.0%) | 3/3 (100%) | 0/3 (0%) | 3 / 0 |

Removal's three extra successes overall decompose into **+5 modular, +1
probability, 0 paths, and -3 rotational colorings**. The aggregate gives more
weight to families that generated more failures: paths alone supply 29/55.
The three rotational-coloring failures are a very small selected subset of
the easiest family overall. Neither subgroup contrast establishes a policy
that generalizes to new tasks.

## By authored difficulty

| Level | Initial correct | Keep repairs | Remove repairs | Remove minus keep |
|---|---:|---:|---:|---:|
| Core | 23/40 (57.5%) | 4/17 (23.5%) | 9/17 (52.9%) | +5 tasks |
| Stretch | 25/40 (62.5%) | 4/15 (26.7%) | 4/15 (26.7%) | 0 tasks |
| Challenge | 17/40 (42.5%) | 9/23 (39.1%) | 7/23 (30.4%) | -2 tasks |

These levels are parameter settings, not a calibrated scale: Stretch initially
outperformed Core. The apparent Challenge preference for keeping depends on
the three rotational-coloring failures. Across the other Challenge failures,
keep repairs 6/20 and remove 7/20. This is a descriptive decomposition, not a
new primary comparison or a reason to exclude the rotational tasks.

Each cell below has ten initial tasks. A repair entry is **keep / remove,
out of the number of initial failures**; zero failures means no comparison.

| Task type | Core | Stretch | Challenge |
|---|---|---|---|
| Lattice paths | 2 / 4, out of 10 | 1 / 0, out of 9 | 1 / 0, out of 10 |
| Modular counting | 1 / 4, out of 6 | 1 / 3, out of 4 | 2 / 2, out of 4 |
| Conditional probability | 1 / 1, out of 1 | 2 / 1, out of 2 | 3 / 5, out of 6 |
| Rotational colorings | No initial failures | No initial failures | 3 / 0, out of 3 |

## Four checked examples

The numerical checks below use finite enumeration of paths, ordinary subsets,
bead positions and distinguishable physical balls. They agree with the existing
[independent prompt-derived audit](../experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/independent_audit.json).
The explanations are visible model justifications, not a recording of private
reasoning. Only final answers were graded in the experiment.

### Removing a repeated wrong assumption in modular counting

**Core 1, `subsets-L1-01`: initial 38; keep 59; remove 13 (correct).**

Choose four nonconsecutive integers from 1 through 11, with sum congruent to
4 modulo 6. For ordered choices, subtract 0, 1, 2 and 3. The result must still
contain four **distinct** integers from 1 through 8: an original gap of at
least two becomes a gap of at least one. For example, (1,3,5,7) maps to (1,2,3,4).
The sum decreases by six, preserving its residue.

Both the initial and keep explanations instead call the transformed objects
**multisets**, which allow repeated elements. Keep changes the claimed count
from 38 to 59 while retaining that incorrect characterization. Neither claimed
count should be treated as a verified count of those multisets. Remove uses
ordinary subsets and correctly counts transformed sums 10, 16 and 22 as
1, 7 and 5 possibilities: **1 + 7 + 5 = 13**.

This is direct evidence that the same wrong premise appears in the initial
and kept explanations. It is consistent with the failed explanation steering
the repair, but one generated pair cannot establish that causal mechanism.

[Replay](http://127.0.0.1:8765/#runs/inspectable_math_batch_2026-10-16/task/subsets-L1-01)
and [saved keep response](../experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/calls/subsets-L1-01--keep.json).

### Keeping useful partial counts in lattice paths

**Core 1, `paths-L1-01`: initial 59; keep 63 (correct); remove 70.**

Count paths from (0,0) to (6,5) with exactly four turns, avoiding (1,4).
All three explanations correctly start with 40 paths beginning east and 30
beginning north, before excluding the forbidden vertex. The initial answer
subtracts eight and three. Keep corrects these to **four and three**, giving
**(40 - 4) + (30 - 3) = 63**.

Remove incorrectly claims that no qualifying path can visit (1,4), so it keeps
all 70. A concrete counterexample is `ENNNNEEEENE`: it reaches (6,5), has four
turns, and visits (1,4). Direct enumeration confirms the four/east and
three/north exclusions.

The kept explanation preserves correct base counts and fixes a local error.
The removed explanation independently obtains those same base counts but
introduces a false impossibility claim. This does not show that removal always
loses the useful structure; here it retains the structure and mishandles one
constraint.

[Replay](http://127.0.0.1:8765/#runs/inspectable_math_batch_2026-10-16/task/paths-L1-01)
and [saved keep response](../experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/calls/paths-L1-01--keep.json).

### Keeping and recovering a factor of two in rotational colorings

**Challenge 10, `necklaces-L3-10`: initial 8; keep 12 (correct); remove 6.**

Arrange three red, three blue and five green beads on a circle. Adjacent colors
must differ; rotations are identified but reflections are not. All three
responses correctly identify 11 placements of the green beads on indexed
positions. In each placement, the six remaining positions contain exactly
one adjacent pair.

That pair must be red-blue or blue-red: **two orientations**. Once it is colored,
choose two of the remaining four positions for red: **C(4,2) = 6** choices.
There are therefore **2 x 6 = 12** assignments per green placement, 132 indexed
arrangements, and 132/11 = **12** rotation classes. No nonidentity rotation
fixes an arrangement with these color counts.

Keep explicitly supplies the correct factor of two. Remove reports six
assignments per placement, exactly half the required count. Its number is
consistent with counting only one orientation, although the brief explanation
does not disclose the enumeration. All three responses use the same broad
decomposition, so this example is a local counting difference rather than
evidence that one condition discovered an entirely different method.

[Replay](http://127.0.0.1:8765/#runs/inspectable_math_batch_2026-10-16/task/necklaces-L3-10)
and [saved keep response](../experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/calls/necklaces-L3-10--keep.json).

### Removing and recomputing a conditional probability

**Challenge 7, `probability-L3-07`: initial 60/469; keep 195/328;
remove 6/49 (correct).**

Draw six distinguishable balls from an urn with three red (value 1), four blue
(value 3), four green (value 4), and three gold (value 8). Condition on total
value at least 23 and an even blue count; ask for exactly two red balls.

The initial explanation counts **120 favorable / 938 qualifying** selections.
Its numerator is correct. Keep changes both counts to **390 / 656**, losing
that correct partial result. Remove obtains **120 / 980 = 6/49**.

An independent breakdown by zero, two or four blue balls gives qualifying
counts **149 + 816 + 15 = 980**, and favorable counts **66 + 54 + 0 = 120**.
This example prevents an overly simple story that keeping always preserves
good work: the kept response can abandon it too. The short outputs do not
reveal why its count changed so substantially.

[Replay](http://127.0.0.1:8765/#runs/inspectable_math_batch_2026-10-16/task/probability-L3-07)
and [saved remove response](../experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/calls/probability-L3-07--remove.json).

## Complete inventory of differing outcomes

These are all 21 pairs in which exactly one correction is correct. The other
34 pairs comprise eight both-correct and 26 both-wrong outcomes. Numeric
answers are shown as returned, with the correct one in bold.

| Task | Initial | Keep | Remove |
|---|---:|---:|---:|
| necklaces-L3-06 | 22 | **56** | 36 |
| necklaces-L3-08 | 137 | **200** | 504 |
| necklaces-L3-10 | 8 | **12** | 6 |
| paths-L1-01 | 59 | **63** | 70 |
| paths-L1-03 | 22 | 18 | **24** |
| paths-L1-09 | 150 | 92 | **132** |
| paths-L1-10 | 23 | 35 | **31** |
| paths-L2-04 | 60 | **139** | 184 |
| paths-L3-08 | 885 | **810** | 1200 |
| probability-L2-01 | 1/18 | **4/81** | 4/73 |
| probability-L3-04 | 42/209 | **84/421** | 52/161 |
| probability-L3-05 | 198/845 | 22/91 | **198/821** |
| probability-L3-07 | 60/469 | 195/328 | **6/49** |
| probability-L3-08 | 2/11 | 186/599 | **186/1031** |
| subsets-L1-01 | 38 | 59 | **13** |
| subsets-L1-02 | 35 | 80 | **33** |
| subsets-L1-07 | 9 | 12 | **10** |
| subsets-L2-03 | 123 | 94 | **113** |
| subsets-L2-05 | 212 | 240 | **113** |
| subsets-L3-01 | 1848 | 461 | **1847** |
| subsets-L3-04 | 1375 | **1374** | 1309 |

## What this supports

The failed explanation can contain both useful structure and incorrect
assumptions. The inspected outputs illustrate preserving, correcting and
abandoning pieces of that structure in both conditions. Neither condition
repeated the exact initial wrong numeric answer in any of the 55 repairs, so
the observed failures are more varied than simply copying the old answer.

These observations support tracking the correctness of intermediate claims in
a future experiment; they do not establish anchoring as the mechanism. Each
task has only one sample per condition, related tasks share templates, and
provider sampling seeds are unavailable. Task-family calibration and repeated
paired samples would help separate a repeatable retention effect from ordinary
response variation. No such follow-up is run here, and no native-compaction or
private-reasoning claim follows from this visible-text intervention.

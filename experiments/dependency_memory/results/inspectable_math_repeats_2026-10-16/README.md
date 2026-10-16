# Six repeats of modular counting and rotational coloring repairs

**The modular-counting removal advantage did not repeat at the family level.**
Both conditions corrected **40/84 (47.6%)** new modular repairs. Keeping still
performed better on the three rotational-coloring failures: **17/18 (94.4%)**
versus **12/18 (66.7%)**, a smaller gap than the original 3/3 versus 0/3.

All **204 new responses** completed on **GPT-5.6 Luna low**, with zero unknowns
or invalid answer formats. Each of the 17 historical failures received six
new keep/remove pairs. The exact original task, failed answer and explanation
were held fixed; no initial answers were regenerated. The original results
below are separate reference observations, not part of the new denominators.

## Family results

| Family | Original tasks | Original keep / remove | New keep | New remove | Remove minus keep |
|---|---:|---:|---:|---:|---:|
| Modular counting | 14 | 4/14 / 9/14 | 40/84 (47.6%) | 40/84 (47.6%) | +0.0 pp |
| Rotational colorings | 3 | 3/3 / 0/3 | 17/18 (94.4%) | 12/18 (66.7%) | -27.8 pp |

Across modular originals, **six favor removal, five favor keeping, and three
tie** over the six repeats. The overall tie therefore hides task-specific
differences. Across rotational originals, **two favor keeping and one ties**.
There are only three distinct original task identities in that family.

The pooled result is keep 57/102 versus remove 52/102: 26 keep-only wins,
21 remove-only wins, 31 both-correct and 24 both-wrong pairs. Pooling weights
the 14 modular originals more heavily than the three rotational originals.
All pairs are complete. No independent-pair p-value is reported: repeats
share the same original task and failed attempt.

## Results by original task

Each new denominator is six responses. The original outcome is one response
per condition from the parent batch. These rows include prior ties as well as
prior wins in either direction.

| Original task | Original keep / remove | New keep | New remove |
|---|---|---:|---:|
| necklaces-L3-06 | correct / wrong | 6/6 | 4/6 |
| necklaces-L3-08 | correct / wrong | 5/6 | 2/6 |
| necklaces-L3-10 | correct / wrong | 6/6 | 6/6 |
| subsets-L1-01 | wrong / correct | 0/6 | 6/6 |
| subsets-L1-02 | wrong / correct | 2/6 | 3/6 |
| subsets-L1-03 | wrong / wrong | 3/6 | 1/6 |
| subsets-L1-07 | wrong / correct | 5/6 | 6/6 |
| subsets-L1-08 | wrong / wrong | 3/6 | 3/6 |
| subsets-L1-09 | correct / correct | 4/6 | 4/6 |
| subsets-L2-02 | wrong / wrong | 3/6 | 4/6 |
| subsets-L2-03 | wrong / correct | 1/6 | 3/6 |
| subsets-L2-04 | correct / correct | 4/6 | 3/6 |
| subsets-L2-05 | wrong / correct | 3/6 | 1/6 |
| subsets-L3-01 | wrong / correct | 6/6 | 3/6 |
| subsets-L3-02 | correct / correct | 5/6 | 1/6 |
| subsets-L3-04 | correct / wrong | 0/6 | 1/6 |
| subsets-L3-07 | wrong / wrong | 1/6 | 1/6 |

## Variation across repeat rounds

Each round contains the same 14 modular and three rotational originals.
The table gives keep / remove successes within that family and round.
Round labels describe the frozen allocation order, not synchronized timing.

| Round | Modular keep / remove out of 14 | Rotational keep / remove out of 3 |
|---|---:|---:|
| 1 | 6 / 5 | 3 / 1 |
| 2 | 8 / 4 | 3 / 2 |
| 3 | 6 / 6 | 2 / 3 |
| 4 | 6 / 8 | 3 / 1 |
| 5 | 7 / 10 | 3 / 2 |
| 6 | 7 / 7 | 3 / 3 |

Modular counting favors keeping in two rounds, removal in two, and ties in
two. Rotational coloring favors keeping in four rounds, removal in one, and
ties in one. These are repeated measurements of the same tasks, not six
independent confirmations.

## What happened to the illustrative cases

- **The incorrect multiset transformation repeats reliably on `subsets-L1-01`.**
  Keep is wrong in all six repeats (51, then 57 five times), and all six visible
  explanations retain the incorrect multiset/weak-inequality characterization.
  Remove returns the correct answer 13 in all six and describes ordinary
  subsets. This repeats the earlier task-specific pattern, despite the family
  average tying. [First kept response](calls/subsets-L1-01-R01--keep.json),
  [last kept response](calls/subsets-L1-01-R06--keep.json), and
  [last removed response](calls/subsets-L1-01-R06--remove.json).
- **The earlier missing factor of two is not persistent on `necklaces-L3-10`.**
  Both conditions now return 12 in all six repeats. The earlier remove-only
  error does not recur in this sample. [Example remove response](calls/necklaces-L3-10-R03--remove.json).
- **The remaining rotational advantage comes from the other two tasks.**
  `necklaces-L3-06` is keep 6/6 versus remove 4/6; `necklaces-L3-08` is keep
  5/6 versus remove 2/6. On the latter, one repeat favors removal, so even
  that task does not have a deterministic winning condition.
  [Opposite-direction repeat](calls/necklaces-L3-08-R03--remove.json).
- **Some original modular wins reverse over repeats.** `subsets-L3-01` was
  originally a remove-only win, but now has keep 6/6 versus remove 3/6.
  The initial one-shot outcome was not a reliable task-level ranking.

These descriptions concern final answers and visible justifications. The
experiment does not expose private reasoning, and it does not establish
anchoring as the causal mechanism.

## Difficulty and assigned order

| Authored level | Keep | Remove |
|---|---:|---:|
| Core | 17/36 | 23/36 |
| Stretch | 11/24 | 11/24 |
| Challenge | 29/42 | 18/42 |

These are conditional historical failures, not a newly sampled difficulty
ladder. The Challenge group includes all three rotational originals.
Keep-first pairs give keep 30/51 versus remove 25/51; remove-first pairs give
27/51 for both. Each original has three assignments to each order. These
order summaries are descriptive and do not identify a timing effect.

## Scope and interpretation

The user requested this follow-up after seeing the parent family contrasts.
All 17 eligible failures in the two selected families were retained, including
prior repair ties. Six repeats and 204 admissions were frozen in commit
`70fcffc3` before collection, with seed 2026101604 and four isolated workers.
No outcome changed the allocation, and no admitted request was retried.

Both arms receive identical full task facts and binary rejection feedback.
Keep also receives the original failed answer and explanation; remove omits
both. Earlier corrections, other repeats, evaluator answers and hidden
reasoning are not supplied. This tests visible failed-attempt retention on
these selected failures, not native compaction or general performance on new
math problems. Provider revision and sampling seed remain unavailable.

The evidence does **not** justify choosing removal for modular counting as a
whole. The rotational result supports a repeated descriptive advantage on
two of these three failures, with limited task diversity. The multiset case
is a particularly consistent example to retain for future mechanism tests.

## Accounting and checks

Collection wall time: **860.54 seconds**. Summed
request time: **3388.51 seconds** across four workers.
New usage: **548,076 input tokens**, including
356,608 cached; **356,498 output tokens**, including
338,742 reasoning. Cached input and reasoning are subsets,
not additional totals. Historical baseline usage is excluded. Actual
subscription debit and dollar cost are unavailable; no API billing was used.

- [Frozen manifest](manifest.json), [protocol](../../inspectable_math_repeats/PROTOCOL.md)
  and [pre-live oracle checks](pre_live_audit.json).
- [Collection verification](verification.json): 204 admissions reconciled,
  historical provenance intact, frozen order and four-worker cap verified.
- [Independent prompt-derived audit](independent_audit.json): 17 oracle answers
  and all 204 new grades agree; all 204 model/effort metadata records checked,
  with no observed tool items.
- [Independent tabulation](summary_audit.json) and its [source](audit_summary.py):
  every family, task, level, round and order count agrees with the saved analysis;
  historical responses are excluded from new usage.
- [Focused pre-live checks](pre_live_validation.json): 44 distinct tests passed
  after documented sandbox-only filesystem and localhost rechecks.

The [full offline suite](offline_validation.json) passes: **1,085 passed,
14 skipped, zero failures or errors**, across 1,099 unique test IDs. The
[scientific repository validator](scientific_validation.json) passes all 259
check categories, and the paper preview builds with 48 cited sources.
[Browser verification](browser_validation.json) confirms the completed
comparison, task and round summaries, filters and historical-context replay.

The local dashboard shows the new cohort, family comparison, original-task
summaries, round summaries and all 102 recorded paired replays. Historical
initials are labeled explicitly. The [parent report](../inspectable_math_batch_2026-10-16/README.md)
and [earlier case inspection](../../../../research/MATH_REPAIR_BREAKDOWN_2026-10-16.md)
remain separate.

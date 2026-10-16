# Larger paired mathematics batch — October 16, 2026

**No clear keep/remove advantage in this batch.** Removing the failed attempt
corrected **20/55 (36.4%)** mistakes, versus **17/55 (30.9%)** when keeping it:
remove minus keep is **+5.45 percentage points**. The paired comparison has
12 remove-only wins and nine keep-only wins; the exact two-sided discordance
p-value is **0.663624**. This does not establish equivalence or a general benefit.

The fixed cohort completed all **120 initial tasks and 230 model responses**
on **gpt-5.6-luna, low reasoning**, through the existing subscription. Initial
accuracy is **65/120 (54.2%)**. All 55 valid wrong initials received both one-shot
corrections. There are no invalid answers, missing replies, unsent required
requests, or observable tool items. The 360-admission cap was not exhausted.
Prior pilot results are excluded from every number in this report.

## Paired outcomes

| Outcome | Tasks |
|---|---:|
| Keep correct, remove wrong | 9 |
| Remove correct, keep wrong | 12 |
| Both correct | 8 |
| Both wrong | 26 |
| Incomplete pair | 0 |

The exact test conditions on the 21 discordant pairs. An independent integer
convolution reproduces p = 173965/262144. It assumes independent pairs; authored
parameter variants share templates. Only 21 pairs distinguish the conditions,
so this batch does not resolve small effects. With no missing outcomes, the
fixed-cohort completion bounds collapse to +5.45 points; these bounds are
**not confidence intervals**. Neither condition repeated the initial wrong
numeric answer in any of its 55 corrections; that does not establish an absence
of subtler influence from the failed explanation.

## Family and difficulty diagnostics

| Family | Initial correct | Eligible failures | Keep correct | Remove correct | Keep-only / remove-only |
|---|---:|---:|---:|---:|---:|
| Lattice paths | 1/30 | 29 | 4/29 | 4/29 | 3 / 3 |
| Modular counting | 16/30 | 14 | 4/14 | 9/14 | 1 / 6 |
| Conditional probability | 21/30 | 9 | 6/9 | 7/9 | 2 / 3 |
| Rotational colorings | 27/30 | 3 | 3/3 | 0/3 | 3 / 0 |

Family difficulty is uneven: paths contribute 29 of the 55 failures, while
rotational colorings contribute only three. Removal looks better on modular
counting and keeping looks better on the three failed rotational problems;
these small descriptive subgroups are not independent confirmations or grounds
for selecting a policy. The aggregate is weighted by observed failures, not
an equal-weight average of family repair rates.

| Authored level | Initial correct | Keep correct | Remove correct |
|---|---:|---:|---:|
| Core | 23/40 | 4/17 | 9/17 |
| Stretch | 25/40 | 4/15 | 4/15 |
| Challenge | 17/40 | 9/23 | 7/23 |

Levels are authored conditions, not a calibrated ability scale. Initial scores
are not strictly monotone. Each family/level cell contains ten frozen problems.
Sixty tasks were assigned keep-first and sixty remove-first, balanced five/five
within each cell before seeing outcomes. The eligible groups are 28 and 27:
keep-first tasks yield keep 8/28 vs remove 11/28; remove-first tasks yield 9/27
for both. These are descriptive order checks, not an additional causal test.

## What the comparison measures

This is a new exploratory expansion after inspecting the 24-task math pilot.
Construction seed 2026101603 freezes 120 new prompts and the shuffled order;
exact pilot prompts and necklace color-relabel duplicates are excluded. No
problem was replaced, resized or selected after observing its model outcome.
The [protocol](../../inspectable_math_batch/PROTOCOL.md), allocation and sources
were committed before collection in `3d52a9dc`.

Both corrections see the identical full task and binary rejection feedback.
Keep includes the failed answer **and explanation**; remove sets that field to
null. Neither sees the other correction or checker answer. Every request uses
a fresh isolated process/thread with the same pinned instructions and client.
This tests visible failed-attempt retention with all task facts preserved. It
is not native context compaction, private-reasoning rollback, or proof of an
anchoring mechanism. Explanations are visible model justifications.

The client preflight passed six unauthenticated serialization/rejection probes.
Its inert helper declarations remain disclosed in the protocol; all 230 received
records have empty MCP tool/resource inventories and only user-message,
reasoning and assistant-message item types. The expected one-response-budget
termination is accepted only after a complete answer and usage receipt. Provider
internals, immutable weight revision and sampling seed remain unavailable.

## Replay examples

These illustrate both directions and are not additional statistical evidence.
All 120 tasks are selectable in the [local dashboard](../../inspectable_repair/README.md).

- `paths-L1-01`: initial 59; keep **63 (correct)**; remove 70. The blocked-vertex
  count is corrected in the kept attempt. [Keep receipt](calls/paths-L1-01--keep.json).
- `paths-L1-09`: initial 150; keep 92; remove **132 (correct)**. Both repairs
  count 200 unrestricted paths, but differ on how many hit the forbidden vertex.
  [Remove receipt](calls/paths-L1-09--remove.json).

## Accounting and verification

Collection wall time: **973.38 seconds**. Summed request
time across four workers: **3684.26 seconds**. Known usage is
**613,959 input tokens**, including 384,128 cached, and
**359,256 output tokens**, including 341,628 reasoning. Cached input
and reasoning are subsets, not additional totals. Actual subscription debit
and dollar cost are unavailable; no API billing or credentials were used.

- [Frozen manifest](manifest.json) and [pre-live independent oracle audit](pre_live_audit.json).
- [Receipt, source, order and concurrency verification](verification.json): all
  230 admissions reconciled, all received replies regraded, peak four in flight.
- [Independent prompt-derived audit](independent_audit.json): all 120 problems
  and all 230 received grades agree with a second counting formulation.
- [Paired analysis](analysis.json), [independent summary and metadata audit](summary_audit.json),
  and its [standalone source](audit_summary.py). The extra summary check was
  written during collection to verify the frozen analysis, not change it.
- [Offline validation](offline_validation.json): 1,092 unique tests; final
  1,078 passes and 14 optional skips after rechecking one existing Windows
  atomic-replacement access error without source changes. Original failure and
  recheck are retained. Forty focused checks passed before live collection.

[Full scientific repository validation](scientific_validation.json) passes 259 check
categories. [Navigation validation](navigation_validation.json) and
[browser verification](browser_validation.json) pass. The paper preview builds
with all 48 cited sources. Browser checks cover the completed overview, filters,
paired explanation, two real replay examples and the study report at 1265×712.

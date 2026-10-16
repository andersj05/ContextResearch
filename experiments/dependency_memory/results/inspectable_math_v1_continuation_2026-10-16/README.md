# Math and abstract reasoning: combined pilot results

October 16, 2026. **12 of 23 received initial answers were correct (52.2%)**
across the fixed 24-task math-v1 cohort. One admission remains unknown after an
account-read interruption. There were **46 admissions and 45 received replies**
across two disjoint phases, below the original 72-admission ceiling. No request
was retried, no task replaced, and no response was invalid.

This reaches the prespecified 40–80% development target among received answers,
without saturating this cohort. Counting the unknown answer either way gives
**50.0–54.2%** accuracy over all 24 planned tasks; these are completion bounds,
not confidence intervals. The earlier, different [simple cohort](../inspectable_luna56_low_2026-10-16/README.md)
scored 21/24 on the same requested model/effort. This is development calibration,
not a controlled model comparison or a general ability estimate.

## Difficulty and family

Each family/level cell has two planned tasks. Fractions below use received
initial answers; the missing Core modular-counting answer remains visible.

| Family | Core | Stretch | Challenge | Total |
|---|---:|---:|---:|---:|
| Lattice paths | 0/2 | 0/2 | 0/2 | 0/6 |
| Modular counting | 1/1 (+1 unknown) | 1/2 | 0/2 | 2/5 (+1 unknown) |
| Conditional probability | 2/2 | 1/2 | 2/2 | 5/6 |
| Rotational colorings | 2/2 | 2/2 | 1/2 | 5/6 |
| All families | 5/7 (+1 unknown) | 4/8 | 3/8 | 12/23 (+1 unknown) |

The aggregate levels show a useful range on these instances, but individual
families are uneven: paths are already difficult at Core, while probability
and colorings remain mostly correct. Two variants per cell cannot establish
a stable difficulty scale. These cases are not held out; any later tuning must
be versioned and disclosed rather than replacing outcomes here.

## Corrections and examples to replay

Eleven valid wrong initial answers received one isolated correction per arm:
**keep 4/11, remove 3/11**. There were two keep-only successes, one remove-only
success, two pairs where both succeeded and six where both remained wrong.
Keeping repeated the initial wrong answer in 1/11 valid corrections; removing
repeated it in 0/11. These small descriptive counts do not establish a general
advantage for either condition.

- `probability-L2-02`: initial 18/119; keep 18/115 (correct); remove 18/121.
- `subsets-L3-01`: initial 2062; keep 2062; remove 2066 (correct).
- `paths-L1-02`: initial 32; keep 39; remove 43; exact answer 45.
- `necklaces-L3-01`: initial 18700590; keep 70 (correct); remove 98.

All problems are five-line math specifications. The model returns an answer
and brief explanation; those explanations are visible outputs, not private
reasoning. No model-generated code is executed. The 45 received-call records
contain no observable tool items and report an empty usable MCP inventory.
The pinned client's declared helper namespace and inaccessible server internals
remain the limitations described in the frozen access contract.

## Two phases, one fixed cohort

The [original phase](../inspectable_math_v1_2026-10-16/README.md) stopped after
three received replies for `paths-L1-01` and an unknown admission for
`subsets-L1-01`: account/read RPC -32603 before generation. Preserve that
reservation and its missing answer. A fresh preflight passed; the [frozen continuation](manifest.json)
then ran only the 22 never-admitted tasks, producing 42 received replies and no
further unknowns. The [amendment](source/experiments/dependency_memory/inspectable_repair/PROTOCOL_MATH_CONTINUATION.md)
was written after inspecting the interruption and first three replies.

The original [math protocol](source/experiments/dependency_memory/inspectable_repair/PROTOCOL_MATH.md)
fixes Python task seed 2026101602, gpt-5.6-luna low, one worker, fresh process/thread
per request, full task facts, no fallback and no automatic retries. Both arms
receive identical binary rejection feedback; only the failed answer/explanation
field is kept or replaced with null. No evaluator answer or other arm is sent.
The dashboard displays each phase separately and links this combined report.

## Accounting and verification

The 45 received replies report **120,240 input tokens**, including **57,984
cached**, and **74,687 output tokens**, including **71,092 reasoning tokens**.
Subsets are not added again. Summed admission time is **778.85 seconds**;
this is not wall time including the interruption and setup. Usage for the
unknown admission and actual subscription debit are unmeasured. All received
metadata requests/reports GPT-5.6 Luna low; immutable weight revision and
sampling seed are unavailable. No API key or separate API billing was used.

[Combined analysis](combined_analysis.json), with [retained analysis source](analysis_source.py),
verifies both phases, unchanged task content, disjoint identities, all 24 planned
tasks and the cumulative cap. [Receipt verification](verification.json) regrades
all 42 continuation replies; the [original verification](../inspectable_math_v1_2026-10-16/verification.json)
checks the other three and the unknown admission. Independent prompt-derived
counts agree on all expected answers and all 45 received grades across the
[original audit](../inspectable_math_v1_2026-10-16/independent_audit.json) and
[continuation audit](independent_audit.json). The audit uses a different counting
method for each family and its source was frozen before collection.

[Offline validation](offline_validation.json) covers 1,085 distinct test IDs:
1,071 final passes and fourteen optional skips. The first full-suite invocation
had one Windows file-replacement PermissionError in an older four-test module;
that module passed in isolation without source changes. Both outcomes are
retained. Three new continuation tests, added after full-suite discovery,
also verify combined missingness and budget accounting. The [full scientific
validator](scientific_validation.json) passed all 259 categories. Both preflights
passed six unauthenticated loopback probes. [Browser validation](browser_validation.json)
checks the difficulty/family filters, older runs, playback, comparisons, exact
requests, withheld evaluator answers and navigation without console errors.

Use the [local dashboard](../../inspectable_repair/README.md) to replay these
saved outputs. Replay and verification make no model calls. No paper claim is
upgraded from this small development cohort.

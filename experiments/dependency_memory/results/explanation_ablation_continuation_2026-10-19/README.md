# Failed-answer versus failed-explanation retention: completed null result

October 19, 2026. **None of the four prespecified contrasts meets the frozen
confirmation criterion.** The fixed 240-task cohort completes under a disclosed
administrative continuation: **636 admissions, 629 received replies and seven
permanently unknown outcomes**. All 455 continuation replies are known. No
admitted request was repeated. This allocation is closed, including unused calls.

## Initial answers and one-shot repairs

| Phase | Initial correct / received | Eligible natural mistakes | Full failed attempt | Answer only | Explanation only | Remove both |
|---|---:|---:|---:|---:|---:|---:|
| Discovery | 35/60 | 25 | 11/25 | 7/25 | 12/25 | 14/25 |
| Reserved confirmation | 104/178 (+2 unknown) | 74 | 39/73 (+1 missing) | 32/74 | 41/72 (+2 missing) | 36/72 (+2 missing) |

Initial accuracy is 139/238; no received response is invalid. Every correction
has the identical full task and binary feedback; only the answer/explanation
fields change. Explanation-only can itself contain a numeric answer, so this
tests visible fields rather than clean semantic separation of answer information.

## All confirmation contrasts

Differences use complete pairs. Bounds fill every missing repair score over
the 74 known eligible originals. They are **not confidence intervals** and do
not resolve the unknown eligibility of two missing initial answers.

| Contrast (first minus second) | Complete pairs | Difference | Missing-score completion bounds | Conservative exact p | Holm p |
|---|---:|---:|---:|---:|---:|
| Answer only minus full retention (primary) | 73 | -9.59 pp | -10.81 to -9.46 pp | 0.310505 | 1.0 |
| Remove minus full retention | 71 | -1.41 pp | -5.41 to -1.35 pp | 1.0 | 1.0 |
| Explanation only minus removal | 70 | +8.57 pp | +4.05 to +9.46 pp | 0.749259 | 1.0 |
| Answer only minus removal | 72 | -5.56 pp | -8.11 to -5.41 pp | 0.596615 | 1.0 |

The criterion requires >=40 complete pairs, >=15 points absolute effect,
conservative Holm p <= .05 over all four contrasts, completion bounds excluding
zero and the same discovery direction. Every contrast fails. Large p-values
do not establish equivalence; fixed missing-score bounds do not characterize
variation across future samples.

The conspicuous discovery answer-only versus removal contrast shrinks from
-28 points to -5.56 in confirmation. The primary unfavorable direction also
repeats, but the difference is smaller and not statistically clear. The other
two contrasts reverse direction. These results support neither a general
deletion benefit nor a reliable field-selection policy on fresh problems.

## Accounting and checks

GPT-5.6 Luna low uses the existing subscription, eight isolated workers and a
fresh ephemeral process/thread and empty scratch directory per request. The
continuation takes **1,119.69 seconds** wall time. Summed recorded request time
across phases is **11,188.28 seconds**, excluding lost original durations;
it is not campaign wall time. Known usage: **1,673,652 input tokens**, including
1,216,256 cached; **1,186,122 output tokens**, including 1,131,381 reasoning.
Subsets are not added again. Unknown usage, actual subscription debit/dollars,
provider weight revision and sampling seed remain unavailable. No API billing.

- [Analysis](analysis.json) and [receipt/source/model verification](verification.json):
  all 629 received replies independently regraded, eight-worker peak, no duplicate
  identity or observable tool item in received replies. Original freeze `a88d81bc`;
  continuation freeze `1b7632db`, before its first call.
- [Independent tabulation](independent_summary_audit.json): signed-coin polynomial
  convolution, exhaustive missing-score assignments and separate Holm ranks agree.
- [Offline coverage](offline_validation.json): 1,106 unique IDs, 1,092 passes,
  14 skips after the documented eight-test sandbox socket recheck. Later frame
  tests are separately recorded with their probe.
- [Scientific validation](scientific_validation.json): all 259 categories pass.
  The dedicated study verifier checks the new model records separately.

The later [authored-frame probe](../frame_probe_2026-10-19/README.md) is a separate
question. Its deliberately supplied records are not natural failed attempts,
and its outcomes are not pooled here. The [complete export guide](../inspectable_review_2026-10-19/README.md)
preserves all earlier and new results. No paper claim is upgraded.

## Frozen preparation and administrative scope

Prepared October 19, 2026, after a progress-file replacement error stopped the
[original phase](../explanation_ablation_2026-10-19/README.md). Its **181 admitted
identities remain sealed: 174 saved replies and seven permanently unknowns**,
including two initials and five repairs. No original identity is retried.

The [new manifest](manifest.json) binds every original receipt and journal,
the same 240 tasks, same 60/180 phase membership and frozen per-task arm orders.
Only never-admitted work can run. The new ceiling is 1,019 admissions, within
the original cumulative 1,200; eight isolated workers and GPT-5.6 Luna low
through the existing subscription remain. Fresh preflight passes six probes.

The [administrative amendment](../../inspectable_explanation/PROTOCOL_CONTINUATION.md)
was written after the interruption and inspection of the discovery summary.
It removes the mutable progress snapshot and preserves the original scientific
analysis and candidate-effect criteria. This is an amended authored-cohort
study, not an uninterrupted confirmation. Initial unknowns have unknown
eligibility; unknown repair outcomes remain in conservative p-values and
fixed-cohort completion bounds. No API billing or model substitution is used.

The continuation reconstruction test passes, including denial of every known
and unknown original identity, unchanged task bytes and cumulative cap, skipped
missing initials, exact remaining arm order and absence of a replaced progress
file. Every response and missing outcome is retained. This is one selected
authored template, not an external benchmark, uninterrupted confirmation,
native-compaction result, private-reasoning intervention or novelty claim.

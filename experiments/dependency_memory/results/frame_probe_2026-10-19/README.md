# Valid versus flawed derivation in authored records

October 19, 2026. **Valid partial derivations score 33/48 versus 20/48 for
flawed derivations while the same incorrect final number is held fixed.**
The paired difference is **+27.08 percentage points**, exact two-sided
**p=0.0191573**. All 192 requests are received, with no unknowns or invalids.
The single-primary-contrast candidate criterion passes. This is a scoped,
selected authored-context finding; independent replication remains open.

## All four conditions

| Supplied authored record | Correct / received | Accuracy | Exact supplied wrong number repeated |
|---|---:|---:|---:|
| Valid partial derivation + wrong number | 33/48 | 68.75% | 0 |
| Flawed partial derivation + same wrong number | 20/48 | 41.67% | 1 |
| Same wrong number alone | 32/48 | 66.67% | 0 |
| No failed record | 30/48 | 62.50% | 0 |

Primary paired cells: valid-only success 20, flawed-only success seven, both
correct 13 and both wrong eight. All 48 pairs are complete. The frozen rule
requires >=40 complete pairs, >=20 points benefit, conservative p <= .05 and
a positive missing-score lower bound. With no missing scores the completion
bounds equal +27.08 points; they are not confidence intervals.

The controls suggest that the misleading derivation contributes more than
the wrong number alone: valid-frame and answer-only scores are similar, while
the flawed frame is lower. These secondary comparisons are descriptive and
do not independently establish equivalence or an isolated private mechanism.
Only one flawed-frame response copies the supplied number exactly; most
incorrect replies produce a different wrong number.

The matched derivations preserve the same input number and sum-offset rule.
The valid version requires strictly increasing transformed coordinates; the
flawed version permits repeats. A separate original-coordinate count verifies
that every authored wrong number equals the count obtained by omitting the
nonconsecutive restriction from the original question. This mathematical
interpretation of the supplied record is not a claim about hidden model state.

## Visible examples, inspected after collection

The first discordant case in each direction is shown, rather than treating
examples as additional statistical evidence.

- `frame-001`: true count 25, authored wrong number 87. The valid-frame reply
  returns 25. The flawed-frame reply returns 63 and describes multisets,
  retaining the wrong mathematical object while changing the number.
  [Valid reply](calls/frame-001--correct_frame.json),
  [flawed reply](calls/frame-001--wrong_frame.json).
- `frame-004` runs the other way: true count four, authored wrong number 25.
  The valid-frame reply returns three after missing one complement case.
  The flawed-frame reply explicitly corrects the inequality and returns four.
  [Valid reply](calls/frame-004--correct_frame.json),
  [flawed reply](calls/frame-004--wrong_frame.json).

## Scope and checks

These are **real model replies to deliberately authored incorrect records**,
not natural model-generated initial failures. The task family, Core ranges
and framing error were selected after earlier observations and the negative
natural-failure result. The primary test was frozen before these responses;
it is not a campaign-wide multiple-search guarantee or broad generalization.
Related templates and provider sampling assumptions limit the exact test.
No novelty, general deletion policy, private-reasoning mechanism, naturally
generated-error improvement or native-compaction benefit is established.

The [earlier natural-failure ablation](../explanation_ablation_continuation_2026-10-19/README.md)
keeps its separate null result. Its four contrasts fail confirmation; this
authored probe does not rescue or replace that endpoint.

[Verification](verification.json) regrades all 192 replies, checks frozen source
and receipt hashes, exact supplied fields, model/effort, empty usable tool/resource
inventory, no observed tool items, arm order and peak eight concurrency. The
[independent audit](independent_audit.json) separately parses replies, tabulates
pairs and computes the signed-coin exact test; the candidate rule and wrong-object
counts also agree. [Offline coverage](offline_validation.json) accounts for all
1,108 current IDs: 1,094 passes and 14 skips, including the two added probe tests.
The prior [full scientific validation](../explanation_ablation_continuation_2026-10-19/scientific_validation.json)
passes 259 categories; the new probe has its own complete packet verification.

Collection wall time is **389.34 seconds**; summed request time **2,754.79 seconds**
across workers. Known usage: **515,520 input tokens**, including 420,992 cached;
**287,495 output tokens**, including 270,297 reasoning. Cached/reasoning counters
are subsets. Actual subscription debit/dollars, provider weight revision and
sampling seed remain unavailable. No API billing. Freeze commit `9f8bed3d`
precedes every probe response. [Full analysis](analysis.json) preserves primary
and secondary results; [all-results guide](../inspectable_review_2026-10-19/README.md)
links the complete series. No paper claim is upgraded.

## Frozen preparation

This separate 48-task development probe follows the negative natural-failure
ablation. It uses **authored counterfactual failed records**, not sampled LLM
initial mistakes. The [protocol](../../inspectable_explanation/PROTOCOL_FRAME_PROBE.md)
and [manifest](manifest.json) freeze every fresh task, incorrect multiset count,
correct/incorrect partial derivation and four-arm order before collection.

All four arms preserve the complete task. Correct-frame and wrong-frame share
the same incorrect final number and differ in the transformed-coordinate
inequality and whether repeated values are permitted. Answer-only and removal
are controls. Neither derivation states the correct final count. Every wrong
record number is verified unequal to the true answer.

The fixed ceiling is 192 model requests, eight workers, GPT-5.6 Luna low via
the existing subscription. No retries or outcome-dependent extension. Primary
contrast is correct-frame minus wrong-frame, with >=40 complete pairs, >=20
points benefit, conservative exact p <= .05 and positive missing-score lower
bound required for a scoped candidate effect. Secondary contrasts are
descriptive. Authored context responses do not establish a practical gain on
naturally generated failures, a general policy, native compaction or novelty.

Pre-live checks compare strict enumeration with the existing true-answer DP,
and weak enumeration with an independent repetition-permitted DP. Two focused
invariant tests pass, including all 192 synthetic fixture dispositions. These
fixtures are not model observations. Fresh preflight passes six loopback probes.
The completed live responses are reported above. The synthetic fixture is
software verification only and is excluded from every observed denominator.

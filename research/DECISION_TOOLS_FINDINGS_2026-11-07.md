# Complete requested source with selected supporting evidence

November 7, 2026. **The revised source tool passes 15/16 repairs versus 13/16
for the current reader, with 2.08% more reported tokens and 4.46% less agent
time. All 32 saved patches independently reproduce 37,408 case outcomes.**
The unchanged selected-cohort quality-gain gate passes. This is a candidate
practical gain requiring replication; both additional successes are TOMLKit
tasks, and the quality term's separate causal contribution is not established.

This is the follow-up to the [fine-view comparison](CONTEXT_CONTROLLER_V2_FINDINGS_2026-11-06.md),
whose full-detail requests bypassed the new optimizer. The earlier allocation
remains closed. The new comparison uses eight historical Python fixes not
previously used by this project, with two fresh trajectories per task and arm.
It is a selected development cohort, not a representative deployment sample.

## Tool change and decision objective

The [source-bundle tool](../experiments/dependency_memory/decision_tools/bundle.py)
preserves the complete requested definition when that source and its bindings
fit the byte cap. It then selects supporting callers, callees and public tests.
Full-detail requests retain this selection step; an explicit support override
and a labeled oversized-root fallback remain available.

Supporting definitions have exact signature, control/outcome outline, focused
statement and full-body views, with omitted regions explicit. These source views
come from the frozen prior implementation. The new package changes how full
requested roots and supporting views are combined. It does not claim to have
invented source slicing or dependency graphs.

The search minimizes the existing proxy:

`serialized response bytes + estimated later-read bytes + 1800 * omitted evidence`.

The evidence term weights interfaces, conditions, state changes, exceptions,
returns and assertions, with task-word and related-interface terms. Its weights
are uncalibrated: it is a proposed surrogate for repair quality, not measured
expected repair loss. An 80-state beam searches a restricted support menu; no
unrestricted or information-theoretic optimum is established. Requested-source
completeness also does not establish that the agent requested the right source.

The separate [probe planner](../experiments/dependency_memory/decision_tools/probes.py)
uses supplied hypotheses, priors, losses, deterministic probe predictions and
costs to minimize expected decision loss plus observation cost. Its finite-model
checks and authored native exposure are distinct evidence. It is **not included**
in this source-reader comparison, and no learned or calibrated codebase beliefs
are claimed.

## Comparison and information access

The [protocol](../experiments/dependency_memory/decision_tools/FRESH_PROTOCOL.md)
freezes the controller before task intake and fixes 32 native identities before
admission: eight tasks, two arms, two repetitions, one worker and 600 seconds per
identity. The task families are Jinja, attrs, Marshmallow and TOMLKit. Five tasks
require reconciling definitions; three are local. The reader arm preserves the
current reader packet. Both arms receive identical symptom prompts and retain
ordinary file reads, search, editing and public tests.

The prescribed helper read occurs after localization and before the first
production edit. Further helper use is optional. This tests the combined
interface, serialization and source-selection package; it does not isolate the
quality penalty or establish voluntary adoption. Source remains recoverable,
and ordinary within-episode provider state remains available. This is not an
irreversible-compaction experiment.

The native client, requested model alias, pinned local runtime, task archives,
source/test contracts, exclusions and accounting implementation are recorded in
the [result package](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/README.md).
The requested model is gpt-5.6-luna at low effort through the existing subscription.
Hidden provider revision, sampling seed and subscription debit are unknown.
Historical public fixes may have appeared in training; fresh means unused here.

Qualification requires passing original public tests, a failing base under the
trusted regressions, and passing upstream production repairs under those same
regressions. One unrelated Windows overflow-message case is excluded in both
arms. Two verified clock-generated Marshmallow case labels are narrowly
normalized for case-preservation and independent-replay comparisons; raw labels
and outcomes are retained. Tests requiring Python 3.14 remain explicit skips in
the pinned Python 3.12 runtime. Initial intake and configuration failures remain
in the evidence package.

Evaluation applies saved production changes alone to pristine source, preserving
the trusted test configuration. Actor-authored tests cannot weaken that grade.
Every failure consumes its recorded resources. Reported input plus output tokens,
uncached input plus output, source bytes, helper seconds and total agent time are
different measurements; none is a measured dollar charge.

## Results and verification

All 32 native identities complete with reported usage, intact helpers and passing
preflight boundaries. No native identity is repeated, replaced or timed out.
The [final analysis](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/final_summary.json),
[artifact audit](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/artifact_audit.json)
and [independent replay](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/replay_unconfined/summary.json)
support the [completed gate record](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/final_gate.json).

| Measurement | Current reader | Revised bundle | Bundle change |
|---|---:|---:|---:|
| Passing trusted repair suites | 13/16 | 15/16 | +2; +12.5 percentage points |
| Reported input plus output tokens | 6,938,153 | 7,082,122 | +2.08% |
| Uncached input plus output tokens | 572,713 | 544,138 | -4.99% |
| Total agent seconds | 2,804.32 | 2,679.22 | -4.46% |
| Helper response bytes, including maps | 248,007 | 231,058 | -6.83% |

The primary total-token efficiency path does not pass. The quality path does:
two additional successful repairs, token/time ratios within 1.10, and no
reader-2/2 to bundle-0/2 reversal. The median task token ratio is 0.8891 and the
median task time ratio is 0.9546; these do not replace the pooled primary totals.

| Task | Reader passes | Bundle passes | Bundle/reader tokens | Bundle/reader time |
|---|---:|---:|---:|---:|
| Jinja async overlay inheritance | 2/2 | 2/2 | 0.722 | 0.962 |
| Jinja missing singleton copy/pickle | 2/2 | 2/2 | 0.880 | 0.839 |
| attrs ClassVar forward reference | 2/2 | 2/2 | 0.779 | 1.018 |
| attrs nested validator state | 2/2 | 2/2 | 0.898 | 1.052 |
| Marshmallow empty Pluck key | 2/2 | 2/2 | 0.841 | 0.846 |
| Marshmallow nested partial alias | 2/2 | 2/2 | 1.298 | 1.119 |
| TOMLKit out-of-order rendering | 1/2 | 2/2 | 1.230 | 0.947 |
| TOMLKit sibling preservation | 0/2 | 1/2 | 1.054 | 0.900 |

The additional successes occur in the second repetition of the two TOMLKit
tasks. One failed reader attempt leaves no patch; the other three failed
native attempts retain patches that pass 1,203 public cases but miss all 12
trusted sibling-preservation variants. All failures remain in the totals.

The first offline replay was mistakenly launched inside the parent workspace
sandbox: its first grade timed out without case outcomes, and its second grade
was interrupted after inspection. These are retained separately. The same
unchanged grader and all 32 saved patches then reproduce every individual
outcome outside that sandbox, matching original grading. The
[environment correction](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/verification/REPLAY_ENVIRONMENT.md)
records both attempts; it changes no native result or accounting threshold.

The gate requires complete accounting, access/helper integrity and independent
grade reproduction, plus either at least 15% fewer reported tokens without lower
task-level passing counts, or at least two additional passing repairs out of 16.
Both paths limit total time increases to 10%; the quality path also limits token
increases to 10% and prohibits reader 2/2 to bundle 0/2 reversals. These are
selected-cohort development thresholds, not population-level statistical proof.

## What the source traces establish

The [mechanism report](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/mechanism/final.json)
shows one helper read per episode. All 16 bundle reads execute the optimizer;
none uses an oversized-root fallback or disables support. Literal captured
source covers every requested definition in 16/16 bundle reads and 15/16 reader
reads. The partial reader case still succeeds. Every one of the 32 captured
reads passes source/hash/range/budget checks, with no capture gap.

The bundle selects 50 supporting symbols and includes existing public-test
source on 10 reads. Across requested and supporting views it selects 66 full
views and three outlines; no signature-only or focused view is selected.
The result therefore does not demonstrate a benefit specific to the finest
source views. No episode exercises repeated adaptive reading or prior-range
reuse, and source completeness does not imply relevance or understanding.

Captured command output also differs before the helper read. Those earlier
differences cannot be caused by the later packet. Captured bytes are not
model-retained context or provider tokens. Together with only two repetitions,
the selected task population and gains concentrated in one library, this
prevents a confident mechanism or broad deployment claim. The appropriate next
efficacy test is a separately frozen transfer cohort with this implementation
unchanged, rather than tuning against these now-observed tasks.

This is the first native comparison to pass the development gate after several
tool iterations. Earlier negative studies remain part of the record. Selecting
and stopping on a favorable development result can overstate reliability; no
multiplicity-adjusted confirmatory conclusion is claimed. The reported resource
ratios cover this frozen 32-run allocation, not the cost of the entire research
program. Independent replication is the next test of practical transfer.

## Separate ongoing tool development

The [regression-witness prototype](../experiments/dependency_memory/repair_witness/README.md)
compares identical proposed tests against original and current production source.
Its motivation includes observed repairs that pass actor-written tests while
missing trusted sibling-preservation regressions. A before/after witness can
show that a test distinguishes two source versions; it cannot establish full
contract coverage or general repair correctness. Its retrospective replay is
separately specified and does not alter this native allocation or its scores.

That [retrospective diagnostic](../experiments/dependency_memory/results/repair_witness_development_2026-11-07/README.md)
now includes every saved identity: 24 failure-to-pass witnesses, three test sets
that also pass on original source, four inconclusive comparisons with changing
clock-generated case labels, and one missing test set. One incomplete repair
has a witness, while one correct repair has a non-detecting test set. Exact
source/case reconciliation verifies 8,558 case outcomes. This supports using the
tool to inspect proposed regression evidence, with no claim of native utility,
complete coverage or a replacement correctness oracle.

The [validation record](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/VALIDATION.md)
retains initial environment/import failures and their bounded continuations.
All 1,355 current offline test IDs are reconciled: 1,341 pass and 14 skip, with
no completed test repeated. The completed native analysis is also checked by a
read-only verifier integrated into the repository's scientific validation.

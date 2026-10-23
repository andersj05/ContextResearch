# Current research status

October 23 active goal: continue testing toward an actually useful improvement.
The [source-context calibration](../experiments/dependency_memory/results/dependency_slice_v2_2026-10-23/README.md)
received all **32 replies**: full and slice each repair **12/16** projects.
Slice uses **20.1% fewer total tokens** and 24.7% fewer uncached-input-plus-output
tokens, but three full-only successes exceed the frozen limit of two. The
calibration gate **fails**; all 256 reserved requests remain unperformed.
Independent replay confirms every grade. A separate
[posthoc recovery probe](../experiments/dependency_memory/results/verified_context_2026-10-23/README.md)
repairs all eight public failures in nine new calls; both policies finish 16/16
with a 20.37% total-token reduction including all 32 prefix calls. The fresh
[repository-function test](../experiments/dependency_memory/results/repository_context_2026-10-23/README.md)
finishes 67/67 replies: both policies 32/32, 12.99% fewer total tokens and 20.11%
fewer uncached-input-plus-output tokens. Its frozen 15% aggregate-token gate
**fails**. All 67 patches independently replay. An offline literal-constant
refinement removes 7,906 additional source bytes on the same benchmark, with
zero new model calls. The next practical question is whether independent
repairs can share one request, separating batching from source selection.
The goal remains active; prior gates and unperformed allocations stay closed.

October 19: the [fresh natural-derivation test](../experiments/dependency_memory/results/natural_derivation_continuation_2026-10-19/README.md)
closes at 1,700 admissions, 1,699 replies and one preserved timeout after a
documented continuation of never-admitted work. Genuine local errors score
edit 6/12 versus keep 2/12, paired p=0.125; answer-only is 6/12 and removal 9/12.
The original 14-match primary includes two pre-repair documented false positives;
both cohorts are below the 40-pair gate. **Replication is not confirmed.**
Across 306 natural mistakes, keep is 140/306, answer-only 147/306 and removal
153/305 with one unknown; all descriptive p>=0.322. Every receipt verifies.
Offline coverage is 1,105 passes/14 skips across 1,119 IDs; 259 scientific
categories pass. The paper's practical-benefit boundary remains unchanged.

The prior [48-task authored-derivation probe](../experiments/dependency_memory/results/frame_probe_2026-10-19/README.md)
finds valid-frame 33/48 versus flawed-frame 20/48 with the same wrong number:
+27.08 points, paired p=0.0191573, meeting its frozen candidate criterion.
All 192 replies verify. This is a targeted authored-context result, not natural
model failures or a practical compaction gain. The separate [240-task natural-failure study](../experiments/dependency_memory/results/explanation_ablation_continuation_2026-10-19/README.md)
fails all four confirmation criteria: 636 admissions, 629 replies and seven
preserved unknowns after a disclosed administrative continuation. Both
allocations are closed. [All results and export](../experiments/dependency_memory/results/inspectable_review_2026-10-19/README.md)
retain every prior phase and the new null result. Offline coverage is 1,094
passes plus 14 skips across 1,108 IDs; 259 scientific checks pass. C75 and the
paper's practical-benefit boundary remain unchanged.

October 16: the [six-repeat math follow-up](../experiments/dependency_memory/results/inspectable_math_repeats_2026-10-16/README.md)
completed **204 new GPT-5.6 Luna low responses** on 17 original failures.
Modular counting ties at **40/84 per condition**, so the original aggregate
removal advantage does not repeat. Rotational colorings favor keeping
**17/18 versus 12/18**, but involve only three original tasks. The multiset-error
example repeats consistently: keep 0/6 versus remove 6/6. All 204 new grades
and model metadata pass independent checks, with no unknowns or invalids.

The exact original failures were held fixed across six fresh paired repairs;
no initial answers were regenerated. Both conditions keep all task facts.
This exploratory follow-up was selected after the parent contrast, and repeated
samples are not independent new tasks. No pooled independent-pair p-value,
new-task generalization or native-compaction benefit is claimed. The
[dashboard](../experiments/dependency_memory/inspectable_repair/README.md) shows
family and original-task summaries, repeat rounds and all 102 paired replays.
The complete offline suite passes: **1,085 passes and 14 skips** across 1,099
unique tests, with no failures or errors. Scientific validation passes 259
categories; browser checks and the 48-source paper preview also pass. The
44 focused pre-live checks passed after documented sandbox-only rechecks.

The [parent 120-task batch](../experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/README.md)
remains separate: 65/120 correct initials, keep 17/55 versus remove 20/55,
with no clear overall advantage (exact paired p=0.663624). Its
[post hoc case breakdown](../research/MATH_REPAIR_BREAKDOWN_2026-10-16.md)
provided the repeat-study motivation. Earlier
[math](../experiments/dependency_memory/results/inspectable_math_v1_continuation_2026-10-16/README.md)
and [simple](../experiments/dependency_memory/results/inspectable_luna56_low_2026-10-16/README.md)
pilots also remain separate.

October 13 patch result: the [fixed v11 exploratory cohort](../experiments/dependency_memory/results/rollback_patch_v11_2026-10-13/README.md)
completed 256 projects and 417 admissions: 408 known responses, nine unknowns.
Twenty-eight substantive failed patches yield K0=27/27 known (+1 missing),
R0=27/27 (+1 missing), KL=28/28 and RL=27/28. There is no observed terminal-success
advantage from deletion and a strong repair ceiling; ties do not establish equivalence.
All task facts survive, and deletion is crossed separately with categorical
lesson presence. Independent arithmetic and all-response Docker replay pass.

The one observed failed repair reintroduced a refund bug already fixed by its
initial patch. A separate offline checkpoint comparison verifies 158 newly
correct component instances on the saved tests inside the failed patches, of 224 total. This
illustrates useful partial implementation while specifications stay available;
posthoc regressions do not establish a causal mechanism. An internal quota-read
RPC interrupted the original phase. A frozen
amendment completed only unsent work, preserved every unknown and receipt, and
keeps the inherited isolated-content interpretation gate failed. V9/v10 main
gates remain closed; v11 is explicitly exploratory, not confirmation. The
full repository validator passes 259 categories; core test coverage accounts
for 1,038 passes and fourteen optional skips across 1,052 IDs.

October 13 engineering checkpoint: [v8](../experiments/dependency_memory/results/rollback_parallel_v8_2026-10-13/README.md)
verifies sixteen live workers and continuations beginning before unrelated
prefixes finish. The fixed 64-call speed probe has 26.36% less pooled batch time
at sixteen workers than eight; this is local descriptive timing. The separate
24-task pipeline completes in 287.14 seconds with 135 known calls and one
preserved unknown; nineteen eligible pairs yield K=11/19 and R=8/19. Frozen-source
audits pass. This improves execution, not the scientific intervention or an
established rollback benefit. Full testing covers all 902 IDs: 893 passes,
nine optional Docker skips; 259 scientific checks pass.

October 12 local / October 13 UTC: the [matched-checkpoint v7 pilot](../experiments/dependency_memory/results/rollback_checkpoint_v7_2026-10-12/LIVE_PILOT.md)
finishes 24 ledgers, yielding 16 naturally failed prefixes for comparison.
K solves 10/16 and R 8/16; R-minus-K is -12.5 percentage points, with a wide
descriptive bootstrap interval [-37.5,+12.5]. All 130 calls are known, peak
concurrency is eight, and frozen-source replay and independent grading pass.
The controller preserves earlier public facts, correcting v6's source-loss
boundary. However, 15/16 shared lessons repeat the failed balance vector, so
this tests raw-record retention conditional on a lesson. Neither a rollback
benefit nor equivalence is established; private reasoning is not manipulated.

The [October 13 information audit](../research/ROLLBACK_INFORMATION_BOUNDARY_2026-10-13.md)
confirms all sixteen actual request pairs preserve the source packets and differ
only in the failed record. Both arms already retain the accepted artifact.
Post hoc immediate repair is K=13/16 and R=10/16; eventual same-stage repair is
14/16 in each. The shared failure uses the sole spare action, so delayed repair
can prevent final completion. These descriptions do not replace the frozen
endpoint or identify the internal cause of errors.

The October 9-10 UTC [fixed v6 comparison](../experiments/dependency_memory/results/rollback_challenge_v6_four_actions_confirmation_2026-10-09/LIVE_RUN.md)
has finished and replay passes. The harder ledger questions retain headroom:
K solves 122/254 known tasks (48.03%); R solves 64/258 (24.81%). All 520 episodes
have final dispositions, with 2,496 known calls and eight unknowns. Among 252
complete pairs, 87 favor K and 29 favor R. The prespecified conservative exact
paired test gives p=2.4820775e-7. Across every completion of missing scores,
R's deficit is 21.54-24.62 percentage points in this cohort; these bounds are
not population confidence intervals. The whole rollback policy performs worse
on this authored ledger family. It also uses 8.95% fewer input tokens on the
same complete-pair tasks; that resource result is descriptive.

The source, 260-task cohort and missing-outcome analysis froze before any live
v6 R observation, after independent K=9/16 and F=12/16 validation. Earlier failed
calibrations remain recorded. No interim effects, sample extension, task
replacement or unknown retry was used. Clearing raw history also removes
earlier packets; this is a whole-policy result, not an isolated causal diagnosis
of which retained or removed facts produced the difference.

The user's standing authorization covers thousands of Luna requests without
per-run reconfirmation. This campaign closes with 3,698 admissions, including
nine unknowns across all phases, within the assistant's 8,000-call ceiling.
The source has 42 focused tests, 259 scientific check categories and 792
full-suite passes with nine optional Docker skips; every live confirmation
response and outcome has been replayed. Model revision and actual subscription
charges remain unavailable. No broader rollback benefit is established.

October 9 v5 continuation has finished all 768 job dispositions under the
[user-requested amendment](../experiments/dependency_memory/rollback_development_v5_continuation/PROTOCOL.md).
Unknown calls stop only their trajectories; unrelated experiments finish.
Original evidence stays sealed, completed calls are reused locally, and healthy
interrupted trajectories restore verified receipts before their next unsent calls.
All 754 distinct repository tests have passing results after two exact Windows
file-replacement rechecks, including ten continuation and nine Docker tests.
Refreshed client checks match the pinned client; earlier admissions count in the cap.
The cumulative ledger has 2,124 metered completions and four retained unknowns,
with no global stop or repeated identity. Policy/memory/mechanism have 46/48/3
complete R/K pairs, each with a zero mean quality difference; controls show a
strong ceiling. [Live replay/regrading passes](../research/ROLLBACK_STAGED_CONTINUATION_2026-10-09.md)
for every call and disposition. On complete pairs R input tokens change by
-34.62% mechanism, +5.17% policy and +4.22% memory; no quality gain is measured.
This supersedes the original v5 no-continuation decision below while preserving
its unknown response and original evidence.

The [original October 8 v5 phase](../experiments/dependency_memory/results/rollback_development_v5_2026-10-08/LIVE_RUN.md)
remains immutable: 235 completions, one unknown and no complete pairs at that
phase boundary. The authorized continuation supersedes its global stop while
preserving all original evidence and reservations. Its task/reference/client
gates and scripted fixtures remain separate from cumulative model observations.

October 8 subscription checkpoint: [the completed 32-task mathematical study](../research/ROLLBACK_MATH_FOLLOWUP_2026-10-08.md)
has 27 recovery pairs, with R=47/54 versus K=46/54: +1.85 pp and a descriptive
interval [-7.41,+11.11] pp. Four tasks favor R, three favor K and twenty tie;
no reliable quality advantage or equivalence is established. R uses 5.39% fewer
recorded terminal input tokens on those pairs. All 345 generations are known;
historical-source archive replay/regrading, 718 repository tests and two separate
replay-boundary tests, full scientific validation, catalog check and paper
assembly pass.

[Earlier engineering runs](../research/ROLLBACK_SUBSCRIPTION_2026-10-08.md) yield
only one math pair and no coding pairs. The [64-task v3 study](../research/ROLLBACK_HARDER_DEVELOPMENT_2026-10-08.md)
remains closed after an unknown protocol failure: five complete math pairs,
six coding successes and 51 unstarted tasks leave its full-cohort effect
unidentified. Its unknown reservation is preserved separately. C75, draft v0.42
and the unperformed benchmark proposal are unchanged.

October 8 implementation checkpoint: [rollback E0](../research/ROLLBACK_E0_IMPLEMENTATION_2026-10-08.md)
is implemented and passes 66 package tests, including nine actual isolated Docker
checks, plus five archive evidence probes. The saved bundle binds 12 math tasks
and eight unsent calibration requests. This supersedes the controller-implementation
item below: next prepare the real coding cohort and audit live transport/accounting
before a separate launch allocation. Zero model calls or measured rollback benefit;
C75 and draft v0.42 remain unchanged. All 663 repository tests pass with no skips.

Design handoff updated: October 8, 2026. Scientific checkpoint: October 2, 2026,
`bb71f37`, claim C75, living draft v0.42. The [closeout](END_OF_DAY_2026-10-02.md)
records the final scientific checks. The October 7 user request resumes research
and design for a [Luna rollback pilot](../research/ROLLBACK_PILOT_DESIGN_2026-10-07.md).
The [October 8 review handoff](ROLLBACK_REVIEW_HANDOFF_2026-10-08.md) specifies
the pilot, later confirmation/policy studies, task rules, controller and analysis.
No model calls or new scientific results are added; historical allocations remain closed.

## Objective

Understand repeated irreversible memory limits with gradually revealed dependencies,
then test whether inexpensive retention checks help executable workflows. A scoped
structural result or a reproducible practical improvement would be the candidate
contribution. Generic coding, feedback, dependency graphs and recovery are established
methods; novelty requires comparison with prior work.

## Established in this repository

| Track | Current result | Read next |
|---|---|---|
| Finite calibration | Exact four-bit two-bit-parent/one-bit-child error is 9/32; three parent bits attain the child-optimal 1/4 | [Exact-chain summary](../experiments/summaries/mathematical-checks.md#exact-chain) |
| Asymptotic theory | C67 characterizes the uniform-source rate curve; at rate two the limit lies in (0.2618989799, 0.2618989801). C73 supplies formal deterministic polynomial convergence | [Curve](../experiments/summaries/mathematical-checks.md#full-rate-curve), [construction and limits](../experiments/summaries/mathematical-checks.md#greedy-code) |
| Finite constructions | C75 bounds error by 27.047565% at 12,288 blocks, with exactly 2k parent bits and one child bit before J. The small improvement uses 94,754 public bytes including planning weights; local encodes take 11-19 seconds | [C75 summary](../experiments/summaries/mathematical-checks.md#priced-code) |
| Model studies | Constructed studies expose retention and final-decision failures; direct records and indexed recovery are strong controls. Interrupted studies retain permanent gaps | [Model study summaries](../experiments/summaries/model-studies.md) |
| Scope controls | Static/authored common-codec controls answer 24/24 imposed queries; the source-only model study's primary criterion is unassessable | [Static analysis](../experiments/summaries/offline-diagnostics.md#scope-static), [model study](../experiments/summaries/model-studies.md#scope-inference) |
| Natural workflow intake | One inspected development task, E0001, contains six command runs at two checkpoints. Direct receipts fit both caps and its actual query needs B alone | [Intake](../experiments/summaries/offline-diagnostics.md#workflow-intake), [timing audit](../experiments/summaries/offline-diagnostics.md#workflow-method) |

The full [catalog](../experiments/INDEX.md) includes earlier witnesses, failed starts,
negative controls, post-hoc analyses and prepared studies. It groups related launch
phases without erasing failed or never-dispatched identities.

## Not yet established

- Practical quality, token or total-cost improvement over deployed/native compaction.
- A prospective natural-workflow evaluation; the old twelve private held-out episodes remain uncollected.
- Useful finite convergence near C67 within practical runtime/public-storage limits,
  exact finite joint-code optima, or general biased-source/adaptive-query extensions.
- External proof correctness/priority certification or proprietary provider internals.

## Next bounded tasks

The v5-v11 allocations are closed, including unperformed gated main studies.
V11 completed its fixed exploratory cohort without task replacement or extension;
its repair ceiling and inherited interruption remain limitations. A comparison
that preserves verified partial fixes while varying richer lesson content would
require a separate frozen protocol. Compact-state and LiveCodeBench evaluations
also remain unperformed. No new allocation is opened by these proposals.

The user's October 13 authorization covers thousands of Luna subscription calls
and higher concurrency without per-run reconfirmation. Each actual allocation
still freezes its own calls, workers and access contract. The separate v8
allocation validates execution efficiency and retains v7's scientific limits.

Other unperformed research options remain, without restarting closed launches:

1. Obtain external correctness and prior-art review of the completion lemma, curve
   proof and constructive convergence argument.
2. If finite coding resumes, freeze a separate full-population six-block design
   protocol and runtime/storage envelope; preserve all starts and C69/C74 controls.
3. If empirical work resumes, use a new program/workflow cohort with equally
   informed static, direct, cached and indexed controls. Do not repeat the closed
   inspected-classifier allocation or tune caps/cohorts to manufacture a win.
4. Continue chronological actual-workflow intake only under the frozen method and
   declared actor access. Screen B-only sufficiency and cap feasibility; preserve
   easy tasks. Variable-command capture, review and provider/budget contracts remain gates.

For detailed dated proposals, see the [archived next tasks](history/STATUS_2026-10-02.md#next-bounded-tasks)
and [decision record](DECISIONS.md).

## Verification and handoff

The October 2 checkpoint records **597 offline tests passing**, repository validation
PASS (75 claims, 55 bibliography entries, 171 PDF hashes, 195 immutable imports),
and a paper build with 48 cited sources. Those are dated scientific checks; they
are not a claim that the full suite ran during every subsequent documentation edit.
Use the [saved closeout record](../experiments/dependency_memory/results/closeout_2026-10-02.json).

The October 7 organization adds a checked registry, categorized summaries, shorter
entry points and [placement rules](REPOSITORY_STRUCTURE.md). Code, frozen contracts,
result bytes, imported sources and scientific claims retain their existing paths.

## Working locations

[Research map](RESEARCH_MAP.md) · [Experiment catalog](../experiments/INDEX.md) ·
[Claim register](../paper/claims.csv) · [Manuscript](../paper/manuscript.md) ·
[Research notes](../research/README.md) · [Workflow](RESEARCH_WORKFLOW.md)

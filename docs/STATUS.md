# Current research status

November 26, 2026. Across 46 usable first proposals, final patches passed every held-out input on 37 with failure totals, 40 with change counts and 37 with concrete newly broken inputs. Only three proposals exposed a new failure. They shared one tabulate behavior. On those three proposals the respective scores were 0, 0 and 0. All 35 proposals passing the public panel and remembered input also passed their withheld cases before a second editor. [One-page report](../output/pdf/which-inputs-broke-2026-11-26.pdf) · [Evidence and cost](../experiments/dependency_memory/results/guard_feedback_2026-11-26/REPORT.md)

November 26, 2026. One test chosen from earlier editor failures caught 32 of 33 later review patches with wider failures, or four of five distinct implementations absent from training. Showing the observed mismatch to fresh editors fixed six of seven selected examples versus one with a failure notice. Full passes were two versus zero, both on List Ops. One Click edit fixed 48 inputs and broke 48 others. [One-page agent design report](../output/pdf/agent-check-selection-2026-11-26.pdf) · [Evidence, time and limits](../experiments/dependency_memory/results/retry_scale_2026-11-26/REPORT.md)

November 26, 2026. An actual correct patch exposed a faulty retry decision. On strings and graph orders, literal output equality sent two valid patches back and consumed 56.95 summed editor-seconds. A property check retained both and caught both genuine bugs. Across the earlier 16 fresh editors the proposed branch screen flagged zero natural edits. [One-page agent design brief](../output/pdf/agent-retry-decisions-2026-11-26.pdf) · [Study, costs and executable controls](../experiments/dependency_memory/results/repair_feasibility_2026-11-26/REPORT.md)

November 26, 2026. On three unused reviews where every editor submitted, ordinary and reviewed-function search each passed 4 of 6 final patches. Search from a failing example passed 3 of 6. Two ordinary sessions on a fourth review stopped before submission. One trace-guided timestamp patch passed 19 upstream tests but failed in milliseconds mode because normalization erased the Boolean distinction before its new check. [One-page results and timing](../output/pdf/review-search-2026-11-26.pdf) · [Study and repair-site proof](../experiments/dependency_memory/results/review_search_2026-11-26/REPORT.md)

November 26, 2026. Two ordinary file opens covered every next edited path on 47 of 69 scored reviews from two disjoint periods. Even a perfect reordering of the incumbent diff could cover only four more. Ten missed changes reached outside the diff and eight needed more slots. Fourteen of 15 outside path occurrences already existed, and only two appeared by basename in the locked review comments. [What has helped coding agents so far](../paper/findings-draft.md#what-is-worth-doing-for-coding-agents) · [Two-period experiment and exact limits](../experiments/dependency_memory/results/review_paths_2026-11-26/REPORT.md)

November 25, 2026. A failing example helped more when we executed it on a proposed patch. It flagged 32 of the 33 public-passing first edits on Click and SymPy. On one fixed SymPy candidate, four of four new editors given the actual wrong output passed the review checks and 48 historical inputs, compared with zero of four given only the expected output. All four still missed wider cases. Neither arm passed on Click, where restoring the previous Git method passed all 144 grading inputs. [One-page research brief](../output/pdf/patch-handoff-research-brief.pdf) · [Results and limits](../experiments/dependency_memory/results/review_examples_2026-11-25/REPORT.md)

November 24, 2026. On one SymPy handoff the old test passed zero of 12 patches whose editor saw the reviewer's final decision and five of six whose editor lacked it. The revised test passed all 12 and zero of six on the same code. On Click, decision-only, full-thread and withheld-message editors passed the public grade on six, five and two of six submissions. In a separate 38-PR screen only one new exception assertion matched diagnostic wording. Both reasonable wording substitutions failed its two cases. [Transfer results and limits](../experiments/dependency_memory/results/review_transfer_2026-11-24/REPORT.md)

November 24, 2026. Eight fresh editors given the settled NetworkX review decision passed the behavioral patch grade, compared with three of eight given the full thread and zero of eight with the final message withheld. The decision handoff used 33.8% fewer total editor tokens than the full thread. No fresh patch passed all 39 upstream cases. The later suite required an exception class and wording absent from the review. [Experiment and follow-up](../experiments/dependency_memory/results/review_editors_2026-11-24/REPORT.md)

November 24, 2026. Added checks written from seven issue reports caught
neither failing historical revision among twelve tested. Both failures
passed the same 34 old tests as accepted code. On the full NetworkX PR,
a reviewer exposed a regression outside the final changed module. A later
decision reversed the expected behavior of a graph view. Applying the
dated replacement check at final review classified all eight intermediate
modules correctly in a retrospective replay. A screen of 12 unused PRs
found no second explicit reversal. [Results and limits](../experiments/dependency_memory/results/issue_checks_2026-11-24/REPORT.md)

November 24, 2026. On nine fresh issues, tracing and ordinary search each passed zero independent repair grades. Fifteen of eighteen editor episodes lost a usable reply or token record. Both submitted source changes made the public example pass while missing a behavior checked upstream. One additional assertion per example rejected the saved patch and passed the accepted code in a post-grade replay. [Paired results and limitations](../experiments/dependency_memory/results/trace_repair_2026-11-24/REPORT.md)

November 24, 2026. Only three of ten corrected repair issues had a passing
submission across the first patch and three editors. Ordinary review fixed
one issue and broke another. Comparing the existing suite's failure counts
preserved the working Rich patch at the same model-token cost as ordinary
review, with two extra local rechecks. On two other revisions of that
same issue, all executed public tests passed while the issue-specific check
failed. [Results and limits](../experiments/dependency_memory/results/patch_selection_2026-11-24/REPORT.md)

November 24, 2026. A skipped pathspec regression hid separate backend
outcomes. The unmodified upstream test failed all 16 comparisons on the
base and passed all 16 on the upstream fix and each of three agent patches
with both optional backends installed. The other 39 green candidate grades
in a 56-grade audit covered every original failure. The two-bit dictionary
missed its traffic gate. [Evidence and recorder](../experiments/dependency_memory/results/two_bit_handoff_2026-11-24/REPORT.md)
and [two-bit scope theorem](../research/TWO_BIT_TEST_HANDOFFS_2026-11-24.md).

November 23, 2026. With at most one of 1,000 verdicts changed, the
minimum first-cut memory for any protected subset is 10 bits if the
reference arrives before a one-bit update and 1,000 if it arrives after.
The [rank theorem](../research/TWO_CUT_TEST_PARITIES_2026-11-23.md) also
characterizes decisions that cannot survive the final bit at any parent width.

November 23, 2026. Codebase draft 0.6 proves that locating one arbitrarily
changed test group from a late reference requires enough information to recover
every changed verdict. On TOMLKit the exact widths under four explicit change
models were 4, 178, 881 and 1,215 bits. The group promise covered nine more
pairs in the original 132 and zero more in a separate round of 48. A humanize
family split on two of 51 cases. [Proof](../research/LATE_REFERENCE_TEST_SCOPE_2026-11-23.md)
and [archive evidence](../experiments/dependency_memory/results/scope_handoff_2026-11-23/REPORT.md).

November 23, 2026. Across ten correctly linked repair issues, ordinary review
passed 2/10 next patches and both placements of a reader check passed 1/10.
On one Rich conflict, asking the editor to compare what each test expected
preserved the correct patch in 8/8 fresh submissions versus 1/8 under ordinary
review. Both instructions failed on the second conflict. The original
intake, correction and independent link audit remain separate.
[One-page handout](../output/pdf/repair-handoff-pilot.pdf) and [results](../experiments/dependency_memory/results/repair_check_pilot_2026-11-23/REPORT.md).

November 23, 2026. On one issue, two archived TOMLKit patches stopped the
reported crash but lost an untouched setting. A public check for that
setting distinguished the one passing patch from all three failing patches.
The proposed next study separates discovering such a check from handing it
to a second editor. Its endpoint is the next independently graded patch.
[Feasibility evidence and proposed comparison](../research/REPAIR_HANDOFF_DIRECTION_2026-11-23.md).

November 18, 2026. Two test-ID fields can completely describe any run with
at most two failures and still identify two true failures on every overflow.
The counting bound is sharp for every issue dictionary studied. Across three
archived cohorts an ordinary prefix kept the same failing IDs. Encoding
completeness in the field order added 1,329, zero and 223 certified verdicts
over the strongest prefix decoder at the same width. Allowing any two failing IDs costs at most one bit over
the minimum code that discards all overflow detail. Nine of the 24 issue
dictionaries needed zero extra bits and fifteen needed one. The reference-mask
extension added zero complete recoveries on its separate 25-patch transfer.
[Proof](../research/PAIRED_RECEIPT_LIMITS_2026-11-18.md) and [transfer comparisons](../experiments/dependency_memory/results/paired_receipts_2026-11-18/TRANSFER.md).

November 18, 2026. [Codebase draft 0.5](../research/CODEBASE_MODEL.md)
records the frozen command-handoff comparison. Across 126 paired blocks on
three held-out upstreams, all arms answered 648/648 scoped requests correctly.
The plain log took 52.934 seconds, the selective rule 54.715 and direct
execution 55.811. Direct execution won on toolz. The selective rule failed
its practical threshold. [Offline study](../experiments/dependency_memory/results/handoff_reuse_2026-11-18/REPORT.md)

In the separate online pilot all 72 decisions matched deterministic lookup.
The plain log supported 18 reuses in 36 decisions and the selective rule
nine. One cut reproduces both scripted cuts. The next research question
is whether finding an executable counterexample from an original issue
changes an independently graded repair. [Online study](../experiments/dependency_memory/results/handoff_model_2026-11-18/REPORT.md)

November 14 mathematical development: [codebase model draft 0.4](../research/CODEBASE_MODEL_DRAFT_0_4_2026-11-14.md)
now centers an exact result connecting incomplete evidence to reliable recovery
and task cost. Under a supplied all-required checklist, independent detectable
erasures and fixed-price complete recovery, the optimum is
`min(F, b + G + (1-P)F)`; cheap probing wins exactly when `b + G < PF`.
The probe order is established sequential-testing theory, explicitly attributed
in the [expanded source review](../sources/CODEBASE_RECOVERY_SOURCES_2026-11-14.md).
C83 and living draft v0.50 record this elementary specialization and its limits.

The [new finite package](../experiments/dependency_memory/codebase_recovery_model/README.md)
passes 12 focused tests. Exact arithmetic compares 9,324 cost configurations,
97,434 permutation costs and 336 full-world decision problems. Controls retain
correlated failures, false evidence and a changed recovery interface.
[Integration validation](../experiments/dependency_memory/results/codebase_recovery_model_2026-11-14/VALIDATION.md)
records 1,438 passed tests, 43 skips and one unresolved historical-runtime
failure after scoped rechecks. The full scientific validator passes 270
categories, and the paper builds with 58 cited sources. These are authored
mathematical checks, not calibrated extraction,
agent trials or demonstrated savings. The next gate is one source profile with
literal evidence, detectable failure and measured recovery/search alternatives.

The [0.3 snapshot](../research/CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md), its finite
relation/query core and C82 remain intact. [Foundation v0.1](../research/CODEBASE_EVIDENCE_MODEL_2026-11-13.md)
and C81 retain their original proof status. The earlier stopped empirical checkpoint is
C80; the completed pilot below adds fully accounted observations without
establishing a practical selector or native-compaction gain.

The [working agent-tool list](AGENT_TOOLS.md) now separates eight implemented
capabilities from their delivery and evidence: three MCP interfaces and five
additional CLI capabilities. [Local setup](AGENT_TOOLS_SETUP.md) is ordinary
development integration; experiments use separately qualified profiles. The
November 8 [HTML findings report](coding-tools-findings-2026-11-08.html) preserves
the earlier practical-gain assessment. No gain over an ordinary coding workflow is established.

November 16: the [completed 64-run MCP pilot](../research/MCP_POLICY_TRANSFER_FINDINGS_2026-11-16.md)
passes its common validity gate but fails the joint primary and selector-use
continuation gates. Native and reader pass 12/16 repairs, cost 13/16 and bundle
14/16. Bundle uses 6.508% more reported tokens and 6.774% more native time than
native; both gains over native occur on one task in one repository. The separate
reader quality and cost efficiency contrasts do not rescue the joint decision.
Only one of 48 helper-enabled identities calls the helper; bundle use is 0/16.
Do not expand this selector on this evidence. At most propose one bounded
interface/adoption follow-up; no new allocation is launched.

All 64 runs have known usage, trusted grades and matching independent replays
of 49,200 named case outcomes, with no timeouts. The
[closeout audit](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/closeout-audit.json)
reproduces the frozen analysis and verifies 13,499 bindings and 64 distinct native
session IDs. The approved Boltons exclusions affect public actor commands only;
full trusted suites remain. The separately authorized second smoke passes,
while the original failed smoke and unknown usage remain retained. The
[report](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/REPORT.md)
separates efficacy costs, smoke, controls and grading. This selected pilot does
not validate draft 0.4 or identify repository-size scaling.

November 8 UTC: the
[optional-tool transfer allocation](../experiments/dependency_memory/native_tool_transfer/PROTOCOL.md)
stops after 25 of 64 admissions under its frozen accounting rule. The 25th
repair reaches the 600-second limit without terminal usage and its saved patch
fails two trusted tests. There are 24 known completions, 23 passing patches,
two failing patches and 39 unperformed identities. All 19 helper-enabled
admissions have zero recorded helper calls. The
[closure and scoped audit](../experiments/dependency_memory/results/native_tool_transfer_2026-11-08/STOP_AND_VERIFICATION.md)
preserve every identity, all 227 original bindings and the missing usage.
Independent replays reconcile all 25 patches and 52,686 named case outcomes,
including both failed repairs. One pytest cache-cleanup error remains retained:
its 536 case outcomes matched, and the sole declared unchanged recheck passed.
The [bounded replay continuation](../experiments/dependency_memory/results/native_tool_transfer_2026-11-08/REPLAY_CONTINUATION.md)
retains both executions. No complete-cost or optimizer
gain is established. C80 and living draft v0.47 record this stopped result.
Do not resume or replace the stopped model allocation. Full post-stop scientific
validation and paper assembly pass. All 1,428 offline IDs are accounted for:
1,392 pass and 36 skip; discovery/import environment errors remain retained.

The fifth export previously stopped on generated mypy cache binaries; a
[reviewed export continuation](../experiments/dependency_memory/results/native_tool_transfer_2026-11-08/artifact_recovery/AMENDMENT.md)
preserves its original source/accounting and completes its first trusted grade
without a model retry. That export correction does not repair the later missing
usage. Before admission, full scientific
validation passed and all 1,388 offline test IDs were reconciled (1,374 pass,
14 skip) with one retained Windows temporary-file error and successful continuation.
The [design note](../research/NATIVE_TOOL_TRANSFER_DESIGN_2026-11-08.md) explains
the ordinary-tool control, voluntary adoption and isolated quality-term contrast.
C79 remains a candidate result and does not complete the broader objective.

A separate [MCP adapter](../experiments/dependency_memory/navigation_mcp/README.md)
passes 36 focused authored checks, including independent SDK clients, portable
deployment, journals and a blocking stdio entry point. Its
[concurrent MXC preflight](../experiments/dependency_memory/results/navigation_mcp_development_2026-11-08/SANDBOX_ATTEMPTS.md)
passes five actor/server access inspections and four native source calls with
network disabled. Nine failed isolation attempts remain retained. The new
stdio loop resolves an observed event-loop socket-pair stall; source policies
remain unchanged. At that November 8 preflight, native model adoption and
efficacy remained untested; the separately authorized November 16 comparison
now measures voluntary use. The earlier allocation remains closed. A single authored
[required-use smoke](../experiments/dependency_memory/navigation_mcp_smoke/PROTOCOL.md)
is frozen with 2,209 input bindings, 39 passing SDK/fixture checks and all 266
scientific validation categories passing. Automatic approval review rejected
the original model launch for repository-code egress; that dated record preserves
the then-pending approval and zero admissions. The November 16 execution ledger
above records the later explicit authorizations, retained failed first identity,
and passing separately authorized second smoke. Smoke success establishes
connection and fixture behavior only. The
[next comparison plan](../research/MCP_TOOL_COMPARISON_PLAN_2026-11-08.md) separates
reader, quality-term and ordinary-native contrasts; it is not a new allocation.
The separate [offline objective diagnostic](../experiments/dependency_memory/results/quality_objective_diagnostic_2026-11-08/README.md)
changes source on 30 of 32 old requests while spending 64.25% more packet bytes.
Its additional evidence is mostly full supporting definitions; repair benefit
from the quality term remains unmeasured.

November 7: the [complete-root source-bundle comparison](../research/DECISION_TOOLS_FINDINGS_2026-11-07.md)
finishes all 32 native identities. Bundle passes **15/16** trusted repair suites
versus reader **13/16**, with **2.08% more reported tokens** and **4.46% less agent
time**. All 32 patches independently reproduce **37,408 case outcomes**; all 32
captured source reads pass literal-source and budget checks. The unchanged
selected-cohort quality-gain gate passes. Both additional successes are TOMLKit
tasks, so transfer and the separate effect of the quality proxy remain uncertain.
C79 and living draft v0.46 record this candidate gain; native-compaction,
deployment, dollar and broad reliability claims remain unestablished.

The [offline replay correction](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/verification/REPLAY_ENVIRONMENT.md)
retains one sandbox timeout and an interrupted second grade, then reproduces every
outcome in the original unconfined grading environment. Native scores and costs
are unchanged. The separate [regression-witness tool](../experiments/dependency_memory/repair_witness/README.md)
has 21 passing raw-source checks. Its complete 32-identity retrospective diagnostic
finds that a valid before/after witness can still miss an incomplete repair.
All 1,355 current offline test IDs are reconciled: 1,341 pass and 14 skip after
retained import-environment failures, without repeating completed tests.
All 266 scientific validation categories pass, and paper assembly resolves all
50 cited sources. The [verification record](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/VALIDATION.md)
retains every initial failure and continuation. Earlier allocations remain closed;
a future efficacy comparison needs a separate frozen transfer cohort.

November 6: the [fine-view controller comparison](../research/CONTEXT_CONTROLLER_V2_FINDINGS_2026-11-06.md)
closes at 32 terminal records: 31 native completions and one retained timeout.
Both arms have 13/16 passing saved patches; all 32 patches independently reproduce
794,304 case outcomes. All 16 quality-arm reads bypass the new optimizer.
Automatic-view source differences and message-contract sensitivity are separate
offline diagnostics. C78 and living draft v0.45 record no established practical
gain. The [runtime amendment](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/runtime_correction/AMENDMENT.md)
and missing usage preserve two infrastructure phases and an incomplete-accounting
gate. Offline verification covers 1,244 passes and 14 skips across 1,258 IDs;
all 259 scientific validation categories pass. The
[verification record](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/VALIDATION.md)
retains the initial import/file-access errors and their unchanged continuation.
The seven-page report has been rendered and visually checked.

November 6: the [fresh native coding comparison](../research/CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md)
closes at 24/24 episodes. The current reader passes 6/8 trusted suites; fixed batch
and adaptive each pass 5/8. Adaptive uses 18.73% more reported tokens and 13.17%
more agent time; its uncached-input-plus-output total is 14.31% lower. All 24
patches independently reproduce 18,678 case outcomes. Every narrow adaptive view
was forced, and fixed/adaptive source agrees on 19/24 replayed requests. C77 and
living draft v0.44 record this selected development result; practical improvement
remains unestablished. Offline verification covers 1,216 passes and 14 skips
across 1,230 IDs after eight documented socket-environment rechecks; all
259 scientific validation categories pass. The
[verification record](../experiments/dependency_memory/results/context_controller_2026-11-06/VALIDATION.md)
preserves the initial errors and unchanged rechecks.

November 6: the [finite codebase policy experiment](../research/CODEBASE_POLICY_FINDINGS_2026-11-06.md)
enumerates 72 executable versions, 144 configurations and 684 policy comparisons.
The primary optimum uses a compact bundle: synthetic reading cost improves by
21.49% and 19.65% in two families and ties in the third, all with zero repair
error. Adaptive reading wins for routed configuration at zero call overhead.
Exact values have independent Bellman and execution checks. C76 and draft v0.43
record this restricted known-model result; no new model calls or practical-agent
benefit are established.

November 5 engineering: five [Python navigation prototypes](../experiments/dependency_memory/code_navigation/README.md)
are implemented with 21 focused invariant tests and 30 bounded offline CLI
demonstrations. The recommended first candidates are bounded source reading and
repository mapping; impact tracing, test finding and change batching are also
runnable. These are development tools, with incomplete static resolution and
no new model outcomes or established practical benefit.

November 5: the [native Codex development pilot](../experiments/dependency_memory/results/codex_workflow_dev_2026-11-05/README.md)
closes with 15 attempts, 13 passing patches and two retained permission-blocked
attempts. Four usable three-way tasks all pass. Optional context records 19.22%
fewer reported tokens and 24.47% less agent time, but that arm never used a
reduced source view; no episode invoked grouping. Grouping advice records 20.18%
more tokens. **A practical helper benefit is not established.** All 15 artifacts
and grades independently replay; the administrative continuation, missing wall
time and temporary preview-access gap are disclosed. Offline test coverage is
1,159 passes and 14 skips across 1,173 IDs after documented environment rechecks. All 259 scientific validation categories pass.
The larger cohort remains unperformed; C75 and the manuscript boundary are unchanged.

October 23: the [grouped-repair prototype](../experiments/dependency_memory/results/batched_context_2026-10-23/README.md)
passes its frozen engineering gate. All three policies pass 32/32 member suites
and 20/20 jobs; grouped selected context uses 45.13% fewer reported tokens and
38.64% fewer uncached-input-plus-output tokens than serial full source.
Full-source grouping alone saves 35.97%; context selection adds 14.30% relative
to that control. All 76 new calls and 60 terminal artifacts independently replay.
This deliberately reuses a controlled 32-function benchmark; it is scoped
development evidence, without new-task, novelty, native/deployed-harness or
monetary claims. Earlier failed gates and unperformed allocations stay closed.

The [complete results](../experiments/dependency_memory/results/batched_context_2026-10-23/README.md) retain all 184 physical
calls from this goal and link all related earlier inspectable test series.
Offline coverage is 1,150 passes/14 skips across 1,164 IDs; all 259 scientific
categories pass. The reusable grouping/context CLI is implemented; no further
model calls are required for the completed scoped goal. C75 and the manuscript's
broader practical-benefit boundary remain unchanged.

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

[Research map](RESEARCH_MAP.md) ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· [Experiment catalog](../experiments/INDEX.md) ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â·
[Claim register](../paper/claims.csv) ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· [Manuscript](../paper/manuscript.md) ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â·
[Research notes](../research/README.md) ÃƒÆ’Ã†â€™ÃƒÂ¢Ã¢â€šÂ¬Ã…Â¡ÃƒÆ’Ã¢â‚¬Å¡Ãƒâ€šÃ‚Â· [Workflow](RESEARCH_WORKFLOW.md)

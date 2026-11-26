# Offline diagnostics and evidence replays

[Catalog](../INDEX.md) · [Maintenance](../README.md)

Generated from [registry.csv](../registry.csv); original reports and frozen
contracts remain authoritative. Summaries describe the dated study scope.

## review-paths

**Which two files should an agent reopen after review?** — 2026-11-26 · offline-complete

Across two periods and four projects, 69 of 640 reviews yielded a graded next patch. The latest reviewer anchor plus diff size covered 47 with two opens. Even perfect choice of two current-diff files could cover only 51. A simple third open exceeded that limit in February and fell short in June.

**Limits:** Retrospective localization on nonempty consecutive same-parent revisions. June has only one Chromium case. File opens measure neither useful source reads nor live agent performance. Comment-name audit follows the grades.

Claims: [C121, C122, C123, C124](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/review_paths_2026-11-26/REPORT.md](../dependency_memory/results/review_paths_2026-11-26/REPORT.md); [output/pdf/agent-research-decisions-2026-11-26.pdf](../../output/pdf/agent-research-decisions-2026-11-26.pdf).

Implementation: [experiments/dependency_memory/review_paths](../dependency_memory/review_paths).

Protocol: [experiments/dependency_memory/review_paths/PROTOCOL.md](../dependency_memory/review_paths/PROTOCOL.md); [experiments/dependency_memory/review_paths/TRANSFER.md](../dependency_memory/review_paths/TRANSFER.md); [experiments/dependency_memory/review_paths/MENTIONS.md](../dependency_memory/review_paths/MENTIONS.md).

Saved results: [experiments/dependency_memory/results/review_paths_2026-11-26](../dependency_memory/results/review_paths_2026-11-26).

## repair-feasibility

**Can an agent rule out a proposed conditional edit?** — 2026-11-26 · prepared

Frozen whole-corpus challenge screen and a prospective opportunity check on unrestricted native editor proposals.

**Limits:** Small challenge programs, deterministic JSON inputs and pure branch decisions.

Read first: [experiments/dependency_memory/repair_feasibility/PROTOCOL.md](../dependency_memory/repair_feasibility/PROTOCOL.md).

Implementation: [experiments/dependency_memory/repair_feasibility](../dependency_memory/repair_feasibility).

Protocol: [experiments/dependency_memory/repair_feasibility/PROTOCOL.md](../dependency_memory/repair_feasibility/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/repair_feasibility_2026-11-26](../dependency_memory/results/repair_feasibility_2026-11-26).

## review-contract-transfer

**What did the review require before the test?** — 2026-11-24 · completed

Across 38 unused PRs with 250 review messages there was no additional adopted prospective exception request. Two PRs added exception assertions and one matched wording. Reusing the linked SymPy issue's diagnostic or doubling the accepted word spaces failed both upstream cases and passed both type-only cases. Dated formatting controls also recovered an actual stale exact-string test.

**Limits:** Finite convenience frame, 32 of 38 PRs from SymPy and one investigator. Wording changes were constructed. The two formatting disputes were identified during review.

Claims: [C111, C112](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/review_transfer_2026-11-24/REPORT.md](../dependency_memory/results/review_transfer_2026-11-24/REPORT.md).

Implementation: [experiments/dependency_memory/review_transfer](../dependency_memory/review_transfer).

Protocol: [experiments/dependency_memory/review_transfer/PROTOCOL.md](../dependency_memory/review_transfer/PROTOCOL.md); [experiments/dependency_memory/review_transfer/WORDING.md](../dependency_memory/review_transfer/WORDING.md).

Saved results: [experiments/dependency_memory/results/review_transfer_2026-11-24](../dependency_memory/results/review_transfer_2026-11-24).

## issue-checks

**Which repair checks survived code review?** — 2026-11-24 · offline-complete

Checks written from seven issues caught neither failing historical module out of twelve. Complete NetworkX revisions exposed a superclass regression. An author decision superseded a live-view request and its replay classified six passing and two failing intermediate modules correctly.

**Limits:** Two historical errors on one issue. A separate screen of 12 unused PRs found no second explicit reversal. The decision replay is post-grade and editor benefit remains open.

Claims: [C106, C107](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/issue_checks_2026-11-24/REPORT.md](../dependency_memory/results/issue_checks_2026-11-24/REPORT.md).

Implementation: [experiments/dependency_memory/issue_checks](../dependency_memory/issue_checks).

Protocol: [experiments/dependency_memory/issue_checks/PROTOCOL.md](../dependency_memory/issue_checks/PROTOCOL.md); [experiments/dependency_memory/issue_checks/HANDOFF.md](../dependency_memory/issue_checks/HANDOFF.md); [experiments/dependency_memory/issue_checks/REVIEW.md](../dependency_memory/issue_checks/REVIEW.md); [experiments/dependency_memory/issue_checks/REVIEW_CHECKS.md](../dependency_memory/issue_checks/REVIEW_CHECKS.md); [experiments/dependency_memory/issue_checks/DECISION_REPLAY.md](../dependency_memory/issue_checks/DECISION_REPLAY.md); [experiments/dependency_memory/issue_checks/TRANSFER_SCREEN.md](../dependency_memory/issue_checks/TRANSFER_SCREEN.md).

Saved results: [experiments/dependency_memory/results/issue_checks_2026-11-24](../dependency_memory/results/issue_checks_2026-11-24).

## patch-selection-replay

**Which repairs could a better handoff have saved?** — 2026-11-24 · offline-complete

Only three of ten aligned issues had a passing submission. A public failure-count veto on ordinary revisions achieved all three, matching both reader-based choices with two local rechecks and no added model calls.

**Limits:** Retrospective selection over known files and grades. The one rescue motivated the count control. Two other wrong revisions on the same Rich issue passed the public suite.

Claims: [C104](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/patch_selection_2026-11-24/REPORT.md](../dependency_memory/results/patch_selection_2026-11-24/REPORT.md).

Implementation: [experiments/dependency_memory/repair_check_pilot/patch_selection.py](../dependency_memory/repair_check_pilot/patch_selection.py); [experiments/dependency_memory/repair_check_pilot/source_visibility.py](../dependency_memory/repair_check_pilot/source_visibility.py).

Protocol: [experiments/dependency_memory/repair_check_pilot/PATCH_SELECTION_REPLAY.md](../dependency_memory/repair_check_pilot/PATCH_SELECTION_REPLAY.md); [experiments/dependency_memory/repair_check_pilot/PUBLIC_FAILURE_COUNT.md](../dependency_memory/repair_check_pilot/PUBLIC_FAILURE_COUNT.md).

Saved results: [experiments/dependency_memory/results/patch_selection_2026-11-24](../dependency_memory/results/patch_selection_2026-11-24).

## test-configuration-recovery

**What a skipped regression actually verified** — 2026-11-24 · offline-complete

A 56-grade audit found three green pathspec patches with a skipped formerly failing case. All three and the upstream fix passed 16 targeted comparisons after restoring the optional backends. Two-bit dictionary traffic missed its gate in both cohorts.

**Limits:** The recovery executes one selected upstream regression. The remaining grades and progressive-log comparisons are retrospective. Handoffs were not observed in a running agent.

Claims: [C102, C103](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/two_bit_handoff_2026-11-24/REPORT.md](../dependency_memory/results/two_bit_handoff_2026-11-24/REPORT.md); [output/pdf/what-a-skipped-test-verified.pdf](../../output/pdf/what-a-skipped-test-verified.pdf).

Implementation: [experiments/dependency_memory/scope_handoff/comparison_replay.py](../dependency_memory/scope_handoff/comparison_replay.py); [experiments/dependency_memory/scope_handoff/progressive.py](../dependency_memory/scope_handoff/progressive.py); [experiments/dependency_memory/scope_handoff/pathspec_subtests.py](../dependency_memory/scope_handoff/pathspec_subtests.py); [scripts/record_subtests.py](../../scripts/record_subtests.py).

Protocol: [experiments/dependency_memory/scope_handoff/TWO_BIT_PROTOCOL.md](../dependency_memory/scope_handoff/TWO_BIT_PROTOCOL.md); [experiments/dependency_memory/scope_handoff/PREFIX_PROTOCOL.md](../dependency_memory/scope_handoff/PREFIX_PROTOCOL.md); [experiments/dependency_memory/scope_handoff/REGRESSION_COVERAGE.md](../dependency_memory/scope_handoff/REGRESSION_COVERAGE.md); [experiments/dependency_memory/scope_handoff/BACKEND_RECOVERY.md](../dependency_memory/scope_handoff/BACKEND_RECOVERY.md).

Saved results: [experiments/dependency_memory/results/two_bit_handoff_2026-11-24](../dependency_memory/results/two_bit_handoff_2026-11-24).

## late-reference-grade-replay

**When do test verdicts change together?** — 2026-11-23 · offline-complete

On TOMLKit the exact cost ranged from 4 to 1215 bits across four change contracts. Allowing one arbitrary changed group covered nine additional archived comparisons in the original 132 and none in a separately checked round of 48. A name-based family missed a 2/51 split.

**Limits:** Co-change assumptions were tested retrospectively. Pair observations share patches and issues. The extra round reused known issues and the family analysis reused inspected outcomes.

Claims: [C99](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/scope_handoff_2026-11-23/REPORT.md](../dependency_memory/results/scope_handoff_2026-11-23/REPORT.md).

Implementation: [experiments/dependency_memory/scope_handoff/archive.py](../dependency_memory/scope_handoff/archive.py); [experiments/dependency_memory/scope_handoff/parameter_families.py](../dependency_memory/scope_handoff/parameter_families.py).

Protocol: [experiments/dependency_memory/scope_handoff/GROUP_PROTOCOL.md](../dependency_memory/scope_handoff/GROUP_PROTOCOL.md); [experiments/dependency_memory/scope_handoff/PARAMETER_PROTOCOL.md](../dependency_memory/scope_handoff/PARAMETER_PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/scope_handoff_2026-11-23/evidence.json](../dependency_memory/results/scope_handoff_2026-11-23/evidence.json).

## repair-check-link-audit

**Hidden template examples can link a repair to the wrong issue** — 2026-11-23 · offline-complete

Removing HTML comments before fallback text matching removed 81 pairs in 965 development PRs and six in a later 154-PR window. Each pointed to Arrow #703. No pairs were removed in 281 PRs from four additional projects.

**Limits:** Discovered in the original pilot. The temporal window and additional repositories were frozen before retrieval. One upstream template accounts for every removed pair.

Claims: [C96](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/repair_check_pilot_2026-11-23/REPORT.md](../dependency_memory/results/repair_check_pilot_2026-11-23/REPORT.md).

Implementation: [experiments/dependency_memory/repair_check_pilot/linkaudit.py](../dependency_memory/repair_check_pilot/linkaudit.py).

Protocol: [experiments/dependency_memory/repair_check_pilot/LINK_AUDIT_PROTOCOL.md](../dependency_memory/repair_check_pilot/LINK_AUDIT_PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/repair_check_pilot_2026-11-23/link-audit.json](../dependency_memory/results/repair_check_pilot_2026-11-23/link-audit.json); [experiments/dependency_memory/results/repair_check_pilot_2026-11-23/case-evidence.json](../dependency_memory/results/repair_check_pilot_2026-11-23/case-evidence.json).

## public-repair-handoff-feasibility

**Can an editor obtain the failure evidence in a handoff?** — 2026-11-23 · offline-complete

Four of 89 fixed patches overflowed, on two TOMLKit issues. No overflow failing ID matched an original public-base grade name. A public untouched-value check distinguished one passing and three failing candidates on one issue.

**Limits:** Post-hoc development check. Three overflow patches repeated the same twelve parameterizations. Test identity visibility differs from behavioral observability. No new editor trial, discovery success rate or measured repair gain.

Claims: [C93](../../paper/claims.csv).

Read first: [research/REPAIR_HANDOFF_DIRECTION_2026-11-23.md](../../research/REPAIR_HANDOFF_DIRECTION_2026-11-23.md).

Implementation: [experiments/dependency_memory/paired_receipts/public_handoff.py](../dependency_memory/paired_receipts/public_handoff.py).

Saved results: [experiments/dependency_memory/results/repair_handoff_direction_2026-11-23/feasibility.json](../dependency_memory/results/repair_handoff_direction_2026-11-23/feasibility.json).

## paired-receipt-grade-replay

**How many recorded test results survive a short receipt?** — 2026-11-18 · offline-complete

A broad one-bit record answered 22,789 of 23,696 queries and missed all nine failures. Across 32, 32 and 25 archived patches, both two-ID prefixes retained 9/9, 7/37 and 4/5 failures. Signaling completeness added 1,329, zero and 223 exact verdicts over the strongest plain prefix at the same width.

**Limits:** The complete-vector rule was frozen before transfer. Pre-fix and partial-list follow-ups have different exposure. The prefix comparison was post hoc. Shared dictionary, previously paid grades and simulated queries. Repair changes and elapsed-time savings unmeasured.

Claims: [C89, C91](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/paired_receipts_2026-11-18/REPORT.md](../dependency_memory/results/paired_receipts_2026-11-18/REPORT.md); [experiments/dependency_memory/results/paired_receipts_2026-11-18/TRANSFER.md](../dependency_memory/results/paired_receipts_2026-11-18/TRANSFER.md).

Implementation: [experiments/dependency_memory/paired_receipts](../dependency_memory/paired_receipts).

Protocol: [experiments/dependency_memory/paired_receipts/PROTOCOL.md](../dependency_memory/paired_receipts/PROTOCOL.md); [experiments/dependency_memory/paired_receipts/SPARSE_PROTOCOL.md](../dependency_memory/paired_receipts/SPARSE_PROTOCOL.md); [experiments/dependency_memory/paired_receipts/TRANSFER_PROTOCOL.md](../dependency_memory/paired_receipts/TRANSFER_PROTOCOL.md); [experiments/dependency_memory/paired_receipts/BASELINE_PROTOCOL.md](../dependency_memory/paired_receipts/BASELINE_PROTOCOL.md); [experiments/dependency_memory/paired_receipts/TRUNCATION.md](../dependency_memory/paired_receipts/TRUNCATION.md); [experiments/dependency_memory/paired_receipts/PREFIX_DECODING.md](../dependency_memory/paired_receipts/PREFIX_DECODING.md).

Saved results: [experiments/dependency_memory/results/paired_receipts_2026-11-18](../dependency_memory/results/paired_receipts_2026-11-18).

## handoff-reuse

**Reusing exact execution evidence across coding handoffs** — 2026-11-18 · offline-complete

The frozen rule took 54.715 seconds against 52.934 for the plain log and 55.811 for direct execution. All three arms answered 648/648 scoped commands correctly. The practical superiority gate failed.

**Limits:** Seven authored workload regimes on six real releases from three held-out repositories and a single local installation.

Claims: [C84, C86](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/handoff_reuse_2026-11-18/REPORT.md](../dependency_memory/results/handoff_reuse_2026-11-18/REPORT.md).

Implementation: [experiments/dependency_memory/handoff_reuse](../dependency_memory/handoff_reuse).

Protocol: [experiments/dependency_memory/handoff_reuse/PROTOCOL.md](../dependency_memory/handoff_reuse/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/handoff_reuse_2026-11-18](../dependency_memory/results/handoff_reuse_2026-11-18).

## codebase-policy

**Exact inspection policies on small codebases** — 2026-11-06 · offline-complete

Enumerated 72 executable Python versions and verified exact rational policies across 144 configurations and 684 comparisons. Primary compact bundles reduce synthetic reading cost by 21.49% and 19.65% in two families and tie in the third, with zero error. Adaptive route reading wins at zero call overhead. A combined view removes a one-step parity failure.

**Limits:** Known finite prior and repair candidates; restricted query menus; shared removal of metadata lookup channels; synthetic byte-plus-call costs. No natural-agent or deployed-harness optimum.

Claims: [C76](../../paper/claims.csv).

Read first: [research/CODEBASE_POLICY_FINDINGS_2026-11-06.md](../../research/CODEBASE_POLICY_FINDINGS_2026-11-06.md); [experiments/dependency_memory/codebase_policy/README.md](../dependency_memory/codebase_policy/README.md); [experiments/dependency_memory/results/codebase_policy_2026-11-06/README.md](../dependency_memory/results/codebase_policy_2026-11-06/README.md).

Implementation: [experiments/dependency_memory/codebase_policy](../dependency_memory/codebase_policy); [scripts/demo_codebase_policy.py](../../scripts/demo_codebase_policy.py); [scripts/export_codebase_policy_report.py](../../scripts/export_codebase_policy_report.py).

Protocol: [experiments/dependency_memory/codebase_policy/PROTOCOL.md](../dependency_memory/codebase_policy/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/codebase_policy_2026-11-06](../dependency_memory/results/codebase_policy_2026-11-06).

## literal-context-refinement

**Unused literal constants: offline context refinement** — 2026-10-23 · completed

Zero model calls. Same1790-root/386-file byte profile: contexts with >=30% source-byte reduction rise556 to568. Selected bytes on32-function benchmark fall83169 to75263 (full181271). Seven focused invariants pass. Derived standalone192-call development retest remains unperformed, without an allocation.

**Limits:** Byte-only diagnostic, not model-token, quality, debit, novelty or arbitrary-Python soundness evidence. Retain imports/other initialization and dependencies; full-file fallback on declared uncertainty. Same reused benchmark is not a new task cohort.

Read first: [experiments/dependency_memory/literal_context/README.md](../dependency_memory/literal_context/README.md); [experiments/dependency_memory/results/literal_context_development_2026-10-23/README.md](../dependency_memory/results/literal_context_development_2026-10-23/README.md).

Implementation: [experiments/dependency_memory/literal_context](../dependency_memory/literal_context); [scripts/literal_source_context.py](../../scripts/literal_source_context.py).

Protocol: [experiments/dependency_memory/literal_context/PROTOCOL.md](../dependency_memory/literal_context/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/literal_context_development_2026-10-23](../dependency_memory/results/literal_context_development_2026-10-23).

## inspectable-complete-review

**Complete inspectable results and model-access audit** — 2026-10-19 · offline-complete

Reconciles 1339 physical admissions, 1330 received replies and nine unknowns across the six earlier phases and two new studies. New goal work is 828 admissions with 821 replies and seven preserved unknowns. Regrades records and exports all tasks, visible replies, exact requests and metadata without generation; natural failures and authored contexts stay separate.

**Limits:** Accounting totals are not independent trials or pooled effects. Historical repeats share tasks; the new natural-failure study has an administrative amendment and seven unknowns. The positive authored-frame contrast is a scoped candidate, not a practical native-compaction result. Generated previews remain in ignored build/.

Read first: [experiments/dependency_memory/results/inspectable_review_2026-10-19/README.md](../dependency_memory/results/inspectable_review_2026-10-19/README.md).

Implementation: [scripts/review_inspectable_results.py](../../scripts/review_inspectable_results.py); [scripts/audit_explanation_summary.py](../../scripts/audit_explanation_summary.py); [scripts/export_frame_probe.py](../../scripts/export_frame_probe.py); [scripts/build_inspectable_readout.py](../../scripts/build_inspectable_readout.py).

Saved results: [experiments/dependency_memory/results/inspectable_review_2026-10-19](../dependency_memory/results/inspectable_review_2026-10-19).

## inspectable-replay-fixture

**Inspectable replay software fixture** — 2026-10-16 · offline-complete

Six tasks and eighteen scripted responses exercise recorded replay and exact grading. All eighteen receipts reconcile and regrade; zero model calls.

**Limits:** Synthetic wins and ties are constructed software fixtures, never model observations or rollback-effect evidence.

Read first: [experiments/dependency_memory/results/inspectable_fixture_2026-10-16/README.md](../dependency_memory/results/inspectable_fixture_2026-10-16/README.md).

Protocol: [experiments/dependency_memory/inspectable_repair/PROTOCOL.md](../dependency_memory/inspectable_repair/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/inspectable_fixture_2026-10-16](../dependency_memory/results/inspectable_fixture_2026-10-16).

## rollback-e0

**Rollback E0 controller and grader verification** — 2026-10-08 · offline-complete

Offline implementation passes 66 package tests including nine actual Docker checks and five additional archive evidence probes. Independent graders agree on 210,656 finite candidates; 12 scripted math episodes retain 144 fake calls and task-level analysis. The review bundle binds 12 math tasks and eight unsent calibration requests. The full 663-test repository suite also passes with no skips.

**Limits:** Engineering fixtures only: zero model calls or measured rollback benefit. Coding selection is tested with authored doubles; no real benchmark cohort is imported. Live transport, provider token accounting/access, pricing calibration and a separate allocation remain open. Synthetic dollars are not provider spend.

Read first: [research/ROLLBACK_E0_IMPLEMENTATION_2026-10-08.md](../../research/ROLLBACK_E0_IMPLEMENTATION_2026-10-08.md); [experiments/dependency_memory/results/rollback_e0_2026-10-08/README.md](../dependency_memory/results/rollback_e0_2026-10-08/README.md); [experiments/dependency_memory/rollback_pilot/README.md](../dependency_memory/rollback_pilot/README.md); [provenance/rollback_coding_source_review_2026-10-08.json](../../provenance/rollback_coding_source_review_2026-10-08.json).

Implementation: [experiments/dependency_memory/rollback_pilot](../dependency_memory/rollback_pilot); [scripts/verify_rollback_e0.py](../../scripts/verify_rollback_e0.py); [scripts/test_rollback_e0_evidence.py](../../scripts/test_rollback_e0_evidence.py).

Protocol: [experiments/dependency_memory/rollback_pilot/EXECUTION_CONTRACT.md](../dependency_memory/rollback_pilot/EXECUTION_CONTRACT.md); [experiments/dependency_memory/rollback_pilot/EXPERIMENT_SUITE.md](../dependency_memory/rollback_pilot/EXPERIMENT_SUITE.md); [experiments/dependency_memory/rollback_pilot/TASKS_AND_GRADING.md](../dependency_memory/rollback_pilot/TASKS_AND_GRADING.md); [experiments/dependency_memory/rollback_pilot/ANALYSIS_PLAN.md](../dependency_memory/rollback_pilot/ANALYSIS_PLAN.md).

Saved results: [experiments/dependency_memory/results/rollback_e0_2026-10-08](../dependency_memory/results/rollback_e0_2026-10-08); [experiments/dependency_memory/results/rollback_validation_2026-10-08](../dependency_memory/results/rollback_validation_2026-10-08).

## scope-static

**Static source-analysis control** — 2026-10-01 · offline-complete

Static analysis agrees on 51,566 finite rows across three inspected programs and a constructed late-key family. Common-codec static/authored contracts score 24/24; five saved model contracts do too and two remain oversized.

**Limits:** Finite heuristic, not universal semantic proof. Quota uses whole-input fallback; no new model calls or natural tasks.

Claims: [C64](../../paper/claims.csv).

Read first: [research/STATIC_SCOPE_CONTROL_2026-10-01.md](../../research/STATIC_SCOPE_CONTROL_2026-10-01.md).

Implementation: [experiments/dependency_memory/scope_static](../dependency_memory/scope_static).

Protocol: [experiments/dependency_memory/scope_static/PROTOCOL.md](../dependency_memory/scope_static/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/scope_static_2026-10-01.json](../dependency_memory/results/scope_static_2026-10-01.json).

## scope-codebook

**Common-codec and cached-outcome controls** — 2026-10-01 · offline-complete

On 24 imposed late queries, ordinary authored JSON scores 12/24 while the existing fixed-schema codec and cached public outcomes each score 24/24.

**Limits:** One inspected classifier and constructed queries; serialization improvement is not automatic scope inference.

Claims: [C58](../../paper/claims.csv).

Read first: [research/SCOPE_CODEBOOK_CONTROL_2026-10-01.md](../../research/SCOPE_CODEBOOK_CONTROL_2026-10-01.md).

Implementation: [experiments/dependency_memory/scope_codebook_control.py](../dependency_memory/scope_codebook_control.py).

Saved results: [experiments/dependency_memory/results/scope_codebook_control_2026-10-01.json](../dependency_memory/results/scope_codebook_control_2026-10-01.json).

## workflow-method

**Receipt-method redundancy and timing audit** — 2026-10-01 · offline-complete

158,340 grader queries, 5,652 proposals and 52,780 bounded chains agree with an independent exact-format specification. E0001 needs no parent evidence for its actual query.

**Limits:** Known exact-table grammar; does not equate stochastic writer behavior or establish natural-workflow benefit.

Claims: [C56, C57](../../paper/claims.csv).

Read first: [research/WORKFLOW_METHOD_AUDIT_2026-10-01.md](../../research/WORKFLOW_METHOD_AUDIT_2026-10-01.md).

Implementation: [experiments/dependency_memory/workflow_prospective](../dependency_memory/workflow_prospective).

Protocol: [experiments/dependency_memory/workflow_prospective/PROTOCOL.md](../dependency_memory/workflow_prospective/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/workflow_method_2026-10-01](../dependency_memory/results/workflow_method_2026-10-01).

## workflow-intake

**Observed workflow intake E0001** — 2026-10-01 · offline-complete

One inspected development task contains six successful actual command runs at two pinned checkpoints. Direct receipts fit both memory caps.

**Limits:** One task, not six independent episodes. Its actual final query is B-only sufficient; prospective/private evaluation counts remain zero.

Claims: [C55](../../paper/claims.csv).

Read first: [experiments/dependency_memory/workflow_intake/development/E0001/README.md](../dependency_memory/workflow_intake/development/E0001/README.md).

Implementation: [experiments/dependency_memory/workflow_intake](../dependency_memory/workflow_intake).

Saved results: [experiments/dependency_memory/workflow_intake/ledger.json](../dependency_memory/workflow_intake/ledger.json); [experiments/dependency_memory/workflow_intake/development/E0001](../dependency_memory/workflow_intake/development/E0001).

## evidence-use

**Retained-evidence decision audit** — 2026-10-01 · offline-complete

Across 319 observed finals and 53 errors, a hand-written public-rule guard contradicts 32 wrong proposals while leaving 39 correct proposals uncheckable.

**Limits:** Retrospective replay of overlapping prior studies; no new model calls or measured repaired-task gain. Completeness and authenticity remain uncertified.

Claims: [C53, C54](../../paper/claims.csv).

Read first: [research/EVIDENCE_USE_AUDIT_2026-10-01.md](../../research/EVIDENCE_USE_AUDIT_2026-10-01.md).

Implementation: [experiments/dependency_memory/evidence_use](../dependency_memory/evidence_use).

Protocol: [experiments/dependency_memory/evidence_use/PROTOCOL.md](../dependency_memory/evidence_use/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/evidence_use_2026-10-01](../dependency_memory/results/evidence_use_2026-10-01).

## decoder-handoff

**Decoder-compatible handoff correction** — 2026-09-24 · offline-complete

Replaying twelve saved parent proposals rejects six that passed the old ID check; deterministic fallback supports all 252 two-owner child handoffs.

**Limits:** Offline correction, not a rescore of old terminal decisions or a guarantee of complete/true retained evidence.

Claims: [C50](../../paper/claims.csv).

Read first: [research/DECODER_COMPATIBILITY_REPLAY_2026-09-24.md](../../research/DECODER_COMPATIBILITY_REPLAY_2026-09-24.md).

Implementation: [experiments/dependency_memory/cross_record_v2](../dependency_memory/cross_record_v2).

Saved results: [experiments/dependency_memory/results/cross_record_v2_parent_replay.json](../dependency_memory/results/cross_record_v2_parent_replay.json).

## historical-replay

**Historical workflow replay** — 2026-09-22 · offline-complete

Eight actual historical attempt records support imposed byte-limited continuations and synthetic cost frontiers. Direct receipts attain the same 24/24 repaired outcomes at lower synthetic cost than iterative repair.

**Limits:** Inspected development evidence and counterfactual conditions; no historical failure is attributed to compaction and no production savings are measured.

Claims: [C41, C42, C43](../../paper/claims.csv).

Read first: [research/HISTORICAL_WORKFLOW_REPLAY_2026-09-22.md](../../research/HISTORICAL_WORKFLOW_REPLAY_2026-09-22.md).

Implementation: [experiments/dependency_memory/workflow_replay](../dependency_memory/workflow_replay).

Protocol: [experiments/dependency_memory/workflow_replay/CONTRACT.md](../dependency_memory/workflow_replay/CONTRACT.md).

Saved results: [experiments/dependency_memory/results/workflow_replay_certificate.json](../dependency_memory/results/workflow_replay_certificate.json); [experiments/dependency_memory/results/workflow_replay_report.md](../dependency_memory/results/workflow_replay_report.md).

## novelty-reduction

**Independent strategy/coloring reformulation** — 2026-09-22 · offline-complete

Recovery and extra memory are reformulated as accepted strategies and weak coloring, with independent finite comparisons.

**Limits:** Established methods and close prior work; these checks do not create new task samples or establish algorithmic novelty.

Claims: [C40](../../paper/claims.csv).

Read first: [research/FEEDBACK_NOVELTY_AUDIT_2026-09-22.md](../../research/FEEDBACK_NOVELTY_AUDIT_2026-09-22.md).

Implementation: [experiments/dependency_memory/novelty_audit](../dependency_memory/novelty_audit).

Saved results: [experiments/dependency_memory/results/feedback_novelty_certificate.json](../dependency_memory/results/feedback_novelty_certificate.json); [experiments/dependency_memory/results/feedback_novelty_report.md](../dependency_memory/results/feedback_novelty_report.md).

## feedback-loop

**Feedback before forgetting** — 2026-09-22 · offline-complete

Accumulated failure constraints repair the main fixture from 32/48 to 48/48 successful executions; latest-only feedback cycles. Forty-eight constructed contracts retain information-channel controls.

**Limits:** Strong static critical-field retention matches the loop. No generic feedback novelty or practical superiority.

Claims: [C37, C38, C39](../../paper/claims.csv).

Read first: [research/FEEDBACK_BEFORE_FORGETTING_2026-09-22.md](../../research/FEEDBACK_BEFORE_FORGETTING_2026-09-22.md).

Implementation: [experiments/dependency_memory/feedback_compaction](../dependency_memory/feedback_compaction).

Saved results: [experiments/dependency_memory/results/feedback_compaction_certificate.json](../dependency_memory/results/feedback_compaction_certificate.json); [experiments/dependency_memory/results/feedback_compaction_report.md](../dependency_memory/results/feedback_compaction_report.md).

## collision-audit

**Finite collision auditor** — 2026-09-21 · offline-complete

Twelve constructed specifications supply whole-group recovery certificates and minimum extra-state repairs, with independent controller comparisons.

**Limits:** Declared finite worlds and tools; no general prose-equivalence checker, natural-task or model gain.

Claims: [C35, C36](../../paper/claims.csv).

Read first: [research/COMPACTION_COLLISION_AUDIT_2026-09-21.md](../../research/COMPACTION_COLLISION_AUDIT_2026-09-21.md).

Implementation: [experiments/dependency_memory/collision_audit](../dependency_memory/collision_audit).

Saved results: [experiments/dependency_memory/results/collision_audit_certificate.json](../dependency_memory/results/collision_audit_certificate.json); [experiments/dependency_memory/results/collision_audit_report.md](../dependency_memory/results/collision_audit_report.md).

## heldout-renderers

**Held-out clue renderer checkpoint** — 2026-09-19 · offline-complete

Four reserved dependency families pass 120 form and 240 pair/target semantic checks.

**Limits:** Offline renderer checks only; held-out provider integration and evaluation remain unperformed.

Claims: [C28](../../paper/claims.csv).

Read first: [docs/HELDOUT_RENDERERS.md](../../docs/HELDOUT_RENDERERS.md).

Implementation: [experiments/dependency_memory/heldout_renderers.py](../dependency_memory/heldout_renderers.py); [experiments/dependency_memory/audit_heldout_renderers.py](../dependency_memory/audit_heldout_renderers.py).

Saved results: [experiments/dependency_memory/results/heldout_renderer_audit.json](../dependency_memory/results/heldout_renderer_audit.json); [experiments/dependency_memory/results/heldout_renderer_report.md](../dependency_memory/results/heldout_renderer_report.md).

## revision-replay

**Post-hoc grading of original selections** — 2026-09-19 · offline-complete

Independent grading finds three strict parent-retention deficits among 36 saved selections; every observed child choice is conditionally optimal.

**Limits:** Reuses the first development answers; zero new model calls and no measured repair.

Claims: [C26](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/revision_analysis_report.md](../dependency_memory/results/revision_analysis_report.md).

Implementation: [experiments/dependency_memory/revision_analysis.py](../dependency_memory/revision_analysis.py).

Saved results: [experiments/dependency_memory/results/revision_analysis.json](../dependency_memory/results/revision_analysis.json); [experiments/dependency_memory/results/revision_analysis_report.md](../dependency_memory/results/revision_analysis_report.md).

## pilot-fake-controls

**Development pilot fake-client controls** — 2026-09-19 · offline-complete

Offline interface and deletion controls complete 36 episodes for both optimal and forget-all selectors, with evidence availability 26/36 versus 0/36.

**Limits:** Fake-client results are not model observations. The separately frozen live development tranche has its own record.

Claims: [C24](../../paper/claims.csv).

Read first: [docs/DEVELOPMENT_PILOT.md](../../docs/DEVELOPMENT_PILOT.md).

Implementation: [experiments/dependency_memory/run_development_pilot.py](../dependency_memory/run_development_pilot.py); [experiments/dependency_memory/pilot_interface.py](../dependency_memory/pilot_interface.py); [experiments/dependency_memory/pilot_report.py](../dependency_memory/pilot_report.py).

Saved results: [experiments/dependency_memory/results/development_pilot_audit.json](../dependency_memory/results/development_pilot_audit.json).

## recovery-frontier

**Exact restricted recovery frontier** — 2026-09-19 · offline-complete

An exact success/cost frontier for the declared atomic-record selectors is checked through 2,640 scripted episodes and 3,000 calculated configurations.

**Limits:** Reliable recovery, a restricted selector class and synthetic prices; configuration counts are not independent trials.

Claims: [C17, C18, C19, C20](../../paper/claims.csv).

Read first: [experiments/dependency_memory/RECOVERY_FRONTIER.md](../dependency_memory/RECOVERY_FRONTIER.md).

Implementation: [experiments/dependency_memory/recovery_frontier.py](../dependency_memory/recovery_frontier.py); [experiments/dependency_memory/run_recovery_frontier.py](../dependency_memory/run_recovery_frontier.py).

Saved results: [experiments/dependency_memory/results/recovery_frontier_summary.json](../dependency_memory/results/recovery_frontier_summary.json); [experiments/dependency_memory/results/recovery_frontier_report.md](../dependency_memory/results/recovery_frontier_report.md); [experiments/dependency_memory/results/recovery_episodes.csv](../dependency_memory/results/recovery_episodes.csv); [experiments/dependency_memory/results/recovery_grid.csv](../dependency_memory/results/recovery_grid.csv).

## artifact-workflow

**Scripted artifact/manifest environment** — 2026-09-18 · offline-complete

320 constructed configurations exercise two record boundaries, revisions and delayed verification. In 16 tight/cheap cases, structured retention succeeds 16/16 with inspection versus 9/16 without.

**Limits:** Synthetic action costs; record-memory budgets are not token budgets. No LLM trial or held-out claim.

Claims: [C14, C15](../../paper/claims.csv).

Read first: [experiments/dependency_memory/ARTIFACT_WORKFLOW.md](../dependency_memory/ARTIFACT_WORKFLOW.md).

Implementation: [experiments/dependency_memory/artifact_workflow.py](../dependency_memory/artifact_workflow.py); [experiments/dependency_memory/run_artifact_workflow.py](../dependency_memory/run_artifact_workflow.py).

Saved results: [experiments/dependency_memory/results/artifact_workflow_summary.json](../dependency_memory/results/artifact_workflow_summary.json); [experiments/dependency_memory/results/artifact_workflow_report.md](../dependency_memory/results/artifact_workflow_report.md); [experiments/dependency_memory/results/artifact_workflow_witness.json](../dependency_memory/results/artifact_workflow_witness.json); [experiments/dependency_memory/results/artifact_workflow.csv](../dependency_memory/results/artifact_workflow.csv).

## record-retention

**Record-retention baseline diagnostic** — 2026-09-16 · offline-complete

810 constructed configurations compare LRU with dictionary retention using explicit sound retirement events; a long-lived anchor exposes the intended LRU failure.

**Limits:** Configurations are not independent model trials. Record slots and serialized bytes are distinct units; no superiority over deployed harnesses.

Claims: [C06](../../paper/claims.csv).

Read first: [experiments/dependency_memory/README.md](../dependency_memory/README.md).

Implementation: [experiments/dependency_memory/experiment.py](../dependency_memory/experiment.py).

Saved results: [experiments/dependency_memory/results/workflow_retention.csv](../dependency_memory/results/workflow_retention.csv); [experiments/dependency_memory/results/summary.json](../dependency_memory/results/summary.json); [experiments/dependency_memory/results/example_events.json](../dependency_memory/results/example_events.json).

# Model studies

[Catalog](../INDEX.md) · [Maintenance](../README.md)

Generated from [registry.csv](../registry.csv); original reports and frozen
contracts remain authoritative. Summaries describe the dated study scope.

Reported costs and counts are study-specific. These studies do not establish
production or native-compaction gains. Missing answers remain missing.

## guard-feedback

**Do changed input identities help a fresh reviewer repair a proposal?** — 2026-11-26 · completed

Across 46 usable first proposals, final patches passed every held-out input on 37 with failure totals, 40 with change counts and 37 with concrete newly broken inputs. Only three proposals exposed a new failure. They shared one tabulate behavior. On those three proposals the respective scores were 0, 0 and 0.

**Limits:** Six selected Python reviews, one model, nine distinct natural behaviors. Separately identified controls and one corrected memory assignment.

Claims: [C138, C139, C140, C141](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/guard_feedback_2026-11-26/REPORT.md](../dependency_memory/results/guard_feedback_2026-11-26/REPORT.md).

Implementation: [experiments/dependency_memory/guard_feedback](../dependency_memory/guard_feedback).

Protocol: [experiments/dependency_memory/guard_feedback/PROTOCOL.md](../dependency_memory/guard_feedback/PROTOCOL.md); [experiments/dependency_memory/guard_feedback/LAUNCH.md](../dependency_memory/guard_feedback/LAUNCH.md); [experiments/dependency_memory/guard_feedback/AMENDMENT.md](../dependency_memory/guard_feedback/AMENDMENT.md); [experiments/dependency_memory/guard_feedback/CONTROL.md](../dependency_memory/guard_feedback/CONTROL.md); [experiments/dependency_memory/guard_feedback/PERSISTENT.md](../dependency_memory/guard_feedback/PERSISTENT.md).

Saved results: [experiments/dependency_memory/results/guard_feedback_2026-11-26](../dependency_memory/results/guard_feedback_2026-11-26).

## retry-scale

**Which failed checks should send an agent back to the code?** — 2026-11-26 · completed

169 fresh science turns, full-track checker interventions and cross-cohort review replay measure when a remembered failure detects a bug, improves a patch or spends a redundant turn.

**Limits:** Selected recurring tasks and one fresh model alias. Real review replay narrowed to five distinct unseen methods. CI, command and native editor denominators differ.

Claims: [C132, C133, C134, C135, C136, C137](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/retry_scale_2026-11-26/REPORT.md](../dependency_memory/results/retry_scale_2026-11-26/REPORT.md); [output/pdf/agent-check-selection-2026-11-26.pdf](../../output/pdf/agent-check-selection-2026-11-26.pdf).

Implementation: [experiments/dependency_memory/retry_scale](../dependency_memory/retry_scale).

Protocol: [experiments/dependency_memory/retry_scale/PROTOCOL.md](../dependency_memory/retry_scale/PROTOCOL.md); [experiments/dependency_memory/retry_scale/LAUNCH.md](../dependency_memory/retry_scale/LAUNCH.md); [experiments/dependency_memory/retry_scale/NEXT_CHECK.md](../dependency_memory/retry_scale/NEXT_CHECK.md); [experiments/dependency_memory/retry_scale/REVIEW_REPLAY.md](../dependency_memory/retry_scale/REVIEW_REPLAY.md); [experiments/dependency_memory/retry_scale/WITNESS.md](../dependency_memory/retry_scale/WITNESS.md).

Saved results: [experiments/dependency_memory/results/retry_scale_2026-11-26](../dependency_memory/results/retry_scale_2026-11-26).

## repair-feasibility

**When should a failed check trigger another agent edit?** — 2026-11-26 · completed

A branch screen excluded 32 of 152 mutations and flagged none of 16 natural patches. A correct string patch prompted an audit of retry decisions. Across two tasks, literal equality issued two unnecessary repair calls costing 56.95 summed seconds and 8,232 tokens. The property judge still triggered repairs for both actual bugs.

**Limits:** Two selected multiple-answer tasks, one constructed graph alternative, one native model alias. All final patches passed finite checked domains. The frequency of unnecessary production retries is unknown.

Claims: [C128, C129, C130, C131](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/repair_feasibility_2026-11-26/REPORT.md](../dependency_memory/results/repair_feasibility_2026-11-26/REPORT.md); [output/pdf/agent-retry-decisions-2026-11-26.pdf](../../output/pdf/agent-retry-decisions-2026-11-26.pdf).

Implementation: [experiments/dependency_memory/repair_feasibility](../dependency_memory/repair_feasibility); [scripts/check_repair_site.py](../../scripts/check_repair_site.py); [scripts/audit_retry_gate.py](../../scripts/audit_retry_gate.py).

Protocol: [experiments/dependency_memory/repair_feasibility/PROTOCOL.md](../dependency_memory/repair_feasibility/PROTOCOL.md); [experiments/dependency_memory/repair_feasibility/LAUNCH.md](../dependency_memory/repair_feasibility/LAUNCH.md); [experiments/dependency_memory/repair_feasibility/SELECTION.md](../dependency_memory/repair_feasibility/SELECTION.md); [experiments/dependency_memory/repair_feasibility/ORACLE.md](../dependency_memory/repair_feasibility/ORACLE.md).

Saved results: [experiments/dependency_memory/results/repair_feasibility_2026-11-26](../dependency_memory/results/repair_feasibility_2026-11-26).

## review-search

**Does starting from a review or failing test improve repository search?** — 2026-11-26 · completed

On three reviews with complete comparisons, ordinary and reviewed-function search passed four of six final patches and failing-example search passed three. Guided search surfaced an outside test without improving the wider grade. A second timestamp format exposed a repair site that had lost the required type distinction.

**Limits:** Four purposively selected reviews. Two ordinary sessions on the same fourth review were unavailable. The original launch produced zero patches and is costed separately. No demonstrated general quality or time advantage.

Claims: [C125, C126, C127](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/review_search_2026-11-26/REPORT.md](../dependency_memory/results/review_search_2026-11-26/REPORT.md).

Implementation: [experiments/dependency_memory/review_search](../dependency_memory/review_search).

Protocol: [experiments/dependency_memory/review_search/PROTOCOL.md](../dependency_memory/review_search/PROTOCOL.md); [experiments/dependency_memory/review_search/LAUNCH.md](../dependency_memory/review_search/LAUNCH.md); [experiments/dependency_memory/review_search/RESTART.md](../dependency_memory/review_search/RESTART.md); [experiments/dependency_memory/review_search/NECESSITY.md](../dependency_memory/review_search/NECESSITY.md).

Saved results: [experiments/dependency_memory/results/review_search_2026-11-26](../dependency_memory/results/review_search_2026-11-26).

## review-behavior-examples

**Showing, executing and reporting one historical example** — 2026-11-25 · completed

The targeted example yielded zero first-edit primary passes on each PR. Running it flagged 32 of 33 public-passing patches. On a fixed SymPy candidate, reporting the measured failure yielded four of four public-plus-48 passes versus zero of four with expected output alone. Neither repair arm passed on Click, where restoring the parent method matched all 144 inputs.

**Limits:** Two known failure families, human-selected examples and one model. The 36 first edits and 16 second edits answer different questions. No second edit passed the entire additional grid. The Click parent reversion motivated that baseline.

Claims: [C116, C117, C118, C119, C120](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/review_examples_2026-11-25/REPORT.md](../dependency_memory/results/review_examples_2026-11-25/REPORT.md); [output/pdf/patch-handoff-research-brief.pdf](../../output/pdf/patch-handoff-research-brief.pdf).

Implementation: [experiments/dependency_memory/review_examples](../dependency_memory/review_examples).

Protocol: [experiments/dependency_memory/review_examples/PROTOCOL.md](../dependency_memory/review_examples/PROTOCOL.md); [experiments/dependency_memory/review_examples/GATE.md](../dependency_memory/review_examples/GATE.md); [experiments/dependency_memory/review_examples/RESTORE.md](../dependency_memory/review_examples/RESTORE.md); [experiments/dependency_memory/review_examples/REPAIR.md](../dependency_memory/review_examples/REPAIR.md).

Saved results: [experiments/dependency_memory/results/review_examples_2026-11-25](../dependency_memory/results/review_examples_2026-11-25).

## formatting-review-editors

**Fresh editors graded before and after the review decision** — 2026-11-24 · completed

Across 36 fresh editor calls, Click gave 6/6 decision-only, 5/6 full-thread and 2/6 withheld-message public passes. SymPy gave 6/6, 6/6 and 0/6. The actual old SymPy test favored withholding the decision, passing five of six versus zero of twelve exposed. The revised test reversed that ranking.

**Limits:** Two disputes selected in the 38-PR audit, six one-turn editors per arm on one model. The current message was selected by the investigator. Costs exclude selection. The test swap covers one named upstream test per PR.

Claims: [C113, C114, C115](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/review_transfer_2026-11-24/REPORT.md](../dependency_memory/results/review_transfer_2026-11-24/REPORT.md).

Implementation: [experiments/dependency_memory/review_transfer](../dependency_memory/review_transfer).

Protocol: [experiments/dependency_memory/review_transfer/FORMATTING.md](../dependency_memory/review_transfer/FORMATTING.md); [experiments/dependency_memory/review_transfer/GRID.md](../dependency_memory/review_transfer/GRID.md); [experiments/dependency_memory/review_transfer/GRID_FOLLOWUP.md](../dependency_memory/review_transfer/GRID_FOLLOWUP.md); [experiments/dependency_memory/review_transfer/UNIT_POWER.md](../dependency_memory/review_transfer/UNIT_POWER.md).

Saved results: [experiments/dependency_memory/results/review_transfer_2026-11-24](../dependency_memory/results/review_transfer_2026-11-24).

## networkx-review-editors

**Fresh editors at a NetworkX review decision** — 2026-11-24 · completed

The final decision yielded eight behavioral passes in eight fresh editors, versus three with the full review and zero with the final message withheld. All 24 missed the upstream exception contract. A grader-informed type and message change recovered the 11 behavioral passes. The exported first patch matched the accepted method on all 1,016 planar atlas graphs.

**Limits:** One previously selected public reversal, eight one-turn submissions per condition. Investigator selected the decision. Offline adaptations do not count as fresh successes.

Claims: [C108, C109, C110](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/review_editors_2026-11-24/REPORT.md](../dependency_memory/results/review_editors_2026-11-24/REPORT.md).

Implementation: [experiments/dependency_memory/review_editors](../dependency_memory/review_editors).

Protocol: [experiments/dependency_memory/review_editors/PROTOCOL.md](../dependency_memory/review_editors/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/review_editors_2026-11-24](../dependency_memory/results/review_editors_2026-11-24).

## trace-repair

**Tracing a failing example on fresh repair issues** — 2026-11-24 · closed-with-gaps

On nine fresh issues neither tracing nor ordinary search passed an independent grade. Both submitted code changes passed the public example and failed the upstream test. Fifteen of eighteen editor episodes lost a usable reply or usage record.

**Limits:** Historical public Python issues with a reproducible failure, one editor model and one draw per arm. Provider training exposure is unknown.

Claims: [C105](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/trace_repair_2026-11-24/REPORT.md](../dependency_memory/results/trace_repair_2026-11-24/REPORT.md).

Implementation: [experiments/dependency_memory/trace_repair](../dependency_memory/trace_repair).

Protocol: [experiments/dependency_memory/trace_repair/PROTOCOL.md](../dependency_memory/trace_repair/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/trace_repair_2026-11-24](../dependency_memory/results/trace_repair_2026-11-24).

## repair-check-pilot

**When a failing test would undo a correct repair** — 2026-11-23 · completed

Ordinary review passed 2/10 aligned repairs, versus 1/10 for either placement of a reader check. Explicitly comparing two conflicting expectations preserved a correct Rich patch 8/8 versus 1/8 and repaired an isort patch 0/8 in both conditions. All 98 calls have usage.

**Limits:** One wrong issue link was retained in the primary result and a replacement run separately. File localization was supplied. The repeated comparison selected two known issues and matched the keep-first baseline.

Claims: [C94, C95](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/repair_check_pilot_2026-11-23/REPORT.md](../dependency_memory/results/repair_check_pilot_2026-11-23/REPORT.md).

Implementation: [experiments/dependency_memory/repair_check_pilot](../dependency_memory/repair_check_pilot).

Protocol: [experiments/dependency_memory/repair_check_pilot/PROTOCOL.md](../dependency_memory/repair_check_pilot/PROTOCOL.md); [experiments/dependency_memory/repair_check_pilot/INTAKE_EXTENSION.md](../dependency_memory/repair_check_pilot/INTAKE_EXTENSION.md); [experiments/dependency_memory/repair_check_pilot/GREEN_CHECK.md](../dependency_memory/repair_check_pilot/GREEN_CHECK.md); [experiments/dependency_memory/repair_check_pilot/CONFLICT_PROTOCOL.md](../dependency_memory/repair_check_pilot/CONFLICT_PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/repair_check_pilot_2026-11-23](../dependency_memory/results/repair_check_pilot_2026-11-23).

## handoff-model

**Model decisions after two bounded coding handoffs** — 2026-11-18 · completed

All 72 metered decisions across 18 matched scenarios were correct after recovery. The plain log supported 18 reuses and the selective rule nine. Exact-key matching reproduced all 72 actions.

**Limits:** Three upstreams, authored scenarios and scripted retention. Direct truncation to two rows reproduces every final notebook. Natural issue discovery and terminal repairs were unmeasured.

Claims: [C85](../../paper/claims.csv).

Read first: [experiments/dependency_memory/results/handoff_model_2026-11-18/REPORT.md](../dependency_memory/results/handoff_model_2026-11-18/REPORT.md).

Implementation: [experiments/dependency_memory/handoff_reuse](../dependency_memory/handoff_reuse).

Protocol: [experiments/dependency_memory/handoff_reuse/ONLINE_PROTOCOL.md](../dependency_memory/handoff_reuse/ONLINE_PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/handoff_model_2026-11-18](../dependency_memory/results/handoff_model_2026-11-18).

## navigation-mcp-smoke

**One authored required-use native MCP repair smoke** — 2026-11-16 · checkpoint

Original smoke admitted once and failed in CLI configuration before a model turn; unknown usage and failed unchanged patch retained. User separately authorizes authored-required-mcp-02: it completes in 72.750 seconds with 134368 total reported tokens, exact native MCP/journal packet matching, literal source checks, and two passing 19-case trusted grades.

**Limits:** One authored prescribed-use repair, not voluntary adoption or a comparative practical-gain estimate. First failed launch remains unknown-cost. No smoke identity is retried; additional identity explicitly increases maximum combined native process allowance to 650 minutes. Provider revision, sampling seed and debit remain unknown.

Read first: [experiments/dependency_memory/navigation_mcp_smoke/README.md](../dependency_memory/navigation_mcp_smoke/README.md); [experiments/dependency_memory/results/navigation_mcp_smoke_2026-11-08/README.md](../dependency_memory/results/navigation_mcp_smoke_2026-11-08/README.md); [experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/README.md](../dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/README.md).

Implementation: [experiments/dependency_memory/navigation_mcp_smoke](../dependency_memory/navigation_mcp_smoke).

Protocol: [experiments/dependency_memory/navigation_mcp_smoke/PROTOCOL.md](../dependency_memory/navigation_mcp_smoke/PROTOCOL.md); [experiments/dependency_memory/mcp_policy_transfer/launch_2026_11_16/AMENDMENT.md](../dependency_memory/mcp_policy_transfer/launch_2026_11_16/AMENDMENT.md); [experiments/dependency_memory/mcp_policy_transfer/compatibility_2026_11_16/PROPOSAL.md](../dependency_memory/mcp_policy_transfer/compatibility_2026_11_16/PROPOSAL.md); [experiments/dependency_memory/mcp_policy_transfer/execution_2026_11_16/ADOPTION.md](../dependency_memory/mcp_policy_transfer/execution_2026_11_16/ADOPTION.md).

Saved results: [experiments/dependency_memory/results/navigation_mcp_smoke_2026-11-08](../dependency_memory/results/navigation_mcp_smoke_2026-11-08); [experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/smoke-rebuild-02](../dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/smoke-rebuild-02); [experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/compatibility-smoke-02](../dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/compatibility-smoke-02).

## mcp-policy-transfer

**Fresh optional source policies through native MCP** — 2026-11-16 · completed

All 64 native identities complete with known usage and matching independent replays of 49200 named case outcomes. Native and reader pass 12/16, cost 13/16, bundle 14/16. Bundle uses 6.508% more tokens and 6.774% more time than native; all gains over native are on one task in one repository. Joint primary and selector-use gates fail. Only one of 48 helper-enabled identities calls the helper; bundle adoption is 0/16.

**Limits:** Selected eight-task development pilot; no significance, equivalence, size-scaling or draft-0.4 theorem validation. Bundle passes the reader-only quality contrast and the cost-only efficiency contrast, neither rescuing the joint gate; no bundle/cost packets expose the evidence penalty. Approved public-only Boltons exclusions retain full trusted grading. Failed first smoke remains unknown-cost; successful second smoke is separate. Provider revision, sampling seed, debit and complete preparation wall time remain unavailable.

Read first: [research/MCP_POLICY_TRANSFER_FINDINGS_2026-11-16.md](../../research/MCP_POLICY_TRANSFER_FINDINGS_2026-11-16.md); [experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/REPORT.md](../dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/REPORT.md); [experiments/dependency_memory/mcp_policy_transfer/design_2026-11-16/PROTOCOL.md](../dependency_memory/mcp_policy_transfer/design_2026-11-16/PROTOCOL.md); [experiments/dependency_memory/mcp_policy_transfer/design_2026-11-16/LAUNCH_READINESS.md](../dependency_memory/mcp_policy_transfer/design_2026-11-16/LAUNCH_READINESS.md); [experiments/dependency_memory/results/mcp_policy_transfer_2026-11-08/README.md](../dependency_memory/results/mcp_policy_transfer_2026-11-08/README.md); [experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/README.md](../dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/README.md); [experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/LIVE_RUN.md](../dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/LIVE_RUN.md).

Implementation: [experiments/dependency_memory/mcp_policy_transfer](../dependency_memory/mcp_policy_transfer); [scripts/audit_mcp_policy_transfer.py](../../scripts/audit_mcp_policy_transfer.py).

Protocol: [experiments/dependency_memory/mcp_policy_transfer/PROTOCOL.md](../dependency_memory/mcp_policy_transfer/PROTOCOL.md); [experiments/dependency_memory/mcp_policy_transfer/INTAKE.md](../dependency_memory/mcp_policy_transfer/INTAKE.md); [experiments/dependency_memory/mcp_policy_transfer/PROMPT_TEMPLATE.md](../dependency_memory/mcp_policy_transfer/PROMPT_TEMPLATE.md); [experiments/dependency_memory/mcp_policy_transfer/design_2026-11-16/PROTOCOL.md](../dependency_memory/mcp_policy_transfer/design_2026-11-16/PROTOCOL.md); [experiments/dependency_memory/mcp_policy_transfer/design_2026-11-16/SUCCESS_CRITERIA.json](../dependency_memory/mcp_policy_transfer/design_2026-11-16/SUCCESS_CRITERIA.json); [experiments/dependency_memory/mcp_policy_transfer/design_2026-11-16/SCHEDULE.json](../dependency_memory/mcp_policy_transfer/design_2026-11-16/SCHEDULE.json); [experiments/dependency_memory/mcp_policy_transfer/launch_2026_11_16/AMENDMENT.md](../dependency_memory/mcp_policy_transfer/launch_2026_11_16/AMENDMENT.md); [experiments/dependency_memory/mcp_policy_transfer/compatibility_2026_11_16/PROPOSAL.md](../dependency_memory/mcp_policy_transfer/compatibility_2026_11_16/PROPOSAL.md); [experiments/dependency_memory/mcp_policy_transfer/execution_2026_11_16/ADOPTION.md](../dependency_memory/mcp_policy_transfer/execution_2026_11_16/ADOPTION.md); [experiments/dependency_memory/mcp_policy_transfer/execution_2026_11_16/EXECUTION_NOTES.md](../dependency_memory/mcp_policy_transfer/execution_2026_11_16/EXECUTION_NOTES.md).

Saved results: [experiments/dependency_memory/results/mcp_policy_transfer_2026-11-08](../dependency_memory/results/mcp_policy_transfer_2026-11-08); [experiments/dependency_memory/results/mcp_policy_transfer_design_2026-11-16](../dependency_memory/results/mcp_policy_transfer_design_2026-11-16); [experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16](../dependency_memory/results/mcp_policy_transfer_launch_2026-11-16).

## native-tool-transfer

**Optional source tools against an ordinary native tool baseline** — 2026-11-08 · closed-with-gaps

Frozen accounting stop after 25 admissions: 24 known completions, one 600-second timeout without usage, 23 passing patches, two failures and 39 unperformed identities. All 19 helper-enabled admissions have zero receipts. Scoped artifact audit passes. All 25 patches reconcile 52686 case outcomes, with one retained cleanup failure and one declared unchanged recheck.

**Limits:** Incomplete selected development allocation; no complete-cost or optimizer gain claim. Missing usage remains unknown; unadmitted identities are not observations. Zero helper adoption leaves the quality term unassessed. Earlier export recovery and later pytest cleanup error remain retained. Full post-stop scientific validation and paper build pass; 1428 offline IDs reconcile to 1392 passes and 36 optional-runtime skips after retained import failures.

Claims: [C80](../../paper/claims.csv).

Read first: [research/NATIVE_TOOL_TRANSFER_FINDINGS_2026-11-08.md](../../research/NATIVE_TOOL_TRANSFER_FINDINGS_2026-11-08.md); [research/NATIVE_TOOL_TRANSFER_DESIGN_2026-11-08.md](../../research/NATIVE_TOOL_TRANSFER_DESIGN_2026-11-08.md); [experiments/dependency_memory/native_tool_transfer/README.md](../dependency_memory/native_tool_transfer/README.md); [experiments/dependency_memory/results/native_tool_transfer_2026-11-08/README.md](../dependency_memory/results/native_tool_transfer_2026-11-08/README.md).

Implementation: [experiments/dependency_memory/native_tool_transfer](../dependency_memory/native_tool_transfer).

Protocol: [experiments/dependency_memory/native_tool_transfer/PROTOCOL.md](../dependency_memory/native_tool_transfer/PROTOCOL.md); [experiments/dependency_memory/results/native_tool_transfer_2026-11-08/artifact_recovery/AMENDMENT.md](../dependency_memory/results/native_tool_transfer_2026-11-08/artifact_recovery/AMENDMENT.md); [experiments/dependency_memory/results/native_tool_transfer_2026-11-08/STOP_AND_VERIFICATION.md](../dependency_memory/results/native_tool_transfer_2026-11-08/STOP_AND_VERIFICATION.md); [experiments/dependency_memory/results/native_tool_transfer_2026-11-08/REPLAY_CONTINUATION.md](../dependency_memory/results/native_tool_transfer_2026-11-08/REPLAY_CONTINUATION.md); [experiments/dependency_memory/results/native_tool_transfer_2026-11-08/POST_STOP_VALIDATION.md](../dependency_memory/results/native_tool_transfer_2026-11-08/POST_STOP_VALIDATION.md).

Saved results: [experiments/dependency_memory/results/native_tool_transfer_2026-11-08](../dependency_memory/results/native_tool_transfer_2026-11-08).

## decision-tools-fresh

**Fresh comparison of complete roots with selected support** — 2026-11-07 · completed

All 32 native identities complete: bundle passes 15/16 trusted suites versus reader 13/16, with 2.08% more reported tokens and 4.46% less agent time. All 32 saved patches independently reproduce 37408 case outcomes. All bundle reads execute selection and all captured source reads verify. The unchanged selected-cohort quality gate passes; the efficiency gate does not.

**Limits:** Eight selected task clusters with two trajectories per arm; both extra successes are TOMLKit tasks. Combined tool treatment and uncalibrated quality proxy. One read per episode; selected views are mostly full bodies. Retained sandboxed replay timeout and interrupted second grade precede verification under the original grading environment. No deployment, isolated objective-term, dollar, compaction or broad reliability claim.

Claims: [C79](../../paper/claims.csv).

Read first: [research/DECISION_TOOLS_FINDINGS_2026-11-07.md](../../research/DECISION_TOOLS_FINDINGS_2026-11-07.md); [experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/README.md](../dependency_memory/results/decision_tools_fresh_2026-11-06/README.md).

Implementation: [experiments/dependency_memory/decision_tools](../dependency_memory/decision_tools); [scripts/verify_fresh_decision_tools.py](../../scripts/verify_fresh_decision_tools.py).

Protocol: [experiments/dependency_memory/decision_tools/FRESH_PROTOCOL.md](../dependency_memory/decision_tools/FRESH_PROTOCOL.md); [experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/CONTRACTS.md](../dependency_memory/results/decision_tools_fresh_2026-11-06/CONTRACTS.md); [experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/ENVIRONMENT.md](../dependency_memory/results/decision_tools_fresh_2026-11-06/ENVIRONMENT.md).

Saved results: [experiments/dependency_memory/results/decision_tools_fresh_2026-11-06](../dependency_memory/results/decision_tools_fresh_2026-11-06).

## context-controller-v2-fresh

**Fine source views and repair-evidence controller on fresh tasks** — 2026-11-06 · closed-with-gaps

All 32 identities close: 31 native completions and one retained timeout. Both arms have 13/16 passing saved patches; all 32 patches reproduce 794304 trusted case outcomes. All 16 quality-arm reads bypass the optimizer through full detail. Actual-request replay gives identical source across modes; a separate forced-auto diagnostic changes all 32 source selections. No practical gain is established.

**Limits:** One permanent usage gap and nine-original/23-corrected runtime phases prevent a complete-accounting gain claim. Eight selected tasks, two repetitions, uncalibrated static quality proxy and no live optimizer exposure. Post hoc automatic-view byte changes and message-contract sensitivity do not establish coding benefits or replace strict scores. Source remains recoverable; server revision and billing unavailable. Earlier allocations remain closed.

Claims: [C78](../../paper/claims.csv).

Read first: [research/CONTEXT_CONTROLLER_V2_FINDINGS_2026-11-06.md](../../research/CONTEXT_CONTROLLER_V2_FINDINGS_2026-11-06.md); [experiments/dependency_memory/context_controller_v2/README.md](../dependency_memory/context_controller_v2/README.md); [experiments/dependency_memory/results/context_controller_v2_2026-11-06/README.md](../dependency_memory/results/context_controller_v2_2026-11-06/README.md).

Implementation: [experiments/dependency_memory/context_controller_v2](../dependency_memory/context_controller_v2); [scripts/quality_context_reader.py](../../scripts/quality_context_reader.py); [scripts/audit_context_controller_v2.py](../../scripts/audit_context_controller_v2.py); [scripts/replay_controller_v2_choices.py](../../scripts/replay_controller_v2_choices.py); [scripts/summarize_controller_v2_mechanisms.py](../../scripts/summarize_controller_v2_mechanisms.py); [scripts/export_context_controller_v2_report.py](../../scripts/export_context_controller_v2_report.py); [scripts/check_controller_v2_message_sensitivity.py](../../scripts/check_controller_v2_message_sensitivity.py); [scripts/diagnose_controller_v2_auto_views.py](../../scripts/diagnose_controller_v2_auto_views.py); [scripts/resume_context_controller_v2.py](../../scripts/resume_context_controller_v2.py); [scripts/replay_context_controller_v2_patches.py](../../scripts/replay_context_controller_v2_patches.py).

Protocol: [experiments/dependency_memory/context_controller_v2/PROTOCOL.md](../dependency_memory/context_controller_v2/PROTOCOL.md); [experiments/dependency_memory/context_controller_v2/MODEL.md](../dependency_memory/context_controller_v2/MODEL.md); [experiments/dependency_memory/context_controller_v2/ENVIRONMENT.md](../dependency_memory/context_controller_v2/ENVIRONMENT.md); [experiments/dependency_memory/results/context_controller_v2_2026-11-06/SENSITIVITY_PLAN.md](../dependency_memory/results/context_controller_v2_2026-11-06/SENSITIVITY_PLAN.md); [experiments/dependency_memory/results/context_controller_v2_2026-11-06/AUTO_VIEW_DIAGNOSTIC_PLAN.md](../dependency_memory/results/context_controller_v2_2026-11-06/AUTO_VIEW_DIAGNOSTIC_PLAN.md); [experiments/dependency_memory/results/context_controller_v2_2026-11-06/runtime_correction/AMENDMENT.md](../dependency_memory/results/context_controller_v2_2026-11-06/runtime_correction/AMENDMENT.md).

Saved results: [experiments/dependency_memory/results/context_controller_v2_2026-11-06](../dependency_memory/results/context_controller_v2_2026-11-06).

## context-controller-fresh

**Practical context controller on fresh Codex coding tasks** — 2026-11-06 · completed

All 24 native episodes complete. Current reader passes 6/8 trusted suites; fixed batch and adaptive each pass 5/8. Adaptive uses 18.73% more reported tokens and 13.17% more time; uncached-input-plus-output is 14.31% lower. All 24 patches and 18678 case outcomes independently replay. All narrow views are forced; fixed/adaptive source agrees on 19/24 replayed requests.

**Limits:** Selected eight-task development cohort, one episode per arm/task, prescribed initial use and Windows study environment. Uncalibrated heuristic; server revision and billing unavailable. Post hoc menu replay is not counterfactual model performance. No practical improvement or confirmatory generalization.

Claims: [C77](../../paper/claims.csv).

Read first: [research/CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md](../../research/CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md); [experiments/dependency_memory/context_controller/README.md](../dependency_memory/context_controller/README.md); [experiments/dependency_memory/results/context_controller_2026-11-06/README.md](../dependency_memory/results/context_controller_2026-11-06/README.md).

Implementation: [experiments/dependency_memory/context_controller](../dependency_memory/context_controller); [scripts/context_reader.py](../../scripts/context_reader.py); [scripts/audit_context_controller.py](../../scripts/audit_context_controller.py); [scripts/replay_controller_choices.py](../../scripts/replay_controller_choices.py); [scripts/summarize_controller_mechanisms.py](../../scripts/summarize_controller_mechanisms.py); [scripts/export_context_controller_report.py](../../scripts/export_context_controller_report.py).

Protocol: [experiments/dependency_memory/context_controller/PROTOCOL.md](../dependency_memory/context_controller/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/context_controller_2026-11-06](../dependency_memory/results/context_controller_2026-11-06).

## decision-tools-exposure

**Authored native exposure of decision-sensitive tools** — 2026-11-06 · completed

Two authored native identities complete with unchanged helpers, recorded usage, passing repairs and independent patch replay. Exact captured source and optimizer/public-test exposure pass; the planner output matches its supplied model. A Git path correction precedes all admissions.

**Limits:** Prescribed tool use and an explicitly supplied planner model. These fixtures cannot establish practical gain or fresh-task generalization. No admitted identity may be repeated.

Read first: [experiments/dependency_memory/results/decision_tools_exposure_2026-11-06/README.md](../dependency_memory/results/decision_tools_exposure_2026-11-06/README.md); [experiments/dependency_memory/decision_tools/README.md](../dependency_memory/decision_tools/README.md).

Implementation: [experiments/dependency_memory/decision_tools/exposure.py](../dependency_memory/decision_tools/exposure.py); [experiments/dependency_memory/decision_tools/test_exposure.py](../dependency_memory/decision_tools/test_exposure.py); [experiments/dependency_memory/decision_tools/exposure_resume.py](../dependency_memory/decision_tools/exposure_resume.py); [experiments/dependency_memory/decision_tools/audit_exposure.py](../dependency_memory/decision_tools/audit_exposure.py).

Protocol: [experiments/dependency_memory/decision_tools/NATIVE_EXPOSURE_PROTOCOL.md](../dependency_memory/decision_tools/NATIVE_EXPOSURE_PROTOCOL.md); [experiments/dependency_memory/results/decision_tools_exposure_2026-11-06/GIT_PATH_AMENDMENT.md](../dependency_memory/results/decision_tools_exposure_2026-11-06/GIT_PATH_AMENDMENT.md).

Saved results: [experiments/dependency_memory/results/decision_tools_exposure_2026-11-06](../dependency_memory/results/decision_tools_exposure_2026-11-06).

## codex-workflow-development

**Native Codex context-helper development pilot** — 2026-11-05 · closed-with-gaps

Fifteen native Codex development attempts: thirteen patches pass the frozen tests; two boltons treatment attempts were blocked by checkout permissions and retained. Four usable paired tasks all pass in every configuration. Optional context reports 19.22% fewer tokens and 24.47% less agent time; grouping advice reports 20.18% more tokens and 5.41% less time. No reduced view was used in the context-only arm, and no grouping command was invoked.

**Limits:** Five selected public historical tasks, one realization per configuration, GPT-5.6 Luna low. Administrative continuation only for twelve never-admitted episodes; one blocked run lacks exact client time/exit status. Temporary preview-access gap and declared test-root limits are disclosed. Helper adoption/fallbacks prevent attributing observed savings to source selection. No general, native-compaction, significance, or monetary benefit claim; larger study unperformed.

Read first: [experiments/dependency_memory/results/codex_workflow_dev_2026-11-05/README.md](../dependency_memory/results/codex_workflow_dev_2026-11-05/README.md); [experiments/dependency_memory/results/codex_workflow_dev_2026-11-05/PATCH_REVIEW.md](../dependency_memory/results/codex_workflow_dev_2026-11-05/PATCH_REVIEW.md).

Implementation: [experiments/dependency_memory/codex_workflow](../dependency_memory/codex_workflow); [scripts/export_codex_workflow_report.py](../../scripts/export_codex_workflow_report.py); [scripts/audit_codex_workflow.py](../../scripts/audit_codex_workflow.py); [scripts/continue_codex_workflow.py](../../scripts/continue_codex_workflow.py).

Protocol: [experiments/dependency_memory/codex_workflow/PROTOCOL.md](../dependency_memory/codex_workflow/PROTOCOL.md); [experiments/dependency_memory/results/codex_workflow_dev_2026-11-05/CONTINUATION.md](../dependency_memory/results/codex_workflow_dev_2026-11-05/CONTINUATION.md).

Saved results: [experiments/dependency_memory/results/codex_workflow_dev_2026-11-05](../dependency_memory/results/codex_workflow_dev_2026-11-05).

## verified-context-recovery

**Public-verifier source-context recovery** — 2026-10-23 · completed

Nine new replies recover all eight public failures, zero unknown/invalid. Including all32 observed-prefix calls: both policies16/16; total tokens188914 full-first vs150434 slice-first (20.37% lower), uncached input+output175858 vs130850 (25.59% lower). All nine new patches independently replay. Parent calibration stays failed and256 reserved requests remain unperformed.

**Limits:** Posthoc exploratory selection after both public/private outcomes were observed. Public tests alone control repair/stopping; reserved checks only score. Cannot reopen failed parent confirmation or establish equivalence or actual repository usefulness. Same selected GPT-5.6 Luna low subscription; debit and server revision unavailable.

Read first: [experiments/dependency_memory/verified_context/README.md](../dependency_memory/verified_context/README.md); [experiments/dependency_memory/results/verified_context_2026-10-23/README.md](../dependency_memory/results/verified_context_2026-10-23/README.md).

Implementation: [experiments/dependency_memory/verified_context](../dependency_memory/verified_context).

Protocol: [experiments/dependency_memory/verified_context/PROTOCOL.md](../dependency_memory/verified_context/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/verified_context_2026-10-23](../dependency_memory/results/verified_context_2026-10-23).

## repository-context

**Real repository functions with controlled bugs** — 2026-10-23 · completed

67/67 replies,0 unknown,1 invalid; full-first32/32 and sliced-first32/32. Total tokens171786 vs149468 (12.99% lower), median ratio0.81846, uncached input+output132618 vs105948 (20.11% lower). Frozen15% aggregate-token target FAILS. Every patch independently reconstructed/replayed; no public-pass/reserved-fail cases.

**Limits:** Selected related functions with authored bugs, not naturally occurring production issues. Differential conformance to frozen repository implementation, not an independent mathematical oracle or general equivalence. Same GPT-5.6 Luna low subscription; debit/server revision unavailable. Prior one-attempt gate stays failed and256 calls unperformed.

Read first: [experiments/dependency_memory/repository_context/README.md](../dependency_memory/repository_context/README.md); [experiments/dependency_memory/results/repository_context_2026-10-23/README.md](../dependency_memory/results/repository_context_2026-10-23/README.md).

Implementation: [experiments/dependency_memory/repository_context](../dependency_memory/repository_context); [scripts/audit_repository_context.py](../../scripts/audit_repository_context.py); [scripts/export_context_results.py](../../scripts/export_context_results.py).

Protocol: [experiments/dependency_memory/repository_context/PROTOCOL.md](../dependency_memory/repository_context/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/repository_context_2026-10-23](../dependency_memory/results/repository_context_2026-10-23).

## dependency-source-context

**Dependency source-context retrieval development** — 2026-10-23 · completed

Calibration32/32 replies: full12/16,slice12/16; total tokens141223 vs112895 (20.06% lower), uncached input+output132519 vs99839 (24.66% lower). Three full-only outcomes fail the frozen <=2 limit; all256 reserved requests remain unperformed. Independent reconstruction/replay confirms every grade; public tests detect all8 failed submissions (posthoc diagnostic).

**Limits:** Authored libraries from four related templates, not natural code failures or prospective real-repository evidence. Calibration gate FAILED despite a token saving; no equivalence, causal regression, novelty, native-harness or practical-usefulness claim. Full archive still exists. Actual subscription debit/server revision unavailable. Recovery is an unperformed hypothesis.

Read first: [experiments/dependency_memory/dependency_slice/README.md](../dependency_memory/dependency_slice/README.md); [experiments/dependency_memory/results/dependency_slice_v2_2026-10-23/README.md](../dependency_memory/results/dependency_slice_v2_2026-10-23/README.md); [experiments/dependency_memory/results/dependency_slice_development_2026-10-23/README.md](../dependency_memory/results/dependency_slice_development_2026-10-23/README.md); [experiments/dependency_memory/results/dependency_slice_2026-10-23/README.md](../dependency_memory/results/dependency_slice_2026-10-23/README.md).

Implementation: [experiments/dependency_memory/dependency_slice](../dependency_memory/dependency_slice); [scripts/source_context.py](../../scripts/source_context.py); [scripts/profile_source_context.py](../../scripts/profile_source_context.py); [scripts/audit_source_context_calibration.py](../../scripts/audit_source_context_calibration.py).

Protocol: [experiments/dependency_memory/dependency_slice/PROTOCOL.md](../dependency_memory/dependency_slice/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/dependency_slice_2026-10-23](../dependency_memory/results/dependency_slice_2026-10-23); [experiments/dependency_memory/results/dependency_slice_v2_2026-10-23](../dependency_memory/results/dependency_slice_v2_2026-10-23); [experiments/dependency_memory/results/dependency_slice_development_2026-10-23](../dependency_memory/results/dependency_slice_development_2026-10-23).

## batched-context

**Grouped real-function repair development comparison** — 2026-10-23 · completed

76/76 replies,0 unknown/invalid; all3 policies32/32 member suites and20/20 jobs. Serial-full34 calls/182220 tokens; batch-full21/116670; batch-selected21/99991. Combined45.13% total-token and38.64% uncached-input-plus-output reduction, median paired ratio0.51702; frozen25% engineering gate PASSES. Full-source batching35.97% saving; context adds14.30% relative to that control. Every76 patches/60 terminal artifacts independently replay.

**Limits:** Deliberate development reuse of32 hand-selected real functions with authored bugs, not a fresh task cohort or natural production failures. Static grouping/public checks do not prove arbitrary Python independence. Differential reference grading; repeated inputs and groups are not independent model trials. No novelty, population equivalence, native/deployed-harness improvement or monetary/debit claim. Earlier failed gates remain;256 original requests and literal-only plan stay unperformed.

Read first: [experiments/dependency_memory/batched_context/README.md](../dependency_memory/batched_context/README.md); [experiments/dependency_memory/results/batched_context_2026-10-23/README.md](../dependency_memory/results/batched_context_2026-10-23/README.md).

Implementation: [experiments/dependency_memory/batched_context](../dependency_memory/batched_context); [scripts/batched_source_context.py](../../scripts/batched_source_context.py); [scripts/audit_batched_context.py](../../scripts/audit_batched_context.py).

Protocol: [experiments/dependency_memory/batched_context/PROTOCOL.md](../dependency_memory/batched_context/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/batched_context_2026-10-23](../dependency_memory/results/batched_context_2026-10-23).

## natural-derivation

**Fresh natural derivation-error follow-up** — 2026-10-19 · closed-with-gaps

Completed 1,700 admissions: 1,699 replies and one preserved timeout through a documented never-admitted continuation. Initials are 461 correct/768; 306 valid mistakes receive all controls. Genuine local errors score edit 6/12 versus keep 2/12 (p=0.125), answer-only 6/12 and removal 9/12. The original 14-match primary is 8/14 versus 2/14 but includes two pre-repair known false positives and fails the 40-pair gate. Replication not confirmed; broad control p>=0.322. All receipts and full readable export verify.

**Limits:** Post-interruption timeout-handling amendment; no retries or extra tasks. One authored task family; natural model mistakes differ from natural workflows. Sparse screen coverage and two false positives; the 12-error sensitivity is non-prespecified and descriptive. Both false-positive edits also succeed, contributing two primary discordances. A review-only Unicode copy defect is preserved and reversibly audited; actor inputs and outcomes are unchanged. No native-compaction, private-reasoning, novelty or general deployed benefit.

Read first: [experiments/dependency_memory/results/natural_derivation_continuation_2026-10-19/README.md](../dependency_memory/results/natural_derivation_continuation_2026-10-19/README.md); [experiments/dependency_memory/results/natural_derivation_initials_2026-10-19/README.md](../dependency_memory/results/natural_derivation_initials_2026-10-19/README.md); [experiments/dependency_memory/results/natural_derivation_repairs_2026-10-19/README.md](../dependency_memory/results/natural_derivation_repairs_2026-10-19/README.md); [experiments/dependency_memory/natural_derivation/README.md](../dependency_memory/natural_derivation/README.md).

Implementation: [experiments/dependency_memory/natural_derivation](../dependency_memory/natural_derivation); [scripts/export_natural_derivation.py](../../scripts/export_natural_derivation.py); [scripts/validate_natural_readout.py](../../scripts/validate_natural_readout.py).

Protocol: [experiments/dependency_memory/natural_derivation/PROTOCOL.md](../dependency_memory/natural_derivation/PROTOCOL.md); [experiments/dependency_memory/natural_derivation/PROTOCOL_CONTINUATION.md](../dependency_memory/natural_derivation/PROTOCOL_CONTINUATION.md).

Saved results: [experiments/dependency_memory/results/natural_derivation_initials_2026-10-19](../dependency_memory/results/natural_derivation_initials_2026-10-19); [experiments/dependency_memory/results/natural_derivation_repairs_2026-10-19](../dependency_memory/results/natural_derivation_repairs_2026-10-19); [experiments/dependency_memory/results/natural_derivation_continuation_2026-10-19](../dependency_memory/results/natural_derivation_continuation_2026-10-19).

## inspectable-frame-probe

**Strict versus weak derivation authored-context probe** — 2026-10-19 · completed

All 192 Luna low replies are known on 48 fresh authored-context tasks. Valid versus flawed derivation scores 33/48 versus 20/48 while holding the same incorrect number fixed: +27.08 points, exact paired p=0.0191573, meeting the single frozen candidate criterion. Answer-only is 32/48 and removal 30/48; these controls are descriptive. Independent packet, counting and exact-test audits pass.

**Limits:** Targeted authored failed records after prior observations, not naturally generated failures, a representative benchmark or campaign-wide error control. One related template and unpinned provider sampling. No novelty, practical natural-error improvement, private mechanism or native-compaction claim; independent replication open.

Read first: [experiments/dependency_memory/results/frame_probe_2026-10-19/README.md](../dependency_memory/results/frame_probe_2026-10-19/README.md).

Implementation: [experiments/dependency_memory/inspectable_explanation/frame_probe.py](../dependency_memory/inspectable_explanation/frame_probe.py); [experiments/dependency_memory/inspectable_explanation/test_frame_probe.py](../dependency_memory/inspectable_explanation/test_frame_probe.py).

Protocol: [experiments/dependency_memory/inspectable_explanation/PROTOCOL_FRAME_PROBE.md](../dependency_memory/inspectable_explanation/PROTOCOL_FRAME_PROBE.md).

Saved results: [experiments/dependency_memory/results/frame_probe_2026-10-19](../dependency_memory/results/frame_probe_2026-10-19).

## inspectable-explanation

**Failed-answer versus failed-explanation retention** — 2026-10-19 · closed-with-gaps

The fixed 240-task natural-failure study completes under a disclosed administrative continuation: 636 admissions, 629 replies and seven preserved unknowns. All four contrasts fail the frozen confirmation criterion. Discovery answer-only versus removal is -28 points; confirmation is -5.56 points. All received grades and independent paired calculations pass.

**Limits:** One authored family, selected after a historical case. Two missing initials have unknown eligibility; five missing repairs remain in conservative tests. Administrative amendment follows discovery inspection. No broad benefit, equivalence, internal mechanism or native-compaction result; provider revision and subscription debit unavailable.

Read first: [experiments/dependency_memory/results/explanation_ablation_continuation_2026-10-19/README.md](../dependency_memory/results/explanation_ablation_continuation_2026-10-19/README.md); [experiments/dependency_memory/results/explanation_ablation_2026-10-19/README.md](../dependency_memory/results/explanation_ablation_2026-10-19/README.md); [experiments/dependency_memory/inspectable_explanation/README.md](../dependency_memory/inspectable_explanation/README.md).

Implementation: [experiments/dependency_memory/inspectable_explanation](../dependency_memory/inspectable_explanation).

Protocol: [experiments/dependency_memory/inspectable_explanation/PROTOCOL.md](../dependency_memory/inspectable_explanation/PROTOCOL.md); [experiments/dependency_memory/inspectable_explanation/PROTOCOL_CONTINUATION.md](../dependency_memory/inspectable_explanation/PROTOCOL_CONTINUATION.md).

Saved results: [experiments/dependency_memory/results/explanation_ablation_2026-10-19](../dependency_memory/results/explanation_ablation_2026-10-19); [experiments/dependency_memory/results/explanation_ablation_continuation_2026-10-19](../dependency_memory/results/explanation_ablation_continuation_2026-10-19).

## inspectable-repair

**Inspectable GPT-5.5 repair lab** — 2026-10-16 · closed-with-gaps

Local GPT-5.5 experiment environment and replay dashboard implemented. The frozen 24-task pilot stopped on its first provider error: one admitted request remains unknown; no usable model answer and 23 unsent initial tasks. Six synthetic client probes and offline evidence replay pass.

**Limits:** GPT-5.5 absent from signed-in catalog; explicit session acceptance did not establish serving. No accuracy or repair effect is measurable. Exact provider revision and charges unavailable. Older studies have report views; full replay supports the new format.

Read first: [experiments/dependency_memory/results/inspectable_gpt55_2026-10-16/README.md](../dependency_memory/results/inspectable_gpt55_2026-10-16/README.md); [experiments/dependency_memory/inspectable_repair/README.md](../dependency_memory/inspectable_repair/README.md).

Implementation: [experiments/dependency_memory/inspectable_repair](../dependency_memory/inspectable_repair).

Protocol: [experiments/dependency_memory/inspectable_repair/PROTOCOL.md](../dependency_memory/inspectable_repair/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/inspectable_gpt55_2026-10-16](../dependency_memory/results/inspectable_gpt55_2026-10-16).

## inspectable-math-v1

**Math and abstract reasoning ladder** — 2026-10-16 · closed-with-gaps

The fixed 24-task math ladder records 12/23 correct received initials, one unknown, and 46 admissions across two disjoint phases. Core scores 5/7, Stretch 4/8 and Challenge 3/8. Eleven errors yield keep 4/11 and remove 3/11. Independent prompt-derived audits agree on all 45 received grades; local replay exposes every output.

**Limits:** Development design follows the earlier simple pilot. One account-read interruption remains unknown; only never-admitted tasks were continued after a disclosed amendment. Family difficulty is uneven, cells contain two authored tasks, and 11 selected failures establish no general repair effect. Provider revision and actual subscription debit unavailable.

Read first: [experiments/dependency_memory/results/inspectable_math_v1_continuation_2026-10-16/README.md](../dependency_memory/results/inspectable_math_v1_continuation_2026-10-16/README.md); [experiments/dependency_memory/results/inspectable_math_v1_2026-10-16/README.md](../dependency_memory/results/inspectable_math_v1_2026-10-16/README.md); [experiments/dependency_memory/inspectable_repair/README.md](../dependency_memory/inspectable_repair/README.md).

Implementation: [experiments/dependency_memory/inspectable_repair](../dependency_memory/inspectable_repair).

Protocol: [experiments/dependency_memory/inspectable_repair/PROTOCOL_MATH.md](../dependency_memory/inspectable_repair/PROTOCOL_MATH.md); [experiments/dependency_memory/inspectable_repair/PROTOCOL_MATH_CONTINUATION.md](../dependency_memory/inspectable_repair/PROTOCOL_MATH_CONTINUATION.md).

Saved results: [experiments/dependency_memory/results/inspectable_math_v1_2026-10-16](../dependency_memory/results/inspectable_math_v1_2026-10-16); [experiments/dependency_memory/results/inspectable_math_v1_continuation_2026-10-16](../dependency_memory/results/inspectable_math_v1_continuation_2026-10-16).

## inspectable-math-repeats

**Repeated repairs of fixed math failures** — 2026-10-16 · completed

All 204 fresh GPT-5.6 Luna low responses completed for six keep/remove pairs per 17 original failures. Modular counting ties at 40/84 per arm; rotational colorings favor keeping 17/18 versus 12/18. All 204 grades independently verified. Original observations stay separate; dashboard exposes each repeat and original-task summaries.

**Limits:** Exploratory family selection after observed contrasts; 14 modular and only three rotational originals with fixed failed attempts. Repeats are not independent new problems. The modular family advantage does not repeat; rotational benefit is conditional on these three failures. No pooled independent-pair p-value, native-compaction or new-task generalization claim.

Read first: [experiments/dependency_memory/results/inspectable_math_repeats_2026-10-16/README.md](../dependency_memory/results/inspectable_math_repeats_2026-10-16/README.md); [experiments/dependency_memory/inspectable_math_repeats/README.md](../dependency_memory/inspectable_math_repeats/README.md).

Implementation: [experiments/dependency_memory/inspectable_math_repeats](../dependency_memory/inspectable_math_repeats).

Protocol: [experiments/dependency_memory/inspectable_math_repeats/PROTOCOL.md](../dependency_memory/inspectable_math_repeats/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/inspectable_math_repeats_2026-10-16](../dependency_memory/results/inspectable_math_repeats_2026-10-16).

## inspectable-math-batch

**Larger paired text-only mathematics batch** — 2026-10-16 · completed

The fixed 120-task GPT-5.6 Luna low batch completed 230 received responses with no unknowns. Initial accuracy 65/120. Fifty-five failures yield keep 17/55 and remove 20/55; nine keep-only versus twelve remove-only wins, exact paired p=0.663624. No clear retention advantage. All 230 grades independently verified; local dashboard provides comparison and replay.

**Limits:** Exploratory authored expansion after pilot inspection; related templates and conditional failure selection limit generalization. Family difficulty is uneven, with paths contributing 29/55 failures. Prior cohorts are not pooled. Immutable provider revision and actual subscription debit unavailable; no equivalence or native-compaction claim.

Read first: [experiments/dependency_memory/results/inspectable_math_batch_2026-10-16/README.md](../dependency_memory/results/inspectable_math_batch_2026-10-16/README.md); [research/MATH_REPAIR_BREAKDOWN_2026-10-16.md](../../research/MATH_REPAIR_BREAKDOWN_2026-10-16.md); [experiments/dependency_memory/inspectable_math_batch/README.md](../dependency_memory/inspectable_math_batch/README.md).

Implementation: [experiments/dependency_memory/inspectable_math_batch](../dependency_memory/inspectable_math_batch).

Protocol: [experiments/dependency_memory/inspectable_math_batch/PROTOCOL.md](../dependency_memory/inspectable_math_batch/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/inspectable_math_batch_2026-10-16](../dependency_memory/results/inspectable_math_batch_2026-10-16).

## inspectable-luna56-low

**Inspectable GPT-5.6 Luna low pilot** — 2026-10-16 · completed

The fixed 24-task GPT-5.6 Luna low pilot completes 30 received calls with zero unknowns. Initial accuracy is 21/24; three eligible mistakes yield keep 3/3 and remove 2/3, with one keep-only success and two ties. All receipts and prompt-derived grades agree; replay is available locally.

**Limits:** Three related authored failure pairs are descriptive, not a general effect. Both tasks and model/effort differ from older Luna 6 medium studies. Provider revision and actual subscription debit unavailable. The stopped GPT-5.5 attempt and synthetic fixture remain separate.

Read first: [experiments/dependency_memory/results/inspectable_luna56_low_2026-10-16/README.md](../dependency_memory/results/inspectable_luna56_low_2026-10-16/README.md).

Implementation: [experiments/dependency_memory/inspectable_repair](../dependency_memory/inspectable_repair).

Protocol: [experiments/dependency_memory/inspectable_repair/PROTOCOL_LUNA56.md](../dependency_memory/inspectable_repair/PROTOCOL_LUNA56.md).

Saved results: [experiments/dependency_memory/results/inspectable_luna56_low_2026-10-16](../dependency_memory/results/inspectable_luna56_low_2026-10-16).

## rollback-patch-v9

**Fact-preserving patch rollback factorial** — 2026-10-13 · completed

The frozen 16-task control calibration completed 16 known model calls, zero unknowns: all initial patches passed public and private tests. Zero eligible natural failures; the main-study gate stays closed. Independent reconstruction and Docker replay pass. No factorial rollback outcomes were observed.

**Limits:** Calibration ceiling, not evidence for or against rollback. Four authored families. Visible patch deletion with workspace restoration held constant; private reasoning is not manipulated. Model revision and actual subscription debit are unavailable.

Read first: [experiments/dependency_memory/results/rollback_patch_v9_2026-10-13/README.md](../dependency_memory/results/rollback_patch_v9_2026-10-13/README.md).

Implementation: [experiments/dependency_memory/rollback_patch_v9](../dependency_memory/rollback_patch_v9).

Protocol: [experiments/dependency_memory/rollback_patch_v9/PROTOCOL.md](../dependency_memory/rollback_patch_v9/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_patch_v9_2026-10-13](../dependency_memory/results/rollback_patch_v9_2026-10-13).

## rollback-patch-v11

**Exploratory patch deletion and lesson factorial** — 2026-10-13 · completed

The fixed 256-task exploratory cohort completed all 1280 dispositions in two phases: 417 admissions, 408 received, nine preserved unknowns. Twenty-eight eligible substantial failed patches; known terminal correctness K0=27/27 (+1 missing), R0=27/27 (+1 missing), KL=28/28, RL=27/28. No observed terminal-success benefit from deletion; strong repair ceiling. Independent arithmetic, missingness reconciliation and all-response isolated replay pass. The sole failed repair reintroduced refund handling already fixed in its initial patch. Offline checkpoint comparison identifies 158 newly passing component instances on the 24 saved tests; matched first-repair regressions are K0/R0=0/6 and KL/RL=0/7.

**Limits:** Unplanned follow-up after a failed control-only gate. An internal quota-check RPC interrupted phase zero; a frozen amendment completed only unsent original work. The inherited global stop permanently fails the isolated-content interpretation gate. Seven unknown initial outcomes and two missing repair outcomes remain missing. Related authored tasks, categorical lessons, three-attempt ceiling; no general equivalence or private-reasoning claim.

Read first: [experiments/dependency_memory/results/rollback_patch_v11_2026-10-13/README.md](../dependency_memory/results/rollback_patch_v11_2026-10-13/README.md).

Implementation: [experiments/dependency_memory/rollback_patch_v11](../dependency_memory/rollback_patch_v11); [experiments/dependency_memory/__init__.py](../dependency_memory/__init__.py); [experiments/dependency_memory/rollback_patch_v11_resume](../dependency_memory/rollback_patch_v11_resume); [scripts/audit_patch_factorial_results.py](../../scripts/audit_patch_factorial_results.py); [scripts/inspect_patch_component_progress.py](../../scripts/inspect_patch_component_progress.py); [scripts/test_inspect_patch_component_progress.py](../../scripts/test_inspect_patch_component_progress.py); [scripts/inspect_patch_base_progress.py](../../scripts/inspect_patch_base_progress.py); [scripts/test_inspect_patch_base_progress.py](../../scripts/test_inspect_patch_base_progress.py).

Protocol: [experiments/dependency_memory/rollback_patch_v11/PROTOCOL.md](../dependency_memory/rollback_patch_v11/PROTOCOL.md); [experiments/dependency_memory/rollback_patch_v11_resume/PROTOCOL.md](../dependency_memory/rollback_patch_v11_resume/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_patch_v11_2026-10-13](../dependency_memory/results/rollback_patch_v11_2026-10-13).

## rollback-patch-v10

**Composite fact-preserving patch rollback factorial** — 2026-10-13 · completed

The 16-task composite calibration completed 22 known calls with no unknowns or capacity stops. Thirteen initial patches passed public/private tests; three substantial failed patches each repaired on the first K0 continuation. All lessons valid and independent replay passes. The original four-failure gate fails (3<4), and its main allocation remains closed. No deletion or lesson-arm outcomes observed.

**Limits:** Control-only task development, no factorial effect evidence. The three observed errors concern dependency resolution despite different leading-family labels. All task facts are preserved; the actual failed diffs contain useful partial work as well as defects. Source and failed gate preserved.

Read first: [experiments/dependency_memory/results/rollback_patch_v10_2026-10-13/README.md](../dependency_memory/results/rollback_patch_v10_2026-10-13/README.md).

Implementation: [experiments/dependency_memory/rollback_patch_v10](../dependency_memory/rollback_patch_v10).

Protocol: [experiments/dependency_memory/rollback_patch_v10/PROTOCOL.md](../dependency_memory/rollback_patch_v10/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_patch_v10_2026-10-13](../dependency_memory/results/rollback_patch_v10_2026-10-13).

## rollback-parallel-v8

**Parallel rollback runner efficiency development** — 2026-10-13 · completed

The fixed 64-call ABBA throughput probe completes without unknowns: pooled time is 71.802 seconds with eight workers versus 52.879 with sixteen, a descriptive 26.36% reduction. The pipelined 24-task pilot completes 135 known calls and one preserved unknown in 287.14 seconds; peak concurrency is sixteen, with 49 continuation admissions before the last prefix completion. Frozen-source replay passes; all 902 test IDs are covered, with 893 passes and nine optional Docker skips. Hash allocation falls from 334.1 MB to 1.05 MB.

**Limits:** Engineering development under the unchanged v7 scientific intervention. Pilot K=11/19 and R=8/19 are descriptive, not confirmation; shared lessons can retain failed answers. Repeated prompts, cache, generated lengths, provider/order effects and concurrent offline host load limit causal throughput interpretation. Thirty-two workers are tested offline only; no 64-worker live claim. Actual subscription debit is unavailable.

Read first: [experiments/dependency_memory/results/rollback_parallel_v8_2026-10-13/README.md](../dependency_memory/results/rollback_parallel_v8_2026-10-13/README.md).

Implementation: [experiments/dependency_memory/rollback_parallel_v8](../dependency_memory/rollback_parallel_v8); [scripts/run_offline_tests_parallel.py](../../scripts/run_offline_tests_parallel.py).

Protocol: [experiments/dependency_memory/rollback_parallel_v8/PROTOCOL.md](../dependency_memory/rollback_parallel_v8/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_parallel_v8_2026-10-13](../dependency_memory/results/rollback_parallel_v8_2026-10-13).

## rollback-checkpoint-v7

**Matched checkpoint rollback development pilot** — 2026-10-13 · completed

Fixed 24-task development pilot yields 16 complete naturally failed prefix pairs: K=10/16, R=8/16, three K-only and one R-only success. R minus K is -12.5 percentage points; descriptive bootstrap interval [-37.5,+12.5], exact paired p=0.625. All 130 calls are known; peak concurrency eight. Frozen-source replay and 114 independent action grades pass.

**Limits:** One authored family; conditional small pilot establishes neither benefit nor equivalence. Public evidence is preserved, but 15/16 shared lessons repeat the failed balance vector. Only one short visible record is removed; private reasoning is not manipulated. Cross-study differences from v6 are not a causal repair estimate. Client helper observability is limited; one-generation isolation and empty MCP inventory are audited. Post hoc recovery recount: immediate K=13/16 and R=10/16; eventual same-stage repair is 14/16 each. The shared failure spends the sole spare action; terminal failure is not equivalent to unavailable facts.

Read first: [experiments/dependency_memory/results/rollback_checkpoint_v7_2026-10-12/LIVE_PILOT.md](../dependency_memory/results/rollback_checkpoint_v7_2026-10-12/LIVE_PILOT.md); [experiments/dependency_memory/results/rollback_checkpoint_v7_2026-10-12/README.md](../dependency_memory/results/rollback_checkpoint_v7_2026-10-12/README.md); [research/ROLLBACK_INFORMATION_BOUNDARY_2026-10-13.md](../../research/ROLLBACK_INFORMATION_BOUNDARY_2026-10-13.md).

Implementation: [experiments/dependency_memory/rollback_checkpoint_v7](../dependency_memory/rollback_checkpoint_v7); [scripts/inspect_rollback_information.py](../../scripts/inspect_rollback_information.py).

Protocol: [experiments/dependency_memory/rollback_checkpoint_v7/PROTOCOL.md](../dependency_memory/rollback_checkpoint_v7/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_checkpoint_v7_2026-10-12](../dependency_memory/results/rollback_checkpoint_v7_2026-10-12).

## rollback-challenge-v6-four-actions-confirmation

**V6 fixed four-action rollback confirmation** — 2026-10-10 · completed

The fixed 260-task comparison finishes all 520 episodes with 2496 known calls and eight unknowns. K solves 122/254 known tasks (48.03 percent), R 64/258 (24.81 percent). Among 252 complete pairs, K alone succeeds on 87 and R alone on 29. The prespecified worst-completion exact paired p-value is 2.4820775e-7; R minus K lies between -24.62 and -21.54 percentage points across every missing-score completion. Replay passes.

**Limits:** One authored ledger family and this whole rollback policy; no new-family or deployed-harness generalization. The effect bounds describe missing outcomes, not population confidence intervals. The original engine report suppresses confirmatory p with missing scores; the prospective amendment is reported separately. R clears earlier requirement packets as well as failed trials; the lesson can retain parts of either. No interim effect checks, sample extension, missing-score imputation or unknown retry.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_confirmation_2026-10-09/LIVE_RUN.md](../dependency_memory/results/rollback_challenge_v6_four_actions_confirmation_2026-10-09/LIVE_RUN.md); [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_confirmation_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_four_actions_confirmation_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_confirmation_2026-10-09](../dependency_memory/results/rollback_challenge_v6_four_actions_confirmation_2026-10-09).

## rollback-development-v5

**Staged rollback development v5** — 2026-10-09 · completed

User-authorized continuation finishes all 768 job dispositions on the same 48 tasks: 2124 metered completions (eight excluded calibration) and four retained unknowns; no global stop or repeated identity. All R minus K quality means are zero: policy has 46 complete pairs (45 successes each; one R-only, one K-only, 44 ties), memory has 48 all-success pairs, and mechanism has three all-success pairs. Policy descriptive interval is [-6.52,+6.52] pp and fixed-denominator bounds are [-2.08,+2.08] pp. All twelve K/F calibration cells exceed the 40-75% target; the cohort has a strong ceiling. Independent cumulative replay/regrading reconciles every admitted call and disposition; all 754 distinct repository tests have passing results after two exact Windows rechecks, with nine Docker tests, full scientific validation and paper assembly passing.

**Limits:** Failure handling and timing were amended after observations; original evidence and unknown reservation remain intact. Three eligible prefixes are below the six-pair interval threshold. A zero memory bootstrap interval reflects only observed all-success ties and is not equivalence. Marginal known rates approach 98-100%, and long controls usually use eight actions with only about 2-3 KB median raw history, limiting sensitivity. Four constructed families and reused tracks do not support family-generalization, deployed-harness or native-compaction claims. Known usage is 44.6089585 planning credits plus 16.900 unresolved reservations; actual charges, immutable provider revision and sampling seed are unavailable. Harder-task calibration and human semantic ratings remain unperformed.

Read first: [research/ROLLBACK_STAGED_CONTINUATION_2026-10-09.md](../../research/ROLLBACK_STAGED_CONTINUATION_2026-10-09.md); [experiments/dependency_memory/results/rollback_development_v5_continuation_2026-10-08/LIVE_RUN.md](../dependency_memory/results/rollback_development_v5_continuation_2026-10-08/LIVE_RUN.md); [research/ROLLBACK_STAGED_DEVELOPMENT_2026-10-08.md](../../research/ROLLBACK_STAGED_DEVELOPMENT_2026-10-08.md); [experiments/dependency_memory/results/rollback_development_v5_2026-10-08/LIVE_RUN.md](../dependency_memory/results/rollback_development_v5_2026-10-08/LIVE_RUN.md); [experiments/dependency_memory/rollback_development_v5/README.md](../dependency_memory/rollback_development_v5/README.md); [experiments/dependency_memory/results/rollback_development_v5_2026-10-08/README.md](../dependency_memory/results/rollback_development_v5_2026-10-08/README.md); [experiments/dependency_memory/rollback_development_v5_continuation/README.md](../dependency_memory/rollback_development_v5_continuation/README.md); [experiments/dependency_memory/results/rollback_development_v5_continuation_2026-10-08/README.md](../dependency_memory/results/rollback_development_v5_continuation_2026-10-08/README.md).

Implementation: [experiments/dependency_memory/rollback_development_v5](../dependency_memory/rollback_development_v5); [experiments/dependency_memory/rollback_development_v5_continuation](../dependency_memory/rollback_development_v5_continuation).

Protocol: [experiments/dependency_memory/rollback_development_v5/PROTOCOL.md](../dependency_memory/rollback_development_v5/PROTOCOL.md); [experiments/dependency_memory/rollback_development_v5_continuation/PROTOCOL.md](../dependency_memory/rollback_development_v5_continuation/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_development_v5_2026-10-08](../dependency_memory/results/rollback_development_v5_2026-10-08); [experiments/dependency_memory/results/rollback_development_v5_continuation_2026-10-08](../dependency_memory/results/rollback_development_v5_continuation_2026-10-08).

## rollback-challenge-v6-validation

**V6 independent revision-ledger validation** — 2026-10-09 · completed

Independent validation completes all 32 K/F episodes with 190 known calls, no unknowns and passing replay. K solves 3/16 (18.75 percent), F solves 7/16 (43.75 percent). All 16 K episodes have public mismatches, with no malformed or capacity failures. Twelve of thirteen K failures pass two stages before exhausting five actions. The frozen validation gate fails; no confirmation is allowed from this selection.

**Limits:** Small development validation, no R outcomes or rollback-effect estimate. The earlier 2/4 K screen did not reproduce the required intermediate rate. Preserve this failed gate; the separately frozen six-action screen uses new tasks and cannot reclassify it.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_validation_2026-10-09/LIVE_VALIDATION.md](../dependency_memory/results/rollback_challenge_v6_validation_2026-10-09/LIVE_VALIDATION.md); [experiments/dependency_memory/results/rollback_challenge_v6_validation_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_validation_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_validation_2026-10-09](../dependency_memory/results/rollback_challenge_v6_validation_2026-10-09).

## rollback-challenge-v6-six-actions

**V6 six-action ledger calibration** — 2026-10-09 · completed

The eight-task six-action screen finishes 16 episodes with 103 known calls and one unknown admission. K solves 2/8; F solves 5/7 known, with fixed-denominator bounds 5/8 to 6/8. Its frozen complete-outcome gate nominates no cells. Current-source and historical-snapshot replay pass with the unknown preserved.

**Limits:** No R observations or rollback-effect estimate. The larger action budget did not establish intermediate K difficulty on this small new cohort. Preserve the empty original selection; new size profiles or missingness gates cannot retrospectively reclassify it.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_six_actions_2026-10-09/LIVE_SCREEN.md](../dependency_memory/results/rollback_challenge_v6_six_actions_2026-10-09/LIVE_SCREEN.md); [experiments/dependency_memory/results/rollback_challenge_v6_six_actions_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_six_actions_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_six_actions_2026-10-09](../dependency_memory/results/rollback_challenge_v6_six_actions_2026-10-09).

## rollback-challenge-v6-intermediate34-validation

**V6 independent thirty-four-transaction validation** — 2026-10-09 · completed

Independent validation finishes all 32 episodes with 181 known calls and no unknowns. K solves 5/16 (31.25 percent), F 9/16 (56.25 percent). All 16 K episodes and 12 F episodes have public mismatches, with no malformed-record or capacity failures. Independent replay passes; the frozen K lower-bound gate fails.

**Limits:** Control-only development validation; no R outcome or rollback-effect estimate. The whole selected cell fails and cannot advance to confirmation. Preserve all outcomes and the original gate; later action-allowance designs use new tasks.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_intermediate34_validation_2026-10-09/LIVE_VALIDATION.md](../dependency_memory/results/rollback_challenge_v6_intermediate34_validation_2026-10-09/LIVE_VALIDATION.md); [experiments/dependency_memory/results/rollback_challenge_v6_intermediate34_validation_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_intermediate34_validation_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_intermediate34_validation_2026-10-09](../dependency_memory/results/rollback_challenge_v6_intermediate34_validation_2026-10-09).

## rollback-challenge-v6-intermediate34

**V6 thirty-four-transaction ledger calibration** — 2026-10-09 · completed

The eight-task 34-transaction screen finishes with K=3/8 and F=5/8. All 88 calls are known, with no capacity or malformed-record failure; independent replay passes. Seven episodes in each arm have public mismatches. Its frozen gate nominates the intermediate-profile level-3 ledger for independent validation.

**Limits:** Small control-only screen with wide uncertainty; K point success is below the later 40 percent validation minimum. No R outcomes or rollback-effect estimate. The full selected cell must validate independently; no guarantee of significance.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_intermediate34_2026-10-09/LIVE_SCREEN.md](../dependency_memory/results/rollback_challenge_v6_intermediate34_2026-10-09/LIVE_SCREEN.md); [experiments/dependency_memory/results/rollback_challenge_v6_intermediate34_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_intermediate34_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_intermediate34_2026-10-09](../dependency_memory/results/rollback_challenge_v6_intermediate34_2026-10-09).

## rollback-challenge-v6-intermediate

**V6 intermediate ledger calibration with bounded missing controls** — 2026-10-09 · completed

The eight-task 28-transaction/six-account screen reaches K=F=8/8. All 68 calls are known and independent replay passes. Six K and three F episodes have public mismatches before success. Its frozen gate nominates no cell because K exceeds the 85 percent upper bound.

**Limits:** Small control-only cohort; eight successes do not prove population saturation. No R outcomes or rollback-effect estimate. The new size profile differs from earlier tasks; this is not a paired size-effect experiment. The negative gate remains closed.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_intermediate_2026-10-09/LIVE_SCREEN.md](../dependency_memory/results/rollback_challenge_v6_intermediate_2026-10-09/LIVE_SCREEN.md); [experiments/dependency_memory/results/rollback_challenge_v6_intermediate_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_intermediate_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_intermediate_2026-10-09](../dependency_memory/results/rollback_challenge_v6_intermediate_2026-10-09).

## rollback-challenge-v6-headroom

**V6 retained-history difficulty screen** — 2026-10-09 · completed

The 24-task K/F screen completes 48 episodes with 317 known calls and no unknowns. Ledger level 2 qualifies with K=2/4, F=2/4 and public mismatches in all four K episodes; the other five cells are too hard. The selected cell also meets the original stricter fresh-control upper bound. Independent live replay passes. All 37 package tests, 2304 independent task checks and 216-response offline replay pass.

**Limits:** Control-informed design adaptation before any R outcome; earlier empty selections are preserved. Four tasks per cell provide calibration only. Sixteen new validation tasks are running; a fixed-size confirmation remains conditional on passing the whole-cell gate. No rollback-effect estimate or significance claim.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_headroom_2026-10-09/LIVE_SCREEN.md](../dependency_memory/results/rollback_challenge_v6_headroom_2026-10-09/LIVE_SCREEN.md); [experiments/dependency_memory/results/rollback_challenge_v6_headroom_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_headroom_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_headroom_2026-10-09](../dependency_memory/results/rollback_challenge_v6_headroom_2026-10-09).

## rollback-challenge-v6-four-actions-validation

**V6 independent four-action ledger validation** — 2026-10-09 · completed

Independent validation qualifies with K=9/16 and F=12/16. All 130 calls are known and replayed, with no capacity or malformed-record failures. Thirteen K episodes and seven F episodes have public mismatches. The whole selected cell passes its frozen gate.

**Limits:** Sixteen-task control validation establishes measured headroom, not stable population rates or a rollback effect. No R arm is present. All prior failed gates remain closed; confirmation uses new tasks and a fixed sample.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_validation_2026-10-09/LIVE_VALIDATION.md](../dependency_memory/results/rollback_challenge_v6_four_actions_validation_2026-10-09/LIVE_VALIDATION.md); [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_validation_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_four_actions_validation_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_validation_2026-10-09](../dependency_memory/results/rollback_challenge_v6_four_actions_validation_2026-10-09).

## rollback-challenge-v6-four-actions

**V6 four-action intermediate-ledger calibration** — 2026-10-09 · completed

The eight-task four-action screen qualifies with K=5/8 and F=7/8. All 60 calls are known and replayed, with no malformed-record or capacity failures. Five K and two F episodes have public mismatches. Its frozen selection nominates intermediate-profile level-2 ledgers for independent validation.

**Limits:** Small control-only screen with wide uncertainty; no R outcomes or rollback-effect estimate. The earlier timing diagnostic is not causal evidence for this new action allowance. The whole setting must independently validate before a fixed-size comparison.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_2026-10-09/LIVE_SCREEN.md](../dependency_memory/results/rollback_challenge_v6_four_actions_2026-10-09/LIVE_SCREEN.md); [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_four_actions_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_four_actions_2026-10-09](../dependency_memory/results/rollback_challenge_v6_four_actions_2026-10-09).

## rollback-challenge-v6-candidates

**V6 candidate-required development screen** — 2026-10-09 · completed

The six-task candidate-required K/F screen finishes all 12 episodes with 56 metered calls and no unknowns. K solves 5/6 and F 4/6; all 49 actions submit candidates. No cell passes the original gate: bitvector level 1 is at ceiling, grid level 2 has K ceiling/F floor, and ledger level 2 has K=1/2 but F=2/2. Current and historical-source replay pass.

**Limits:** Two tasks per cell; new tasks/provider draws prevent a causal estimate of the response-interface change. Preserve the empty original selection. No R outcomes or significance claim. A separately frozen control-informed design will permit F ceiling while retaining K headroom, followed by new-seed validation.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_candidates_2026-10-09/LIVE_SCREEN.md](../dependency_memory/results/rollback_challenge_v6_candidates_2026-10-09/LIVE_SCREEN.md); [experiments/dependency_memory/results/rollback_challenge_v6_candidates_2026-10-09/README.md](../dependency_memory/results/rollback_challenge_v6_candidates_2026-10-09/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_candidates_2026-10-09](../dependency_memory/results/rollback_challenge_v6_candidates_2026-10-09).

## rollback-challenge-v6

**Rollback challenge v6 difficulty screen** — 2026-10-09 · completed

The authorized 18-task K/F screen finishes 36 episode dispositions with 161 metered responses and four retained unknowns, using 165 of 252 allowed admissions. Both arms solve 6/16 known episodes. All 20 known failures exhaust the action cap; 17 have no public mismatch, and 92 of 154 received actions defer a candidate. No cell passes the frozen selection gate. No malformed-record or context-capacity failures are observed. Independent replay validates every received call, outcome and accounting record.

**Limits:** Two tasks per cell and four missing episode scores; no qualifying recovery distribution, no R outcomes, and no rollback-effect or significance claim. The response interface permits deferral without checker feedback. Later candidate-required screens are separately registered; the closed initial allocation cannot be extended. Original source snapshots and negative calibration results remain intact.

Read first: [experiments/dependency_memory/results/rollback_challenge_v6_2026-10-09/LIVE_SCREEN.md](../dependency_memory/results/rollback_challenge_v6_2026-10-09/LIVE_SCREEN.md); [research/ROLLBACK_CHALLENGE_PREPARATION_2026-10-09.md](../../research/ROLLBACK_CHALLENGE_PREPARATION_2026-10-09.md); [experiments/dependency_memory/rollback_challenge_v6/README.md](../dependency_memory/rollback_challenge_v6/README.md).

Implementation: [experiments/dependency_memory/rollback_challenge_v6](../dependency_memory/rollback_challenge_v6).

Protocol: [experiments/dependency_memory/rollback_challenge_v6/PROTOCOL.md](../dependency_memory/rollback_challenge_v6/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_challenge_v6_2026-10-09](../dependency_memory/results/rollback_challenge_v6_2026-10-09).

## rollback-subscription

**Rollback subscription adapter and E1 calibration** — 2026-10-08 · completed

All eight live GPT-6 Luna medium subscription E1 requests completed with valid formats and complete metering; both terminal answers passed grading. Nineteen offline adapter tests and ten installed-client unauthenticated localhost probes pass. Calculated usage is 0.0727825 planning credits; the archive verifies 45 source bindings and 32 evidence files.

**Limits:** E1 fixtures are excluded from study cohorts. Later authored-source engineering runs are cataloged separately. No configurable 16384-token output cap or immutable server revision is established. Planning credits are not actual charges. Original LiveCodeBench source/reference gates remain open; no historical allocation is reopened.

Read first: [research/ROLLBACK_SUBSCRIPTION_2026-10-08.md](../../research/ROLLBACK_SUBSCRIPTION_2026-10-08.md); [experiments/dependency_memory/rollback_pilot/subscription/README.md](../dependency_memory/rollback_pilot/subscription/README.md).

Implementation: [experiments/dependency_memory/rollback_pilot/subscription](../dependency_memory/rollback_pilot/subscription).

Protocol: [experiments/dependency_memory/rollback_pilot/subscription/CONTRACT.md](../dependency_memory/rollback_pilot/subscription/CONTRACT.md).

Saved results: [experiments/dependency_memory/results/rollback_subscription_2026-10-08](../dependency_memory/results/rollback_subscription_2026-10-08).

## rollback-recovery-v3

**Harder-task rollback development study** — 2026-10-08 · closed-with-gaps

Thirteen of 64 fixed tasks start before an unknown terminal ProtocolError stops the study. Five complete math pairs give K=9/10 and R=9/10 with one benefit, one drawback and three ties; six coding candidates pass retained suites. All 709 tests, full scientific validation and independent archive/Docker regrading pass. There are 86 completed generations including calibration and one unknown dispatch.

**Limits:** Fifty-one tasks never start; no retry or later-block evasion. Only five math pairs complete, failing the complete-pair screen; no coding pair exists. Scheduled-pair bounds do not cover unstarted tasks. Known usage is 1.7534130 planning credits with one 4.225-credit unresolved reservation; actual charges and the past protocol reason are unknown. No superiority, equivalence, native-harness or benchmark claim.

Read first: [research/ROLLBACK_HARDER_DEVELOPMENT_2026-10-08.md](../../research/ROLLBACK_HARDER_DEVELOPMENT_2026-10-08.md); [experiments/dependency_memory/rollback_recovery_v3/README.md](../dependency_memory/rollback_recovery_v3/README.md).

Implementation: [experiments/dependency_memory/rollback_recovery_v3](../dependency_memory/rollback_recovery_v3).

Protocol: [experiments/dependency_memory/rollback_recovery_v3/PROTOCOL.md](../dependency_memory/rollback_recovery_v3/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_recovery_v3_2026-10-08](../dependency_memory/results/rollback_recovery_v3_2026-10-08).

## rollback-python-retest

**Corrected Python-language subscription engineering retest** — 2026-10-08 · completed

Corrected 24-task same-cohort retest completes 57 metered GPT-6 Luna medium subscription generations. All twelve coding candidates pass retained suites; math has ten initial successes, one eligible failure and one task without a candidate. The single paired math task gives K=[1,1], R=[1,1], Z=[1,0]; an oversized summary blocks G. All 700 current repository tests, six archive probes per version and independent Docker regrading pass.

**Limits:** One math pair and zero coding pairs fail the six-pair feasibility screen: no reliable rollback advantage or equivalence is established. Same tasks retested after a language-contract correction, not independent confirmation. LiveCodeBench remains unperformed. Calculated run usage is 1.0641780 planning credits, not actual account charges; provider-default output and unavailable immutable revision remain disclosed.

Read first: [experiments/dependency_memory/rollback_pilot/cohort_v2/README.md](../dependency_memory/rollback_pilot/cohort_v2/README.md); [research/ROLLBACK_SUBSCRIPTION_2026-10-08.md](../../research/ROLLBACK_SUBSCRIPTION_2026-10-08.md).

Implementation: [experiments/dependency_memory/rollback_pilot/cohort_v2](../dependency_memory/rollback_pilot/cohort_v2); [experiments/dependency_memory/rollback_pilot/verification_v1](../dependency_memory/rollback_pilot/verification_v1).

Protocol: [experiments/dependency_memory/rollback_pilot/cohort_v2/CONTRACT.md](../dependency_memory/rollback_pilot/cohort_v2/CONTRACT.md).

Saved results: [experiments/dependency_memory/results/rollback_subscription_2026-10-08/pilot_python_v2](../dependency_memory/results/rollback_subscription_2026-10-08/pilot_python_v2); [experiments/dependency_memory/results/rollback_subscription_2026-10-08/corrected_reference_checks.json](../dependency_memory/results/rollback_subscription_2026-10-08/corrected_reference_checks.json); [experiments/dependency_memory/results/rollback_subscription_2026-10-08/language_offline_checks.json](../dependency_memory/results/rollback_subscription_2026-10-08/language_offline_checks.json).

## rollback-math-followup-v4

**Instrumented mathematical rollback follow-up** — 2026-10-08 · completed

All 32 fixed tasks complete with 27 recovery pairs: R=47/54 versus K=46/54, a +1.85 pp conditional mean with descriptive task interval [-7.41,+11.11] pp. Four tasks favor R, three favor K and twenty tie. R uses 5.39% fewer recorded terminal input tokens. All 345 generations are known; immutable-source archive replay/regrading, 718 repository tests, two replay-boundary tests, full scientific validation, catalog check and paper assembly pass.

**Limits:** Math-only scope is a post-observation development choice with three fixed construction strata, not confirmation or a coding claim. No reliable quality advantage or equivalence; a retained unverified hypothesis is a qualified case, not a proven mechanism. Known allocation usage is 7.5049380 planning credits, not account charges. The v3 unknown reservation remains unresolved. No benchmark, native-harness or manuscript upgrade.

Read first: [research/ROLLBACK_MATH_FOLLOWUP_2026-10-08.md](../../research/ROLLBACK_MATH_FOLLOWUP_2026-10-08.md); [experiments/dependency_memory/rollback_math_followup_v4/PROTOCOL.md](../dependency_memory/rollback_math_followup_v4/PROTOCOL.md).

Implementation: [experiments/dependency_memory/rollback_math_followup_v4](../dependency_memory/rollback_math_followup_v4); [scripts/verify_rollback_math_v4.py](../../scripts/verify_rollback_math_v4.py); [scripts/test_verify_rollback_math_v4.py](../../scripts/test_verify_rollback_math_v4.py); [scripts/audit_rollback_math_v4.py](../../scripts/audit_rollback_math_v4.py).

Protocol: [experiments/dependency_memory/rollback_math_followup_v4/PROTOCOL.md](../dependency_memory/rollback_math_followup_v4/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/rollback_math_followup_v4_2026-10-08](../dependency_memory/results/rollback_math_followup_v4_2026-10-08).

## rollback-authored-pilot

**Authored subscription rollback engineering pilot** — 2026-10-08 · completed

All 24 authored-source engineering tasks are preserved; 50 GPT-6 Luna medium subscription generations have complete metering and no unknown dispatch. Eleven math candidates and six Python coding candidates passed grading; six other coding candidates were C++ under actor statements that omitted the Python language requirement. Zero eligible public mismatches produced no K/R pairs. Six archive probes pass.

**Limits:** This instruction-gap run is not a clean coding-ability comparison. It used 1.0515735 calculated planning credits, not measured account charges. Zero recovery pairs leaves R minus K unidentified and fails the feasibility screen. Coding structural strata are not benchmark ratings; LiveCodeBench remains unperformed. A corrected-language retest is separately recorded.

Read first: [experiments/dependency_memory/rollback_pilot/cohort_v1/README.md](../dependency_memory/rollback_pilot/cohort_v1/README.md); [research/ROLLBACK_SUBSCRIPTION_2026-10-08.md](../../research/ROLLBACK_SUBSCRIPTION_2026-10-08.md).

Implementation: [experiments/dependency_memory/rollback_pilot/cohort_v1](../dependency_memory/rollback_pilot/cohort_v1).

Protocol: [experiments/dependency_memory/rollback_pilot/cohort_v1/CONTRACT.md](../dependency_memory/rollback_pilot/cohort_v1/CONTRACT.md).

Saved results: [experiments/dependency_memory/results/rollback_subscription_2026-10-08/pilot_authored_v1](../dependency_memory/results/rollback_subscription_2026-10-08/pilot_authored_v1); [experiments/dependency_memory/results/rollback_subscription_2026-10-08/authored_reference_checks.json](../dependency_memory/results/rollback_subscription_2026-10-08/authored_reference_checks.json); [experiments/dependency_memory/results/rollback_subscription_2026-10-08/cohort_offline_checks.json](../dependency_memory/results/rollback_subscription_2026-10-08/cohort_offline_checks.json).

## scope-inference

**Source-only scope inference and launch phases** — 2026-10-01 · closed-with-gaps

The original launch stopped at zero dispatches. Replacement and separately frozen suffix use all eight dispatches: seven catalog-complete contracts and one permanent timeout. Five ordinary-JSON contracts score 12/24; two oversized ones 0/24.

**Limits:** Primary criterion is unassessable; one inspected classifier. Fixed-codec/static controls reach 24/24 and missing usage remains reserved.

Claims: [C61](../../paper/claims.csv).

Read first: [research/SCOPE_INFERENCE_FINDINGS_2026-10-01.md](../../research/SCOPE_INFERENCE_FINDINGS_2026-10-01.md).

Implementation: [experiments/dependency_memory/scope_inference](../dependency_memory/scope_inference); [experiments/dependency_memory/scope_inference_v2](../dependency_memory/scope_inference_v2); [experiments/dependency_memory/scope_inference_suffix](../dependency_memory/scope_inference_suffix).

Protocol: [experiments/dependency_memory/scope_inference/PROTOCOL.md](../dependency_memory/scope_inference/PROTOCOL.md); [experiments/dependency_memory/scope_inference_v2/PROTOCOL.md](../dependency_memory/scope_inference_v2/PROTOCOL.md); [experiments/dependency_memory/scope_inference_suffix/PROTOCOL.md](../dependency_memory/scope_inference_suffix/PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/scope_luna_v2_2026-10-01](../dependency_memory/results/scope_luna_v2_2026-10-01); [experiments/dependency_memory/results/scope_luna_suffix_2026-10-01](../dependency_memory/results/scope_luna_suffix_2026-10-01); [experiments/dependency_memory/results/scope_codebook_control_2026-10-01.json](../dependency_memory/results/scope_codebook_control_2026-10-01.json); [experiments/dependency_memory/results/scope_luna_2026-10-01](../dependency_memory/results/scope_luna_2026-10-01).

## workflow-executed

**Executed-workflow comparison and stopped suffix** — 2026-09-29 · closed-with-gaps

Two frozen launches stop after 26 dispatches: 24 metered answers, two permanent transport gaps and 82 never-dispatched identities. One direct-record answer misuses sufficient retained evidence.

**Limits:** Only one case is fully paired, so no method ranking. Twelve scripted scenarios contain 48 actual command executions, not untouched natural tasks.

Claims: [C52](../../paper/claims.csv).

Read first: [research/EXECUTED_WORKFLOW_COMPARISON_2026-09-29.md](../../research/EXECUTED_WORKFLOW_COMPARISON_2026-09-29.md).

Implementation: [experiments/dependency_memory/workflow_executed](../dependency_memory/workflow_executed); [experiments/dependency_memory/workflow_executed_continuation](../dependency_memory/workflow_executed_continuation); [experiments/dependency_memory/workflow_executed_posthoc](../dependency_memory/workflow_executed_posthoc).

Protocol: [experiments/dependency_memory/workflow_executed/CONTRACT.md](../dependency_memory/workflow_executed/CONTRACT.md); [experiments/dependency_memory/workflow_executed_continuation/CONTRACT.md](../dependency_memory/workflow_executed_continuation/CONTRACT.md).

Saved results: [experiments/dependency_memory/results/workflow_executed_partial_audit.json](../dependency_memory/results/workflow_executed_partial_audit.json); [experiments/dependency_memory/results/workflow_executed_2026-09-29](../dependency_memory/results/workflow_executed_2026-09-29); [experiments/dependency_memory/results/workflow_executed_continuation_2026-09-29](../dependency_memory/results/workflow_executed_continuation_2026-09-29); [experiments/dependency_memory/results/workflow_executed_partial_report.md](../dependency_memory/results/workflow_executed_partial_report.md).

## workflow-live

**Observed-handoff development comparison** — 2026-09-29 · completed

36 completed calls: checked/direct/indexed/full score 4/4; strong prose 3/4. Direct records have lowest model cost in both cache views.

**Limits:** One observed capture plus three constructed continuations, not four untouched workflows. Development evidence; no established native-compaction, held-out natural-task or production-cost benefit. Actual attributable subscription debit is unknown.

Claims: [C51](../../paper/claims.csv).

Read first: [research/WORKFLOW_LUNA6_COMPARISON_2026-09-29.md](../../research/WORKFLOW_LUNA6_COMPARISON_2026-09-29.md).

Implementation: [experiments/dependency_memory/workflow_eval_live](../dependency_memory/workflow_eval_live).

Protocol: [experiments/dependency_memory/workflow_eval_live/CONTRACT.md](../dependency_memory/workflow_eval_live/CONTRACT.md).

Saved results: [experiments/dependency_memory/results/workflow_live_2026-09-29](../dependency_memory/results/workflow_live_2026-09-29).

## cross-record

**Cross-record stress test and continuation** — 2026-09-22 · closed-with-gaps

348 scheduled identities yield 347 metered answers and one permanent provider gap. On 35 complete pairs, automatic direct has seven errors versus prose three, hand-written direct four and raw indexed recovery one.

**Limits:** Original primary criterion is unassessable. Constructed known grammars and a recorded checked-arm handoff defect; no candidate contribution is established.

Claims: [C49](../../paper/claims.csv).

Read first: [research/CROSS_RECORD_RECOVERY_2026-09-22.md](../../research/CROSS_RECORD_RECOVERY_2026-09-22.md).

Implementation: [experiments/dependency_memory/cross_record](../dependency_memory/cross_record); [experiments/dependency_memory/cross_record_continuation](../dependency_memory/cross_record_continuation).

Protocol: [experiments/dependency_memory/cross_record/FROZEN_PROTOCOL.md](../dependency_memory/cross_record/FROZEN_PROTOCOL.md); [experiments/dependency_memory/cross_record_continuation/FROZEN_PROTOCOL.md](../dependency_memory/cross_record_continuation/FROZEN_PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/cross_record_continuation_2026-09-22](../dependency_memory/results/cross_record_continuation_2026-09-22); [experiments/dependency_memory/results/cross_record_2026-09-22](../dependency_memory/results/cross_record_2026-09-22).

## schema-transfer

**Different-schema prospective test** — 2026-09-22 · completed

126 calls and eighteen paired terminal cases. Automatic direct has one failure versus two for prompting and direct records, meeting the narrow criterion; indexed recovery is cheaper and 18/18.

**Limits:** Constructed schema structures were visible in the frozen casebook. Broader superiority remains unestablished. Development evidence; no established native-compaction, held-out natural-task or production-cost benefit. Actual attributable subscription debit is unknown.

Claims: [C48](../../paper/claims.csv).

Read first: [research/SCHEMA_TRANSFER_PROSPECTIVE_2026-09-22.md](../../research/SCHEMA_TRANSFER_PROSPECTIVE_2026-09-22.md).

Implementation: [experiments/dependency_memory/schema_transfer](../dependency_memory/schema_transfer).

Protocol: [experiments/dependency_memory/schema_transfer/FROZEN_PROTOCOL.md](../dependency_memory/schema_transfer/FROZEN_PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/schema_transfer_2026-09-22](../dependency_memory/results/schema_transfer_2026-09-22).

## schema-checks

**Annotated-schema transfer test** — 2026-09-22 · completed

72 calls on six new constructed traces and twelve paired terminal cases. All five arms score 12/12; automatic retention costs less than prompting but fails the prespecified fewer-failures criterion.

**Limits:** Held-out values within known annotated schemas, not unseen schema structures or production incidents. Development evidence; no established native-compaction, held-out natural-task or production-cost benefit. Actual attributable subscription debit is unknown.

Claims: [C47](../../paper/claims.csv).

Read first: [research/SCHEMA_CHECKS_UNSEEN_TRACES_2026-09-22.md](../../research/SCHEMA_CHECKS_UNSEEN_TRACES_2026-09-22.md).

Implementation: [experiments/dependency_memory/schema_checks](../dependency_memory/schema_checks).

Protocol: [experiments/dependency_memory/schema_checks/FROZEN_PROTOCOL.md](../dependency_memory/schema_checks/FROZEN_PROTOCOL.md).

Saved results: [experiments/dependency_memory/results/schema_checks_2026-09-22](../dependency_memory/results/schema_checks_2026-09-22).

## luna6-memory

**Luna 6 memory pilot and prompt follow-up** — 2026-09-22 · completed

117 pilot calls plus a separately frozen 24-call prompt follow-up. Checked/direct/indexed/full score 16/16; initial structured memory 8/16 and prose 12/16. The stronger prompt removes clipping but still scores 12/16.

**Limits:** Four constructed histories with correlated continuations; cheaper direct/recovery controls succeed. Development evidence; no established native-compaction, held-out natural-task or production-cost benefit. Actual attributable subscription debit is unknown.

Claims: [C44, C45, C46](../../paper/claims.csv).

Read first: [research/LUNA6_DELAYED_FAILURES_2026-09-22.md](../../research/LUNA6_DELAYED_FAILURES_2026-09-22.md).

Implementation: [experiments/dependency_memory/luna6_revision](../dependency_memory/luna6_revision).

Protocol: [experiments/dependency_memory/luna6_revision/CONTRACT.md](../dependency_memory/luna6_revision/CONTRACT.md); [docs/LUNA6_DATA_FIRST_FOLLOWUP.md](../../docs/LUNA6_DATA_FIRST_FOLLOWUP.md).

Saved results: [experiments/dependency_memory/results/luna6_revision_2026-09-22](../dependency_memory/results/luna6_revision_2026-09-22); [experiments/dependency_memory/results/luna6_memory_summary.json](../dependency_memory/results/luna6_memory_summary.json); [experiments/dependency_memory/results/luna6_memory_report.md](../dependency_memory/results/luna6_memory_report.md); [experiments/dependency_memory/results/luna6_data_first_2026-09-22](../dependency_memory/results/luna6_data_first_2026-09-22).

## retention-transfer

**Matched retention transfer study** — 2026-09-19 · closed-with-gaps

1,536 unique dispatches yield 1,533 valid selections and 1,422 optimal choices. All 128 primary matched pairs are complete; normalized benefit 0.02090 has a descriptive interval including zero.

**Limits:** Three permanent transport losses remain outside the primary pairs. Child capacity is nonbinding; improvement is not established. Development evidence; no established native-compaction, held-out natural-task or production-cost benefit. Actual attributable subscription debit is unknown.

Claims: [C30](../../paper/claims.csv).

Read first: [research/TRANSFER_LUNA_FINDINGS_2026-09-19.md](../../research/TRANSFER_LUNA_FINDINGS_2026-09-19.md).

Implementation: [experiments/dependency_memory/transfer_study.py](../dependency_memory/transfer_study.py); [experiments/dependency_memory/transfer_interface.py](../dependency_memory/transfer_interface.py); [experiments/dependency_memory/run_transfer_study.py](../dependency_memory/run_transfer_study.py); [experiments/dependency_memory/continue_transfer_study.py](../dependency_memory/continue_transfer_study.py).

Protocol: [docs/TRANSFER_STUDY.md](../../docs/TRANSFER_STUDY.md); [docs/TRANSFER_CONTINUATION.md](../../docs/TRANSFER_CONTINUATION.md).

Saved results: [experiments/dependency_memory/results/transfer_luna_2026-09-19_authorized](../dependency_memory/results/transfer_luna_2026-09-19_authorized); [experiments/dependency_memory/results/transfer_luna_2026-09-19_continuation](../dependency_memory/results/transfer_luna_2026-09-19_continuation); [experiments/dependency_memory/results/transfer_luna_2026-09-19](../dependency_memory/results/transfer_luna_2026-09-19); [experiments/dependency_memory/results/transfer_interim_8blocks.json](../dependency_memory/results/transfer_interim_8blocks.json).

## revision-diagnostic

**Separate revision-direction diagnostic** — 2026-09-19 · completed

24/24 valid selections are optimal, including all eight matched directional shifts under the separately frozen diagnostic.

**Limits:** Simplified task with optimal-child guarantee; it does not show the first workflow errors were repaired. Development evidence; no established native-compaction, held-out natural-task or production-cost benefit. Actual attributable subscription debit is unknown.

Claims: [C27, C29](../../paper/claims.csv).

Read first: [research/REVISION_LUNA_FINDINGS_2026-09-19.md](../../research/REVISION_LUNA_FINDINGS_2026-09-19.md).

Implementation: [experiments/dependency_memory/revision_diagnostic.py](../dependency_memory/revision_diagnostic.py); [experiments/dependency_memory/revision_interface.py](../dependency_memory/revision_interface.py); [experiments/dependency_memory/run_revision_diagnostic.py](../dependency_memory/run_revision_diagnostic.py).

Protocol: [docs/REVISION_DIAGNOSTIC.md](../../docs/REVISION_DIAGNOSTIC.md).

Saved results: [experiments/dependency_memory/results/revision_diagnostic_plan.json](../dependency_memory/results/revision_diagnostic_plan.json); [experiments/dependency_memory/results/revision_diagnostic_audit.json](../dependency_memory/results/revision_diagnostic_audit.json); [experiments/dependency_memory/results/revision_luna_2026-09-19](../dependency_memory/results/revision_luna_2026-09-19).

## luna-development

**First Luna development tranche** — 2026-09-19 · completed

96/96 valid requests: 10/12 exact-reference inspection choices and 36/36 completed episodes, with evidence available before recovery in 21/36.

**Limits:** One reused development route; descriptive totals do not establish superiority. Development evidence; no established native-compaction, held-out natural-task or production-cost benefit. Actual attributable subscription debit is unknown.

Claims: [C25](../../paper/claims.csv).

Read first: [research/LUNA_DEVELOPMENT_FINDINGS_2026-09-19.md](../../research/LUNA_DEVELOPMENT_FINDINGS_2026-09-19.md).

Implementation: [experiments/dependency_memory/run_luna_pilot.py](../dependency_memory/run_luna_pilot.py).

Protocol: [docs/LUNA_DEVELOPMENT_RUN.md](../../docs/LUNA_DEVELOPMENT_RUN.md).

Saved results: [experiments/dependency_memory/results/luna_development_2026-09-19](../dependency_memory/results/luna_development_2026-09-19).

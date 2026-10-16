# Prepared studies and unperformed evaluations

[Catalog](../INDEX.md) · [Maintenance](../README.md)

Generated from [registry.csv](../registry.csv); original reports and frozen
contracts remain authoritative. Summaries describe the dated study scope.

## inspectable-math-v1

**Math and abstract reasoning ladder** — 2026-10-16 · prepared

A fixed 24-task text-only ladder uses four exact math families, three difficulty levels and GPT-5.6 Luna low. Independent prompt-derived checks and replay integration are implemented; live results are not yet collected.

**Limits:** Development design follows the earlier 21/24 simple-task pilot. Authored levels do not guarantee monotonic difficulty. No held-out or general repair-effect claim.

Read first: [experiments/dependency_memory/results/inspectable_math_v1_2026-10-16/README.md](../dependency_memory/results/inspectable_math_v1_2026-10-16/README.md); [experiments/dependency_memory/inspectable_repair/README.md](../dependency_memory/inspectable_repair/README.md).

Implementation: [experiments/dependency_memory/inspectable_repair](../dependency_memory/inspectable_repair).

Protocol: [experiments/dependency_memory/inspectable_repair/PROTOCOL_MATH.md](../dependency_memory/inspectable_repair/PROTOCOL_MATH.md).

Saved results: [experiments/dependency_memory/results/inspectable_math_v1_2026-10-16](../dependency_memory/results/inspectable_math_v1_2026-10-16).

## rollback-pilot

**Luna rollback experiment design and review** — 2026-10-08 · prepared

Review packet v0.2 specifies the 24-task four-condition pilot and separate later stages. The offline controller, typed contexts, exact math graders, isolated coding runner, durable accounting and analysis are implemented; E0 verification is reported separately.

**Limits:** The original LiveCodeBench v0.2 cohort and later stages remain unperformed. E1 subscription calibration is reported separately; a disclosed authored-source engineering amendment is prepared. The original API USD estimate is not subscription accounting.

Read first: [docs/ROLLBACK_REVIEW_HANDOFF_2026-10-08.md](../../docs/ROLLBACK_REVIEW_HANDOFF_2026-10-08.md); [experiments/dependency_memory/rollback_pilot/README.md](../dependency_memory/rollback_pilot/README.md); [research/ROLLBACK_PILOT_DESIGN_2026-10-07.md](../../research/ROLLBACK_PILOT_DESIGN_2026-10-07.md).

Implementation: [experiments/dependency_memory/rollback_pilot](../dependency_memory/rollback_pilot).

Protocol: [experiments/dependency_memory/rollback_pilot/DRAFT_PROTOCOL.md](../dependency_memory/rollback_pilot/DRAFT_PROTOCOL.md); [experiments/dependency_memory/rollback_pilot/EXPERIMENT_SUITE.md](../dependency_memory/rollback_pilot/EXPERIMENT_SUITE.md); [experiments/dependency_memory/rollback_pilot/TASKS_AND_GRADING.md](../dependency_memory/rollback_pilot/TASKS_AND_GRADING.md); [experiments/dependency_memory/rollback_pilot/EXECUTION_CONTRACT.md](../dependency_memory/rollback_pilot/EXECUTION_CONTRACT.md); [experiments/dependency_memory/rollback_pilot/ANALYSIS_PLAN.md](../dependency_memory/rollback_pilot/ANALYSIS_PLAN.md); [experiments/dependency_memory/rollback_pilot/PROMPTS.md](../dependency_memory/rollback_pilot/PROMPTS.md); [experiments/dependency_memory/rollback_pilot/POLICY_PROMPTS.md](../dependency_memory/rollback_pilot/POLICY_PROMPTS.md); [experiments/dependency_memory/rollback_pilot/design_manifest.json](../dependency_memory/rollback_pilot/design_manifest.json); [experiments/dependency_memory/rollback_pilot/review_example.json](../dependency_memory/rollback_pilot/review_example.json).

## prospective-method

**Prospective workflow method v1** — 2026-10-01 · prepared

A frozen offline four-arm runtime and timing/feasibility screen are implemented. Checked memory is an offline canonical shadow; six proposed completions per task are interface slots.

**Limits:** Zero prospective model outcomes. Variable-command capture, external review and provider/budget contracts remain gates; do not fill task slots with research validation commands.

Read first: [experiments/dependency_memory/workflow_prospective/README.md](../dependency_memory/workflow_prospective/README.md).

Implementation: [experiments/dependency_memory/workflow_prospective](../dependency_memory/workflow_prospective).

Protocol: [experiments/dependency_memory/workflow_prospective/PROTOCOL.md](../dependency_memory/workflow_prospective/PROTOCOL.md).

## workflow-evaluation-plan

**Observed-workflow evaluation packet** — 2026-09-29 · prepared

An offline five-arm packet includes a frozen grader, one observed development capture and a proposed 144-call / USD 20 ceiling. Separate development results have their own catalog entry.

**Limits:** Twelve private held-out episodes remain uncollected and launch gates incomplete; the proposed ceiling is not an active allocation.

Read first: [experiments/dependency_memory/workflow_eval/README.md](../dependency_memory/workflow_eval/README.md).

Implementation: [experiments/dependency_memory/workflow_eval](../dependency_memory/workflow_eval).

Protocol: [experiments/dependency_memory/workflow_eval/PROTOCOL.md](../dependency_memory/workflow_eval/PROTOCOL.md).

## pilot-plan

**Historical staged pilot and held-out extension** — 2026-09-19 · prepared

Offline schedule defines six calibrated regimes, twelve decisions and 180 episodes under a historical 432-request ceiling. The separate 96-request development tranche ran; the full held-out evaluation did not.

**Limits:** Planned counts are not outcomes or fresh authorization; recoverable task success alone does not measure retention.

Claims: [C22, C23](../../paper/claims.csv).

Read first: [research/CORRECTNESS_AUDIT_2026-09-19.md](../../research/CORRECTNESS_AUDIT_2026-09-19.md).

Implementation: [experiments/dependency_memory/pilot_plan.py](../dependency_memory/pilot_plan.py).

Saved results: [experiments/dependency_memory/results/pilot_plan.json](../dependency_memory/results/pilot_plan.json); [experiments/dependency_memory/results/pilot_calibration_report.md](../dependency_memory/results/pilot_calibration_report.md).

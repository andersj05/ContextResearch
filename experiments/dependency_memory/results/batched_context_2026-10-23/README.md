# Frozen grouped-repair development comparison

The [manifest](manifest.json) fixes20 jobs containing all32 real-function
benchmark units:12 independent pairs under the declared static rule and eight
singletons. All original requirements, cases, source and authored defects are
reused deliberately. This is a **fixed-benchmark development comparison**,
not a fresh-task confirmation.

The [protocol](../../batched_context/PROTOCOL.md) compares `serial_full`,
`batch_full` and `batch_slice`. All requested contracts are known up front;
serial repair allows one function per stage, while batching permits joint
edits. Each stage has at most three public-verifier-guided attempts. The exact
allocation ceiling is **216 admissions**, not the unused288 theoretical cap.
The combined policy must save>=25% aggregate/median total tokens and>=25%
uncached-input-plus-output while preserving the specified member/job quality.
Batch-full is a component control separating grouping from context removal.

[Pre-live validation](pre_live_validation.json) confirms every joint reference
passes, every joint defective project fails, and independently repairing either
member passes that member's public cases while the other defect remains.
Eight focused grouping/controller tests pass, plus seven refined-selector
invariants. Generation is unperformed at this freeze. The selected model is
GPT-5.6 Luna low through the existing subscription, with no API route or retry.

The previous [real-function result](../repository_context_2026-10-23/README.md)
stays32/32 per policy with a12.99% total-token reduction and a failed15% gate.
The earlier [calibration](../dependency_slice_v2_2026-10-23/README.md) also stays
failed, its256 reserved requests unperformed. The standalone literal-only
model retest is unperformed; its [byte audit](../literal_context_development_2026-10-23/README.md)
does not establish model benefit.

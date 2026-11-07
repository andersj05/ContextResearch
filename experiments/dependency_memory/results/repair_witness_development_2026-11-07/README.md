# Regression-witness prototype: offline development only

The [protocol](../../repair_witness/PROTOCOL.md) specifies a paired check of
identical tests against original and current production source. The tool is
separate from the ongoing frozen source-reader comparison and has no native
model allocation or demonstrated practical gain.

Five outcome/archive checks and four real-Git snapshot checks pass. Their
retained logs and [checkpoint](checkpoint.json) record the source version and
exact scope. Eight real Python/pytest execution checks remain unperformed at
this checkpoint. They will run after timed model collection, using an explicit
runtime; the main repository Python does not have pytest installed.

The motivating TOML failures are development observations, not evidence that
the new tool would have prevented them. Test relevance and coverage remain
separate from whether an observed baseline failure becomes a pass.

The [replay-adapter checks](adapter_checks.json) add three passing checks for
exact saved changes and complete modified-test selection. The
[missing-runtime check](missing_runtime_check.json) retains eight explicit skips,
with zero actual paired executions. These do not upgrade runtime validation.
The initial checkpoint's test source is retained in
[its exact source copy](source-checkpoint/test_witness.py.txt); the later change
only makes unavailable runtime cases skip individually.

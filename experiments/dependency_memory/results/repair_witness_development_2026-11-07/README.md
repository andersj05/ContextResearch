# Regression-witness prototype: offline development only

The raw-source prototype passes 21 checks and its complete retrospective
32-identity diagnostic independently reconciles 8,558 case outcomes. A valid
failure-to-pass witness still occurs for one incomplete repair, so native utility
and full correctness remain unestablished. The comparison table below preserves
all outcomes and the original source-copy failure.

The [protocol](../../repair_witness/PROTOCOL.md) specifies a paired check of
identical tests against original and current production source. The tool is
separate from the frozen source-reader comparison and has no native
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

After native collection, [all 17 original runtime checks](runtime_checks.json)
pass, with no skips and eight actual execution fixtures. The first retrospective
attempt then [stops before paired tests](fresh_replay/attempt.json): Git archive
changes 25 production files' line endings, violating the baseline-byte check.
The original manifest, code, attempted preparation and failure log remain intact.

A separate [raw-blob continuation](../../repair_witness/RAW_REPLAY_PLAN.md)
avoids Git archive/checkout conversion and rejects unsupported source gitlinks.
Its [21 checks](runtime_raw_checks.json) pass, including a real archive-negative
control. The [new manifest](fresh_replay_raw/manifest.json) freezes every original
identity and input before that diagnostic runs. There are no new model calls or
changes to native repair scores.

The [complete diagnostic](fresh_replay_raw/summary.json) includes all 32 identities:

| Observation | Trusted repair passes | Trusted repair fails |
|---|---:|---:|
| Failure-to-pass witness | 23 | 1 |
| Tests also pass on original source | 1 | 2 |
| Inconclusive | 4 | 0 |
| No present modified test file | 0 | 1 |

All four inconclusive rows are the nested-partial Marshmallow task: unchanged
clock-generated parameter labels differ between the executions. The tool keeps
the strict case-identity rule, without importing evaluator aliases. One correct
TOML repair has tests that do not detect the original bug, and one incomplete
repair has a valid before/after witness. Neither observation replaces trusted
grading or establishes what an agent would do with the tool.

The [independent reconciliation](fresh_replay_raw/audit.json) checks original/current
production bytes, identical nonproduction inputs, all 496 retained artifacts,
8,558 individual case outcomes and reproduced classifications. There are 31
paired executions and one explicit no-test case, totaling 670.51 local seconds
including preparation. Some offline verification ran concurrently; this timing
is local diagnostic cost, not a comparative agent-speed result. There are zero
new model calls and no measured native benefit from the witness tool.

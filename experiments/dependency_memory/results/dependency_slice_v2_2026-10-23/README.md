# Frozen source-context study — executable validation passed

The [manifest](manifest.json) fixes **16 calibration tasks plus 128 reserved
confirmation tasks**, two source-context conditions and at most **288 model
admissions**. Seeds are 2026102301 and 2026102302. These are authored six-feature
Python libraries, not natural LLM mistakes or an external coding benchmark.

It preserves exactly the task list from the [superseded pre-live bundle](../dependency_slice_2026-10-23/README.md).
The only preparation correction is grouping oversized checker inputs into
bounded contiguous batches, with a fresh container per group. Every one of
the 24 public/reserved checks remains. No model call occurred in the old bundle.

Full receives all current `rules.py`; slice receives file-local dependency
context with retained imports/initialization and explicit full-file fallbacks.
Both receive the same requirements, examples, engine, edit allowlist and
single-generation patch format. Source storage/archive access remains available
to the trusted controller; actor processes receive only the rendered request.

The [protocol](../../dependency_slice/PROTOCOL.md) defines the calibration gate,
confirmation quality/harm and token gates, model access/isolation, source pins,
288-call ceiling, unknown handling and no-resend rules. All 14 focused invariants
pass and six subscription serialization/isolation probes pass.
[Pre-live execution](pre_live_validation.json) verifies **all 144 references
pass and all 144 defective bases fail**, with every one of the 24 checks
retained under the bounded grouping rule. The final launch gate is satisfied.
No live model result or practical benefit is claimed in this checkpoint.

Passing this authored study alone does not finish the user's standing goal;
real-repository repair evidence and a usable tool remain required. Earlier
counting and derivation allocations stay closed.

# Source-context calibration — cost saving, reliability gate failed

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
The completed [calibration](calibration/analysis.json) has **32 admissions,
32 replies, no unknowns and no invalid patches**. Full and slice each pass
12/16 projects. The paired cells are nine both-correct, one both-wrong, three
slice-only and three full-only (paired p=1). Total reported tokens are 141,223
full versus 112,895 slice: **20.06% lower**. Uncached input plus output is
132,519 versus 99,839: **24.66% lower**. These volumes do not measure dollars
or subscription debit.

The frozen calibration gate **fails** because three full-only successes exceed
its limit of two. All [256 reserved requests](confirmation_disposition.json)
remain never admitted; there is no confirmation result. Independent stochastic
generations, including identical fallback requests, prevent attributing each
discordant pair to context removal.

The [independent audit](calibration/independent_audit.json) reconstructs and
re-executes all 32 patches. A posthoc public-check diagnostic detects all eight
failed submissions, with zero public-pass/reserved-fail cases in these 32
outputs. This is a recovery-policy hypothesis, not a measured recovery result.
Both conditions retain all outcomes, fallback cases and costs.

[Offline coverage](offline_validation.json) reconciles 1,119 passes and 14
skips across 1,133 unique IDs, preserving the initial eight socket-permission
errors and their exact outside-sandbox recheck. The [full scientific check](scientific_validation.json)
passes. No practical benefit or statistical equivalence is established.

Passing this authored study alone does not finish the user's standing goal;
real-repository repair evidence and a usable tool remain required. Earlier
counting and derivation allocations stay closed.

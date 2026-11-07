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

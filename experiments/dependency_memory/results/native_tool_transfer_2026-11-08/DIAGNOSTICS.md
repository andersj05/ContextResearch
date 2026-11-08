# Additional read-only diagnostics during collection

The coding allocation remains serial, but the workstation is not reserved for
it alone. Scoped local SDK checks and zero-inference MCP client probes run
during collection as separate development work; their process timings are
retained in the MCP result package. No additional coding model runs alongside
the assigned actor. Background workstation load is not calibrated, so small
wall-time differences must not be interpreted as intrinsic selector speed.
Full repository validation and independent repair replays remain deferred.

The implementation in [inspect_native_tool_transfer.py](../../../../scripts/inspect_native_tool_transfer.py)
was added during collection, after observing the first ordinary-tools baseline
pass. It is not part of the pre-admission source/analysis freeze. It changes no
actor workspace, prompt, policy, test, grade, allocation or primary score.
This timing remains explicit; the diagnostic is not retroactively preregistered.

The case-coverage check compares each terminal trusted grade with the qualified
reference case multiset. It reports missing case identities, duplicate-count
differences and previously passing tests that no longer execute. An original
pytest success flag stays intact in the report. Any coverage discrepancy must
be investigated and disclosed before claiming complete repair validation.
Coverage preservation alone says nothing about whether the assertions pass.

The helper inspection implements the protocol's adoption/view/fallback/state
descriptions from saved receipts and event streams. First-use position is a
command-start ordinal associated with a captured packet matching the first
receipt. Event-level wall timestamps are unavailable, and absent capture is
reported as unknown. Receipt state discontinuities can reflect concurrent
calls or resets; they are not automatically labeled corruption. Literal-source
fidelity and independent patch replay remain separate audits.

[Four focused checks](diagnostics/checks.json) exercise missing/duplicated tests,
new skips, executed failures versus coverage, and nonuse versus uncaptured use.
Partial reports identify their pending allocation explicitly. These diagnostics
do not create extra model calls or establish a gain from early results.

A [separate command-text inspection](diagnostics/command-mentions-checkpoint.json)
covers the first 12 terminal identities. It finds no literal references to the
listed helper filenames/configuration paths in completed shell commands, and
no successful helper receipts. Its case-sensitive substring method is declared
in the record; a reference alone would not prove execution. This supplements
receipt-based nonuse reporting and is not a new primary outcome or model call.

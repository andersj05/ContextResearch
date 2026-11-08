# Retained replay error and bounded continuation

November 8, 2026. Written after the first replay of `c4--r1--bundle`
and before its sole diagnostic recheck. This adds no model admission and
does not modify the original closure, grading implementation or replay record.

The first seven independent replay attempts contain six complete matches.
The seventh, `c4--r1--bundle`, executes the same 536 named cases with exactly
the original 520 passing and 16 skipped outcomes, but exits unsuccessfully
during pytest session cleanup. Its retained traceback reports `WinError 5`
while renaming a `pytest-cache-files-*` directory to `.pytest_cache`.
The upstream strict-warning configuration turns the resulting cache warning
into an exception. The cause of the Windows denial is not established.

Preserve that execution and its failed replay receipt unchanged. Bind the
seven existing replay grades and receipts, this note, the separate continuation
script and the original closure before any further execution. Permit exactly
one diagnostic recheck of this saved production patch, under the unchanged
trusted grader with fresh original source and a new output identity. Retain
the recheck even if it fails. Do not change pytest settings, warning handling,
dependencies, source edits, tests or the 360-second grading deadline.

If the sole recheck completely matches the original grade and named case
outcomes, continue the remaining 18 not-yet-replayed admitted patches under
the unchanged grading procedure. Reuse already completed matching receipts.
Stop on any further discrepancy; there is no automatic retry allowance.
Retain the original seven-attempt replay failure in the final report even
if the supplementary verification reconciles every admitted patch.

This administrative continuation cannot recover missing model usage, fill
the 39 unadmitted slots or establish a practical gain. The original all-pass
replay summary must remain absent. Report initial replay outcomes, the one
additional local execution, and the supplemental reconciliation separately.

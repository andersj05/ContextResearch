# Verification before native collection

November 8, 2026. The allocation is frozen in commit `b9a2d00f`; no coding
episode was admitted during these checks. All 227 manifest bindings match.

The [complete offline allocation](verification/offline-suite/manifest.json)
covers 1,388 test IDs in 150 isolated module processes. Its
[initial result](verification/offline-suite/summary.json) has 1,373 passes,
14 skips and one error. The error is Windows access denial while an older
cross-record dry-run test atomically replaces a temporary file. It makes no
model calls. Its original stderr and result remain in the module evidence.

Only that unchanged test was run again in a shorter private temporary folder;
the [continuation](verification/short-temp-continuation.json) passes. The precise
OS cause is unestablished. The [reconciliation](verification/reconciled_offline_checks.json)
retains every first-attempt outcome and covers all 1,388 IDs: **1,374 passes and
14 skips**. This is a completed check with an explicitly retained environment
error, not a clean first attempt. No completed successful test was repeated to
hide the error.

[Full repository validation](verification/full-validation.json) passes all 266
reported categories, including regenerated mathematical evidence and the
unchanged C79 source/patch verification. The later
[navigation check](verification/navigation.json) passes with the final bounded
literature note and staged offline records. Paper assembly resolves all 50
manuscript citations; the new research-note bibliography entries do not change
manuscript claims. The experiment catalog is regenerated after staging evidence.

The [18 runner/audit checks](runner_checks.json), 18 earlier interface/source-policy
checks, eight source/reference qualifications and 16 final native/helper
sandbox preflights are separate preparation evidence. Native utility, complete
usage and final-patch replay remain to be measured under the frozen allocation.

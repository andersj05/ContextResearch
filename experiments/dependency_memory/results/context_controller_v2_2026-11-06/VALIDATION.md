# Verification record

Source checks, independent patch replay, full offline repository validation
and seven-page PDF review are complete. Complete model accounting remains
false. This file does not reopen any model allocation.

## Accounting and source integrity

The original manifest binds 105 inputs. The separate runtime amendment binds
the main-guard correction, its local controls and the nine original versus 23
corrected identities. Every original episode remains in the allocation.

The accounting audit must remain unsuccessful because `new7--r1--reader` has
neither a terminal usage record nor known native completion. The data-integrity
check excludes only those two explicitly disclosed accounting errors. Any
additional error remains a failure. Patch replay is a separate check and does
not repair the missing accounting.

Executed after all 32 terminal records exist (the two accounting audits retain
their expected exit code 1 for the disclosed gap):

```powershell
python -m experiments.dependency_memory.context_controller_v2.analyze
python scripts/audit_context_controller_v2.py
python scripts/replay_context_controller_v2_patches.py --workers 2
python scripts/audit_context_controller_v2.py --replay
```

The replay driver freezes its input hashes before grading, uses at most two
independent local test processes and retains the unchanged 240-second grade
limit. It cannot overlap coding collection. It never launches a model, changes
a saved primary result or replaces an admitted identity.

Both data-integrity audits pass their separate integrity checks. All 32 saved
patches reproduce 794,304 case outcomes, including every failure and skip.
The two-worker driver completes in 1,520.58 seconds with no errors. Its
[result](replay_driver.json) and the [independent replay audit](replay_audit.json)
remain distinct from the unsuccessful complete-accounting check.

## Mechanism and contract diagnostics

Initial-request replay and forced-auto diagnostics run with the recorded actor
Python 3.12.4 to preserve source-indexing behavior. They reconstruct pristine
source, check actual source bytes independently of the index's cache, and keep
the actual requested detail separate from the post hoc automatic-detail
intervention. A source-output difference does not establish a coding benefit.

The message-contract sensitivity uses an isolated copy of the timestamp test,
with a separate failing-base/passing-reference check. It leaves the original
trusted grade and practical-gain gate unchanged. Both post hoc plans remain
linked from the result directory.

## Repository checks

The complete discovery allocates **1,258 IDs across 137 modules**. Its initial
four-worker run records 959 passes, 14 skips and one execution error, with 284
additional IDs unable to load across 26 modules. Those modules use older flat
imports that require `experiments/dependency_memory` on the child process's
import path as well as the repository root. Parent discovery had succeeded
because other imported modules amended its path; isolated children did not
inherit those in-process changes.

The execution error is `PermissionError: [WinError 5]` during an atomic
`run.part` to `run.json` replacement in the offline math-continuation fixture.
Its underlying cause is not established. The original error and all loader
errors remain in the initial records.

A separate continuation executes only the 284 never-loaded IDs and the exact
one test with that file-access error. The runner, test sources and assertions
are unchanged; process `PYTHONPATH` includes both import roots. No previously
passing test is repeated. All 285 selected IDs pass, producing exact combined
coverage of **1,244 passes and 14 skips**. A passing recheck does not diagnose
the original Windows error. Both runs use at most four local workers outside
the workspace network sandbox for local mock servers; no external service or
native coding call is made. The new controller's 28 tests pass in the initial
run.

- [Coverage ledger](verification/coverage_ledger.json): exact commands, counts,
  provenance and hashes; temporary fixture trees are excluded.
- [Initial discovery](verification/unit_initial/manifest.json) and
  [initial summary](verification/unit_initial/summary.json): original allocation
  and errors, with each controlled per-module job/result/console retained.
- [Continuation plan](verification/unit_continuation/manifest.json) and
  [summary](verification/unit_continuation/summary.json): exact IDs, source
  hashes and disjoint coverage accounting. The
  [continuation script](verification/continuation_script.py.txt) and unchanged
  [runner snapshot](verification/parallel_runner.py.txt) are retained.
- [Full scientific validator](verification/scientific_validation.json):
  **PASS**, 259 check categories and zero errors from
  `python scripts/validate_context_repo.py`. Counts describe files present
  during that run; final documentation and retained records receive the
  [final navigation and catalog checks](verification/final_checks.json).
- [Paper build](verification/paper_build.log): succeeds with 50 cited sources.
  [Saved analysis](verification/saved_analysis_check.json) and
  [mechanism counts](verification/saved_mechanisms_check.json) match their
  independent `--check` computations. Expected missing model accounting is
  retained rather than treated as a passing complete-accounting result.
- [PDF review](verification/pdf_review.json): seven US-Letter pages rendered
  at 110 dpi and visually inspected in their final form. The output and exporter
  hashes are recorded; generated previews stay in ignored `build/` output.

The original frozen allocation inputs and runtime amendment remain unchanged.
These verification continuations concern offline repository tests only; no
native coding identity, trusted primary grade or prior closed study is replaced.

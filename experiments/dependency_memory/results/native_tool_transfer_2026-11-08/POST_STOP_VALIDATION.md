# Post-stop repository verification

November 8, 2026. Plan written before the post-stop complete offline suite.
Offline suite results are reconciled; the full repository validator and paper
build pass. The earlier `VALIDATION.md` remains the
pre-admission record and is not replaced.

After all admitted production patches are independently replayed and any
retained discrepancy is explicitly reconciled, run the complete existing
offline test runner with four module workers. Use a new short output directory,
`build/post-stop-checks-20261108`, so its per-module temporary paths are shorter
than those in the earlier Windows temporary-file failure. Do not change tests
or infer that path length caused that earlier failure. Retain every allocated
test ID, module outcome, skip, error, stdout and stderr. Never repeat completed
tests merely to obtain a cleaner report.

Copy the complete closed runner output to `verification/post-stop-suite/` for
versioned evidence. Preserve original bytes and paths inside the records, and
retain a manifest of copied hashes; do not rewrite their original execution
locations. The short execution directory remains a local generated artifact.
The source runner hash in its manifest identifies the unchanged orchestrator.

Then regenerate the experiment catalog and run its consistency check, the full
repository validator and the paper build. Record terminal commands and outputs
in a new verification record. The main Python environment lacks the optional
MCP SDK: its skips do not establish transport compatibility. The separately
qualified Python 3.12.4 / SDK 1.26.0 checks retain their own scope.

This verification adds no model observations or model-budget allocation.
Do not exercise the new native Windows MCP permission profiles while these
checks are active. Their separate preflight starts only after this verification.

## Retained discovery failure and corrected invocation

The first invocation omits `--top-level-directory .`. Default discovery imports
several packages at the wrong level and stops with relative-import errors,
before creating a test-allocation manifest or starting any test child. The
[retained record](verification/post-stop-discovery-error/record.json) preserves
the command and stage, the initial discovery log, and a separate read-only
reproduction of the loader errors. The first tool's stderr display was truncated;
the diagnostic is not presented as its complete original raw transcript.

Use the same explicit repository import root as the previously qualified
pre-admission manifest. The corrected invocation uses the fresh shorter output
directory `build/post-stop-qualified-20261108` and `--top-level-directory .`.
Tests and runner source are unchanged. This repeats no completed test because
the first invocation failed before test execution.

The corrected discovery allocates 1,428 IDs in 158 modules. Isolated children
of older modules also need the source directory on `PYTHONPATH` for their
historical bare imports. Those import failures remain in their individual
results; the independent modules continue. After this allocation closes,
execute only the unstarted IDs from import-failed modules with the declared
source directory added to the child environment, preserving source and runner
code. Do not repeat any completed pass or skip. Inspect any actual test failure
separately before selecting a continuation.

## Completed offline reconciliation

The [first allocated suite](verification/post-stop-suite/summary.json) completes
1,144 of 1,428 planned IDs: 1,108 pass and 36 skip. Twenty-six module imports
fail before their 284 test IDs start. None of the executed tests fails or errors.
The [retained continuation driver](verification/post-stop-import-driver.py.txt)
requires exactly these unstarted IDs and refuses any overlap with completed
tests. With the source directory on `PYTHONPATH`, all 284 pass.

The [reconciliation](verification/post-stop-imports/reconciliation.json) covers
all **1,428 IDs: 1,392 pass and 36 skip**, with no completed test repeated.
This is not a clean first allocation. All original import errors remain intact.
The [copy manifest](verification/post-stop-copy-manifest.json) verifies every
retained output byte against its short original execution directory.

The skips comprise 14 Docker checks without pinned images, six MCP transport
checks without the optional SDK in main Python, and 16 repair-witness execution
checks without a selected pytest runtime. Their skips do not establish their
behavior. Earlier SDK and witness qualifications remain separate evidence for
unchanged implementations; they are not relabeled as executions in this suite.

The [full scientific validator](verification/post-stop-full-validation.json)
passes with no errors. The [paper build](verification/post-stop-paper-build.json)
also passes. Their exact commands, elapsed times and output are retained, along
with the [initial catalog check](verification/post-stop-index-check.json).
The [final navigation check](verification/post-stop-final-navigation.json) passes
after staging the controlled console logs and verification records: 84 bibliography
entries, 80 claims, 104 catalog entries and 71 implementation packages. The full
scientific validator reports 266 check categories, and paper assembly resolves
50 cited sources. These additional evidence files do not change
the scientific generators, native outcomes, frozen source policies or grades.

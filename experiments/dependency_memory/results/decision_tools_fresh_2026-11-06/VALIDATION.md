# Completed native study and offline verification

The [final gate](final_gate.json) passes the frozen selected-cohort quality path:
bundle 15/16 versus reader 13/16, +2.08% reported tokens and -4.46% agent time.
The [artifact audit](artifact_audit.json) verifies all 32 captured source reads,
helper integrity and complete native accounting. Every production patch
independently reproduces its individual trusted outcomes: 37,408 across all
32 saved artifacts. The [replay environment correction](verification/REPLAY_ENVIRONMENT.md)
preserves the initial sandbox timeout and interrupted second grade before the
complete verification in the original grading environment. No native rerun.

The read-only [completion check](verification/completion-check.json) verifies
283 frozen bindings, re-totals terminal usage, reproduces the analysis, checks
literal source packets and compares retained original/replayed case outcomes.
Run it with `python scripts/verify_fresh_decision_tools.py`; the full repository
validator also performs this check. This does not rerun model episodes or tests.

The [offline validation record](verification/offline_validation.json) reconciles
all **1,355 current test IDs: 1,341 pass and 14 skip**. The first command omitted
the repository-level discovery root and stopped during import; its
[error output](verification/offline-discovery-b.txt) is preserved. The next run
executes 1,071 tests but reports incomplete coverage: 26 modules containing 284
tests cannot import legacy top-level package names in isolated children.
Those test methods never start. A
[bounded continuation](verification/offline_continuation_driver.py.txt)
adds both repository and dependency-memory roots to child `PYTHONPATH` and runs
only those 284 IDs. No completed test is repeated. Original import errors remain
in [phase C](verification/offline-suite-c/summary.json); the complete reconciliation
is in [phase D](verification/offline-suite-d/summary.json). The 697 retained
artifact mappings preserve exact manifests, allocations, outcomes and controlled
stdout/stderr; `.log.txt` copies preserve raw bytes.

The source-bundle native comparison and the separate regression-witness diagnostic
have different evidence scopes. Witness tests and retrospective observations are
not additional independent native trials and do not change C79's scores.
The full [scientific repository validation](verification/scientific-validation.json)
passes all **266 check categories**, with 79 registered claims and no errors.
It includes the new read-only completed-study verification. The
[final paper build](verification/paper-build-final.json) resolves all 50 cited
sources and binds the exact manuscript, claims, bibliography and builder inputs.
Generated Markdown/HTML previews remain in ignored `build/paper/`.

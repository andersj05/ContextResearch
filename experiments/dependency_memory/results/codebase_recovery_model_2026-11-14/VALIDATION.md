# Draft 0.4 validation

November 14, 2026. C83 is an offline mathematical result. No model or provider
calls were made. Earlier protocols, graph-core source bindings, saved model
outputs and stopped allocations remain unchanged.

## Completed scoped checks

The 12 focused recovery-model tests pass. The frozen finite report agrees
across the closed form, subset dynamic program, explicit mask/permutation
execution and full-world decision trees, as detailed in [README.md](README.md).
No failing scoped execution preceded the saved report.

Draft 0.3 was preserved byte-for-byte as
[a snapshot](../../../../research/CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md), SHA-256
`0c4e2137a203332c71ca44e36e020b14f854ee763e85674aceb8695b53d16aae`.
The canonical model now holds 0.4; C82 points to the retained 0.3 evidence.

## Repository integration

The full scientific validator passes 270 check categories with no errors,
including regeneration of the new finite report and its five source bindings.
The catalog check passes with 109 entries, and the paper builds with 58 cited
sources. `git diff --check` passes.
The final navigation check passes for 106 bibliography entries, 83 claims and
4,703 local links; it is separate from the full scientific validation above.

The full unit-test command discovers 1,482 tests and completes in 2,466.807
seconds: 1,430 pass, eight error, one fails and 43 are skipped. All 12 new
recovery-model tests pass in that run.

The eight errors are existing localhost dashboard tests denied sockets with
`WinError 10013`. The same unchanged module passes all eight tests outside the
sandbox in 1.702 seconds. These are the same eight identities, not extra tests.

One existing test remains failed:
`decision_tools.test_fresh.FreshTests.test_source_origin_and_guarded_spawn_work_in_real_pytest_wrapper`.
It also fails unchanged outside the sandbox. Its separate historical runtime
under `contextresearch-decision-tools-fresh-20261107/runtime` lacks
`pytest/__init__.py`, `_pytest/__init__.py` and `hypothesis/__init__.py`;
the wrapper cannot call `pytest.main`. Startup also reports a failed
`pywin32_bootstrap` import. The test and
`fresh_common.py` still match their frozen C79 manifest hashes. No runtime,
historical source or saved model evidence was modified to make this test pass.

The reconciled result is **1,438 passed, 43 skipped and one unresolved runtime
failure**, across 1,482 unique test identities. The repository unit-test run is
not a clean pass. This environment limitation is separate from the passing
new-model tests and full scientific validator.

The [controlled integration record](integration-verification.json) retains all
test identities, the initial failure/error counts, both host rechecks, exact
finite results, source bindings and command outcomes.
Raw development command logs are retained in ignored
`build/codebase-recovery-validation/` and bound by SHA-256 in that record.

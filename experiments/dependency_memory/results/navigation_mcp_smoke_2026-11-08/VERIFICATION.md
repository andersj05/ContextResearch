# Pre-admission verification

November 8, 2026. No model admission. The
[focused SDK/fixture checks](verification/sdk/record.json) pass all 39 IDs with
unchanged implementation bindings. These include the 36 source-tool checks and
three independent authored-grader checks.

The [full offline invocation](verification/suite/record.json) executes all
1,439 discovered IDs across 160 modules: 1,395 pass, 43 skip and one errors.
Coverage passes; the original all-pass flag is false. The failed identity is
`experiments.dependency_memory.inspectable_repair.test_math_continuation.ContinuationTests.test_only_never_admitted_tasks_within_cumulative_budget`.
It reaches `runner.snapshot` and Windows rejects `os.replace(run.part, run.json)`
with `PermissionError` / WinError 5 in the test's private temporary directory.
This uses a scripted fixture transport, not a model. Its OS-level cause is not
established. The two other tests in that module pass.

Before any recheck, retain the allocation, original module outcome/log and the
affected source hashes. Allow exactly one unchanged execution of that one ID
in a new test workspace, with no retry of another completed test and no change
to the historical implementation, fixture predicates or model evidence. Save
the recheck separately. Its result can supplement coverage; it cannot make the
original allocation an all-pass execution. A second failure requires diagnosis
rather than another automatic retry.

Full scientific validation and final freeze accounting remain pending.

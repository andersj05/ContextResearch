# Integration validation for the codebase model

November 14, 2026. These checks accompany C82 and the
[finite semantics report](README.md). They add no model calls or new agent
efficacy observations. Existing scientific evidence and
closed experiment allocations retain their original scope.

## Completed checks

- The focused graph-model suite passes all 15 tests. The same 15 tests also
  pass in the full repository discovery run.
- The saved finite enumeration passes its declared cases; the protocol,
  implementation, checker and test SHA-256 bindings all match the saved report.
- `python scripts/validate_context_repo.py` passes all 266 reported check
  categories with no errors. This includes existing scientific artifacts;
  the new core's finite semantics and four bindings are checked separately.
- The catalog check passes with 108 registered studies. Its implementation
  and result-file inventory counts are based on Git-tracked paths; they do
  not count the new uncommitted package as an additional tracked package.
- The agent-tool catalog check verifies eight capabilities and three MCP
  interfaces. No interface was added or changed by this work.
- Paper assembly succeeds with 50 cited sources in the manuscript. The
  bibliography contains 98 entries; not every background entry is cited there.
- The authored registration example in the package README returns only
  `handler_a` for `key_a`, with `registration_a` as its supporting premise.

The [structured integration record](integration-verification.json) retains
all test identities, skips, the initial errors, the scoped recheck and the
full validator's reported categories. The final navigation-only check passes
739 Markdown documents, 4,655 local links, 82 claims and 108 catalog entries,
with no errors. It checks the completed documentation separately from the
scientific run and does not rerun scientific results.

## Full unittest discovery and environment recheck

Command: `python -m unittest discover -s experiments/dependency_memory -t . -v`.
The initial run completes 1,470 tests in 2,448.524 seconds: 1,419 pass, eight
error and 43 skip. All eight errors are `PermissionError: [WinError 10013]`
on dashboard localhost connections inside the sandbox. The initial process
exits 1 and its failures remain retained.

An unchanged, narrowly scoped host recheck of
`experiments.dependency_memory.inspectable_repair.test_server` passes those
same eight identities in 1.748 seconds, exiting 0. The resulting accounting
is **1,427 passed, 43 declared skips, and no unresolved failures across 1,470
unique identities**. This is not a claim that the initial run passed, that
skips ran, or that rechecking adds eight independent tests. The graph-model
core's 15 cases passed in the initial run without a recheck.

Raw command logs remain in the ignored local directory
`build/codebase-model-validation/`. Their SHA-256 digests are retained in the
structured record. This controlled summary, the saved finite report and check
metadata are the durable evidence; uncontrolled session
logs are not added to the repository.

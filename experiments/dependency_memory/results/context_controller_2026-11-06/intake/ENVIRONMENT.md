# Intake environment adjustments

All adjustments here precede any evaluation admission. The controller and its
settings remain frozen; these changes concern execution and grading.

- The first offline sandbox probe exceeded its original 90-second observation
  limit while Windows initialized the new client sandbox. The parent's timeout
  terminated it; the sandbox setup helper subsequently finished. A process
  inventory verified that the probe tree was no longer running before retrying.
  The probe now has a 240-second limit and records/kills its specific process
  tree on timeout. The next probe passed workspace write and all three concrete
  evaluator-read denials. No model call was made by either offline probe.
- The initial Click public-suite invocation used an empty pytest configuration,
  inadvertently enabling tens of thousands of stress cases excluded by Click's
  own `addopts = "-m 'not stress'"` default. It was stopped during intake and
  receives no scientific score. The trusted grader and actor test wrapper now
  retain that non-stress selection for every arm. All ordinary unit tests and
  the selected upstream regressions remain in scope. Timeout handling now kills
  the recorded process tree, including Windows Python launcher children.
- Python 3.12.4 and pytest 8.4.2 use a copied local runtime with no installed
  target repository source. `src` packages are imported from the checkout.
  Click receives distribution metadata identifying version 8.5.0, shared across
  all arms and graders. Optional pathspec native backends are not installed;
  their skips and Windows-specific skips are reported in the case ledger.
- Both Click snapshots have four identical pager-launch failures under the host
  sandbox (`WinError 623`, system DLL relocation), including with the upstream
  reference repair. Preserve these records in `sandboxed_validation/`; verify
  the same complete non-stress suites outside that host sandbox before admission.
  The native actor keeps its own declared sandbox; independent grading runs
  from the evaluator process. No tests are removed to hide these failures.
- Before freezing prompts, fresh4 explicitly names the public `sql.Over` and
  `Function.get_window()` interfaces asserted by the upstream regressions. It
  provides their required behavior without an implementation or edit location.

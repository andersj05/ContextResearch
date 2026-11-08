# Cachetools qualification settings before execution

November 8, 2026. Use the same inventoried Python 3.12.4/pytest 9.1.1 runtime,
without installing the projects or running build hooks. Run all `tests` and
source module doctests (`--doctest-modules src/cachetools`), with no selected-case
filter or skip added by the harness. The generic runner verifies source imports
come from the exact checkout. Preserve the upstream test additions and all
original assertions. No supplemental regression is needed for #445 or #441.

The upstream tox matrix also contains Sphinx documentation build/doctest, Pyright,
Ruff and coverage instrumentation. Their dependencies are absent from the pinned
runtime. Those optional tooling environments are not executed; unit tests and
source doctests remain intact. Do not describe these controls as a full tox pass
or claim execution of the Sphinx documentation examples. Neither targeted
regression depends on that tooling or a live service.

The first query positions are #445, #441, #436, #431, #424. #436 is excluded by
the prior-task inventory. Metadata and patches for #431 and #424 were inspected
in the same read-only batch, but their archives/controls are unnecessary if the
first two candidates supply the feasible eight-task cohort. Follow the frozen
stop rule; do not continue to later repositories after the quota is met.

Potential dependency classification from the pinned source, before controls or
model results: #445 requires consistency between class/instance descriptor access,
the per-instance cached wrapper and the standard-library autospec signature
contract; #441 requires consistency between a failed TTL insertion, base-cache
storage, expiration links and later membership/length/iteration/expire calls.
Both are dependency-bearing if qualified. This is not a prediction that the
selector will expose the relevant relationship or that an agent needs more text.

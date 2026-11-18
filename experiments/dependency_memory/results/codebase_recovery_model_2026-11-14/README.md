# Verification of the incomplete evidence recovery model

November 14, 2026. The [frozen protocol](../../codebase_recovery_model/PROTOCOL.md)
and [implementation](../../codebase_recovery_model/README.md) check the exact
restricted result in [draft 0.4](../../../../research/CODEBASE_MODEL_DRAFT_0_4_2026-11-14.md), C83.

The [saved rational report](verification.json) passes:

- 1,554 ordered probability/cost parameter vectors;
- 97,434 permutation costs computed by explicit availability-mask execution;
- 9,324 setup/recovery configurations agreeing with subset Bellman optimization;
- 336 full-world decision problems, allowing value-dependent histories,
  arbitrary untried probes and recovery at every step;
- 64 payload/mask executions of the three-item policy with exact answers and
  expected cost 277/25 on every payload.

The separate focused suite passes 12 tests, including the information-sufficiency
obstruction, correlation at fixed marginals, silent wrong evidence, setup costs,
endpoint probabilities and individual rather than complete recovery.

These are authored finite mathematical checks, not independent statistical
trials, real-code extraction coverage or agent performance. All values are in
synthetic cost units. The source protocol, implementation, checker, tests and
initializer are bound by five SHA-256 values. The general argument and classical
sequential-testing attribution are in the draft; no external certification or
novel ordering theorem is claimed.

See [repository validation](VALIDATION.md) for the integration-check status.

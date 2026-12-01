# November 16 execution adapter

The [user-authorized amendment](AMENDMENT.md) retains the
[64-attempt design](../design_2026-11-16/PROTOCOL.md), schedule, source policies,
thresholds and no-retry rule. This is executable preparation, not new efficacy
evidence. See the [saved readiness report](../../results/mcp_policy_transfer_launch_2026-11-16/README.md).

## Implemented

- `tasks.py` and `contracts.py`: isolated materialization, symptom contracts,
  deterministic translation compilation, public-test wrapper and exact prompt review.
- `prepare.py`, `qualify_episodes.py` and `boundary.py`: 64 separate workspaces,
  readonly policy deployments and 112 actual actor/server checks.
- `runner.py`: durable exclusive admissions, binary-safe saved patches, bounded
  process trees, no admitted-identity retry and fail-closed integrity checks.
- `grading.py` and `reconcile.py`: pristine fixed-test grading, production-only
  patch application, independent replay, native packet/journal and usage accounting.
- `analysis.py`: unchanged integer decision thresholds, both primary comparators,
  repository spread, all pairwise contrasts, pooled/median task ratios and missingness.
- `freeze.py`: final executable manifest assembly only after every required gate.

The 30 focused offline tests cover threshold boundaries, missing data, task/repository
disagreements, no-retry behavior, binary/locale patch handling and refusal to use
trusted-evaluator success as actor qualification. Synthetic process fixtures are
not model runs.

## Remaining launch gate

Both Boltons tasks include original socket tests. Windows `socket.socketpair()`
blocks at `accept()` under the frozen actor network restriction. All six unchanged
Boltons controls pass/match in the trusted evaluator, which does not establish
that the actor can run its public suite. No tests were removed and network access
was not relaxed. A compatibility resolution must preserve the frozen contract or
be declared prospectively before any efficacy admission. Requalify affected actor
controls and source/prompt bindings after any change.

After that resolution and successful separate smoke, the intended sequence is:

```powershell
python -m experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.freeze
python -m experiments.dependency_memory.mcp_policy_transfer.launch_2026_11_16.runner experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/launch-manifest.json
```

The first command currently refuses launch qualification. Never fabricate a ready
manifest, edit a frozen one, rerun admitted smoke/efficacy identities, or replace
the selected tasks. The user's model authorization remains recorded; the open
issue is technical/scientific compatibility, not missing generic permission.

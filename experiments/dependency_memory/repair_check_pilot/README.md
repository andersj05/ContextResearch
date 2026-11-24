# Public checks at a repair handoff

A first editor submitted a real production edit for each original GitHub
issue. Later editors received the original code and searchable command log,
an independently generated public check in that log, or the same check
highlighted. The grader ran the upstream regression tests in a separate
checkout. The study supplied the production filename and a bounded source
window to all editors. It measured the next submitted file.

Read the [results](../results/repair_check_pilot_2026-11-23/REPORT.md),
[original protocol](PROTOCOL.md), [reserve order](INTAKE_EXTENSION.md),
[green-approval definition](GREEN_CHECK.md), [link audit](LINK_AUDIT_PROTOCOL.md)
and [conditional conflict comparison](CONFLICT_PROTOCOL.md). Each follow-up
retains its own exposure history.

For new issue collection, use the native closing references plus explicit
references in visible PR text. The `native` and `visible` fields returned by
`linkaudit.evidence` expose those sets. Check that the reporter's operation
and the private test actually address the same behavior. The frozen original
intake remains available to reproduce the hidden-comment error.

## Reproduce the evidence

The cold audit uses only the standard library and the committed files.
It reconstructs submitted source, checks the cost ledger against the
actor receipts and verifies that the highlighted and ordinary check packets
contain the same information.

```powershell
python -m experiments.dependency_memory.repair_check_pilot.verify
python -m experiments.dependency_memory.repair_check_pilot.corrected audit
python -m experiments.dependency_memory.repair_check_pilot.complete
python -m unittest experiments.dependency_memory.repair_check_pilot.test_public -v
```

Each issue in the [original intake](../results/repair_check_pilot_2026-11-23/intake.json)
records the Git repository, PR and issue IDs, both upstream commits, archive
digests, production filename, regression scope and interpreter package
versions. The compressed source-file bundle includes both production files
and their upstream licenses. The per-arm JSON receipts contain the actual
model edits, consumption and admission state. The paired source grades
also name each failing case. These are controlled research records.

For a fresh upstream execution, materialize the exact registered Python
environments under `build/repair-check-pilot/runtime` (and the separately
listed `runtime-tqdm` for the historical tqdm qualification). The
following commands retrieve the pinned public archives and independently
repeat the genuine submitted patches. The second command runs offline
once the archives and dependencies are present.

```powershell
python -m experiments.dependency_memory.repair_check_pilot.regrade fetch-pins
python -m experiments.dependency_memory.repair_check_pilot.regrade repeat
```

The recorded run used Windows. Environment-sensitive failures and missing
issue links count toward the intake shortfall. Model generation happened
only in the isolated native research profile specified in the protocol.

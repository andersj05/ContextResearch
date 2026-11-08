# Fresh source policies through a common native MCP interface

This is a new prospective development study. The stopped C80 allocation remains
closed. Read the [protocol](PROTOCOL.md), [intake rules](INTAKE.md) and
[preparation record](../results/mcp_policy_transfer_2026-11-08/README.md).

Preparation can acquire public source and qualify fixed tests without model
calls. Native admissions require the separate compatibility smoke, complete
task/runtime/analysis freeze, boundary checks and explicit approval of the
concrete payloads and destination. No model identity is admitted by this package.

Intake is now complete: eight tasks from four repositories were selected from
13 qualified candidates without running a source selector or coding model. See
the preparation record for limitations and the saved ordered decisions. The
original policy/intake freeze is unchanged; this is not the final model launch
freeze.

The qualification drivers use an explicitly inventoried local runtime and keep
every control in an exclusive output directory. The case auditor compares
captured pytest outcomes to separate native JUnit output, and the source auditor
checks original-test preservation and archive-to-control bytes. `select_cohort`
applies the frozen ordering and quotas; rerunning it cannot overwrite selection.

```powershell
python -m unittest experiments.dependency_memory.mcp_policy_transfer.test_qualification -v
python -m experiments.dependency_memory.mcp_policy_transfer.audit_intake --pool experiments/dependency_memory/results/mcp_policy_transfer_2026-11-08/intake/qualified-pool.json --output build/mcp-policy-control-audit.json
python -m experiments.dependency_memory.mcp_policy_transfer.audit_sources --output build/mcp-policy-source-audit.json
```

Audit output paths must be new. The source audit needs the retained local control
checkouts; the case audit reads saved records. Full repository checks are retained
through `verify full`, `verify suite`, `verify paper`, `verify navigation` and
`verify index`, each with exclusive output and input bindings. These commands do
not launch model experiments or authorize the pending smoke.

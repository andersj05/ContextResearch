# Local intake and verification operations

Intake is complete: eight tasks from four repositories were selected from 13
qualified candidates without a source selector or coding model. See the
[preparation record](../results/mcp_policy_transfer_2026-11-08/README.md) for
limitations and ordered decisions. The original README and policy/intake
freeze remain unchanged; this is not the final model launch freeze.

Qualification drivers use an explicitly inventoried local runtime and retain
every control in an exclusive output directory. The case auditor compares
captured pytest outcomes to separate native JUnit output; the source auditor
checks original-test preservation and archive-to-control bytes. `select_cohort`
applies frozen ordering/quotas and cannot overwrite the saved selection.

```powershell
python -m unittest experiments.dependency_memory.mcp_policy_transfer.test_qualification -v
python -m experiments.dependency_memory.mcp_policy_transfer.audit_intake --pool experiments/dependency_memory/results/mcp_policy_transfer_2026-11-08/intake/qualified-pool.json --output build/mcp-policy-control-audit.json
python -m experiments.dependency_memory.mcp_policy_transfer.audit_sources --output build/mcp-policy-source-audit.json
```

Use new audit output paths. The source audit needs retained local control
checkouts; the case audit reads saved records. `python -m
experiments.dependency_memory.mcp_policy_transfer.verify` accepts `full`, `suite`,
`paper`, `navigation` or `index`, each with exclusive outputs and input bindings.
These commands do not launch a model or authorize the pending smoke.

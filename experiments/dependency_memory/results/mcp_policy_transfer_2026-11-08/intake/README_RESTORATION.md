# Restoration of the frozen package README

November 8, 2026. After selection and all sixty local controls, a documentation
update appended usage instructions to the package README. The third case-audit
invocation detected its mismatch with the original 17-file freeze and stopped
before reading control records or creating `control-audit-03.json`.

The transient bytes are retained in
[readme-transient-edit.md.txt](readme-transient-edit.md.txt). Restore the exact
committed bytes after verifying their SHA-256 against the existing freeze; do
not update the freeze hash. Move usage instructions into the new
[OPERATIONS.md](../../../mcp_policy_transfer/OPERATIONS.md) file instead.
The next audit uses a new `control-audit-04.json` output. No controller, intake
rule, prompt template, selected task, test or qualification outcome changed.

Full repository verification and the offline suite started just before detection
and therefore bind the transient README. Their final receipts must explicitly
report its restoration as a changed input. All Python/scientific inputs remain
unchanged; separate final freeze and navigation checks will verify current
documentation. This does not justify rerunning or replacing any repair outcome.

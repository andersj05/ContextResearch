# Design preparation validation

November 16, 2026. This records offline preparation checks only. No actor/model
episode, target-suite rerun or provider request was made. No scientific source
policy or generator changed, so navigation validation is the integration check;
this is not a claim that the full scientific suite was rerun.

## Completed scoped checks

- `python -m unittest experiments.dependency_memory.mcp_policy_transfer.test_qualification -v`:
  12 tests passed. These test independent case naming, preservation and capture
  handling of failures, teardown errors, skipped and unexecuted cases.
- Existing `audit_intake` with the saved qualified pool: 60 controls, 48,364
  case records including repeats, all 17 original intake bindings unchanged.
- Existing `audit_sources`: 13 qualified candidates, 39 controls, 8,082
  archive-file comparisons. No source/test evidence was rewritten.
- [Binding audit](binding_audit.json): all 16 selected source archives match.
  The historical task-runtime launcher exists and matches. The separate smoke
  manifest has 2,124 missing paths, 85 matching paths, no changed paths. That
  runtime must be reconstructed; this is a retained readiness failure.
- [Design consistency](design_checks.json): exact 64 unique slots, full
  task/arm/repetition coverage, balanced positions, reversed second repetition,
  time ceiling, criteria constants, original bindings and new manifest integrity.

## Integration checks

- `python scripts/build_experiment_index.py`: regenerated from the edited study
  row, preserving existing unrelated catalog work.
- `python scripts/build_experiment_index.py --check`: PASS, 109 entries and
  73 implementation packages.
- `python scripts/validate_context_repo.py --navigation-only`: PASS, 749 Markdown
  documents, 4,737 local links, 83 claims and 106 bibliography entries. Scientific
  results were explicitly not checked by this command.
- `python scripts/build_agent_tools.py --check`: PASS, eight capabilities and
  three MCP interfaces. No catalog efficacy or interface changes were needed.
- `git diff --check`: PASS. Scoped comparison against the working-tree snapshot
  taken at task start confirms only the intended status paragraph, decision
  append, research-map route and single catalog row changed in those existing
  files; catalog views were regenerated. Pre-existing mathematical/paper work
  was preserved. No commit was made.
- Final byte check: all 43 inputs in the design manifest match. All 16 offline
  design-consistency checks pass. These do not replace the pending executable
  analysis and runner tests.

No launch-readiness assertion depends on passing documentation validation alone.

## Recheck the design freeze without launching anything

Run from the repository root in PowerShell:

```powershell
@'
import hashlib, json
from pathlib import Path
root = Path.cwd()
path = root / 'experiments/dependency_memory/results/mcp_policy_transfer_design_2026-11-16/design_manifest.json'
manifest = json.loads(path.read_text(encoding='utf-8'))
bad = [name for name, digest in manifest['bindings_sha256'].items()
       if not (root / name).is_file()
       or hashlib.sha256((root / name).read_bytes()).hexdigest() != digest]
assert not bad, bad
assert manifest['launch_ready'] is False
assert manifest['model_admissions_authorized'] == 0
print('Design bindings match:', len(manifest['bindings_sha256']))
'@ | python -
```

This checks the stored hashes, not authenticity, correctness of the mathematical
model, current provider behavior or readiness of the missing launch assets.

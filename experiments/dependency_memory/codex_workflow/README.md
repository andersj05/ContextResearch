# Optional context tools in native Codex

This package integrates a local source-selection/grouping helper into an ordinary
Codex CLI coding episode. It compares `native`, `context`, and `context_group`
on five pinned historical Python bug fixes. See the [protocol](PROTOCOL.md),
[task provenance](tasks.json), and [saved development run](../results/codex_workflow_dev_2026-11-05/README.md).

The portable helper needs only Python's standard library:

```powershell
python context_tool.py symbols path/to/module.py --match name
python context_tool.py select path/to/module.py FunctionOrClass
python context_tool.py group path/to/module.py first second
```

Run it from the target repository root. Views preserve original line locations;
ordinary full-file reads remain available. Grouping is advisory only.

Offline helper tests:

```powershell
python -m unittest experiments.dependency_memory.codex_workflow.test_workflow -v
```

Live collection is a separate, frozen user-authorized allocation. Do not run
`runner collect` as a repository check or restart an admitted episode.

# Practical context controller and fresh Codex comparison

The controller chooses between a narrow definition read and a bundle of static
dependencies using a fixed cost heuristic. Its source and settings were frozen
before selecting eight new historical coding tasks across cachetools, sqlparse,
pathspec and click. It does not execute source or call an auxiliary model.

The [completed comparison](../../../research/CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md)
does not support replacing the current reader: it passes 6/8 trusted suites,
versus 5/8 for both alternatives. Adaptive uses 18.73% more total reported tokens
and 13.17% more agent time. All 24 patches independently replay. Use explicit
`--mode reader` for the comparison default; the controller's experimental default
remains `adaptive`. The selected cohort and one-episode-per-arm design limit
generalization.

```powershell
python -m experiments.dependency_memory.context_controller.controller --root path/to/repo map --query name
python -m experiments.dependency_memory.context_controller.controller --root path/to/repo read SYMBOL --question "behavior to inspect"
```

For interactive use, the [convenience entry point](../../../scripts/context_reader.py)
also accepts global options after the subcommand:

```powershell
python scripts/context_reader.py read SYMBOL --root path/to/repo --max-bytes 12000 --question "behavior to inspect"
```

This adapter was added after the first nine study episodes exposed argument-order
errors. Four separate offline checks cover source/policy equivalence, option
values, option termination and error propagation. It is not installed in the
study's actor checkouts; the frozen intervention and its evidence are unchanged.

Use `--mode reader`, `--mode batch` or `--mode adaptive` before `read` to compare
the unchanged reader, a fixed batch and adaptive subset selection. The 12000-byte
default bounds complete JSON, not model tokens. `next_start_line` supports exact
continuation. Need scores are uncalibrated; absent static edges do not establish
independence. All source is reindexed on each invocation.

Twelve focused authored-fixture tests check source preservation, the unchanged
baseline, cost-dependent choices and actual byte limits. The native Codex study
is governed by the [prospective protocol](PROTOCOL.md). It is a prescribed-use
development comparison: all arms are asked to read once before editing. Ordinary
reads remain available. No real-agent efficacy result is established by these
engineering checks.

The [study evidence](../results/context_controller_2026-11-06/README.md) keeps task
intake, provenance, environment adjustments, model receipts, independent grades
and analysis separate. Earlier study allocations remain unchanged.

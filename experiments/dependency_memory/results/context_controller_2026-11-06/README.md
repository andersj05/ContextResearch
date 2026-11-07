# Fresh coding task controller comparison

**Closed November 6, 2026: 24/24 native Codex episodes, with no unknowns or reruns.**
The current reader passed 6/8 trusted suites; fixed batch and adaptive each passed
5/8. Adaptive used 18.73% more reported tokens and 13.17% more agent time than the
current reader. Its secondary uncached-input-plus-output total was 14.31% lower.
This selected development cohort does not establish a practical improvement.

Read the [findings](../../../../research/CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md)
and [controller guide](../../context_controller/README.md). The
[prospective protocol](../../context_controller/PROTOCOL.md) and
[manifest](manifest.json) retain all settings, task/source identities, prompts,
the shuffled schedule and 70 frozen bindings.

| Policy | Trusted suites | Reported tokens | Uncached input + output | Agent seconds |
|---|---:|---:|---:|---:|
| Current reader | 6/8 | 3,627,557 | 373,413 | 1,754.32 |
| Fixed batch | 5/8 | 3,759,112 | 319,240 | 1,800.42 |
| Adaptive | 5/8 | 4,307,054 | 319,982 | 1,985.37 |

All unsuccessful repairs remain in these totals. The sole quality disagreement
was SQL window grouping; cached-method keyword binding and empty environment
variables defeated all three policies. One episode per arm and task, a mutable
model alias, unavailable server revision and billing, prescribed initial use,
and the Windows actor environment limit generalization. This is not a native
compaction experiment.

## Evidence and checks

- [Report](report.json): exact task-paired outcomes and prespecified summaries.
- [Accounting audit](accounting_audit.json): 24 identities/usage ledgers, 70
  bindings, all initial reads before production edits and 49 captured packets.
- [Independent patch replay](replay_audit.json): all 18,678 case outcomes match,
  including 11 failures and 1,101 skips. The `replay/` directory retains each grade.
- [Mechanism counts](mechanisms.json): one successful read per episode; every
  narrow view was forced; 19 failed reader commands remain in the accounting.
- [Fixed-request menu replay](choice_replay.json): all 24 actual packets reproduce
  byte for byte; fixed and adaptive return identical source on 19 requests.
  This is a post hoc tool-output diagnostic, not counterfactual agent performance.
- [Repository verification](VALIDATION.md): full offline coverage, preserved
  socket-environment rechecks and complete scientific validation.
- [Audit notes](AUDIT_NOTES.md): saved-file line endings, exact index metadata,
  the later command adapter and boundaries of packet visibility.
- [Intake/environment record](intake/ENVIRONMENT.md): pre-admission setup issues,
  test selection and corrections. Source archives and reference changes stay pinned.

The separate infrastructure smoke reports 39,860 tokens and 47.49 seconds. It is
not included in the 24-episode comparison. There were no auxiliary model calls
for the source selector and no extensions of the allocation.

## Recompute without model calls

```powershell
python -m experiments.dependency_memory.context_controller.analyze --check
python scripts/audit_context_controller.py
python scripts/audit_context_controller.py --replay
python scripts/replay_controller_choices.py
python scripts/summarize_controller_mechanisms.py --check
```

Replay uses the recorded local runtime and trusted tests; existing replay files
are checked rather than silently replaced. The Windows Click pager tests require
the same environment used by the recorded evaluator, outside the host workspace
sandbox. This does not relax the separate actor's study sandbox.

The convenience [command adapter](../../../../scripts/context_reader.py) was
added after observing option-order errors. It passes four offline checks and
was never installed in evaluated actor workspaces. Its benefits are unmeasured.
The PDF exporter uses the bundled document Python runtime and writes an ignored
preview under `build/context-controller/`.

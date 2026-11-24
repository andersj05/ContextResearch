# Check whether a regression test detects the original bug

This tool is under development. Its intended use is to compare the same tests
against original and repaired production source, without resetting the working
tree. A passing new test is much weaker evidence when it also passes on the
original buggy code. The [development protocol](PROTOCOL.md) specifies the
checks required before use in a new native experiment.

```powershell
python scripts/check_regression_witness_raw.py --root PATH --base HEAD --source src/package --module package --python PATH/python.exe -- tests/test_regression.py -q
```

For a unittest witness that loops over several configurations, the
[subtest recorder](../../../scripts/record_subtests.py) can retain each
configuration's evidence on a chosen checkout. Its JSON includes nested
labels, pass/fail outcomes and skip reasons. On pathspec PR 147 the
archived top-level verdict was skipped. A pinned repetition recovered
16 failing comparisons on the original code and 16 passes on each
repair. [Usage](../scope_handoff/README.md) ·
[Evidence and limits](../results/two_bit_handoff_2026-11-24/REPORT.md)

Declare every production source root and import module involved, repeating
`--source` and `--module` when needed. The baseline commit is explicit. New and
edited tests are identical in both copies. `--runner .context-tool/test.py
--support .context-tool --output-root .context-tool/witness` supports a pinned
pytest wrapper and its ignored dependencies. The output root must not overlap
production source. Copies, commands, source/import checks, case outcomes and
raw logs are retained beneath a unique output directory. Normal use invokes
no model and executes no Git writes, resets or commits.

The recommended raw-source version passes 21 checks: the original 17 behavioral
and execution checks plus four raw-Git invariants. It reads exact committed blob
bytes, avoiding archive line-ending changes and export transformations. The
original version and its failed retrospective source-copy check remain frozen;
see the [raw-source continuation](RAW_REPLAY_PLAN.md). Execution checks require a runtime containing pytest;
set `CONTEXTRESEARCH_WITNESS_PYTHON` explicitly to exercise them from the
repository's standard-library-only test environment. A skipped execution
class does not validate the runtime path. No native trial is allocated here.

The decision-theory connection is an observation that can change a repair
decision: continue diagnosing when both versions pass, revise a repair when
both fail, or proceed to broader validation when a relevant assertion fails
before and passes after. The tool supplies observed outcomes and actual local
cost. It does not invent a prior, infer a calibrated probability of correctness,
or remove required broader validation. A supplied finite decision model can
consume the observation through the separate
[probe planner](../decision_tools/README.md).

The completed [source-reader comparison](../decision_tools/FRESH_PROTOCOL.md)
remains frozen and received no part of this tool. This witness tool's native
usefulness and practical gains remain unmeasured.

The [retrospective replay plan](REPLAY_PLAN.md) and its [raw-source continuation](RAW_REPLAY_PLAN.md)
cover all 32 saved identities after collection and runtime verification. They measure whether the
actor-written tests distinguish original and repaired source, and retain
disagreements with trusted grading. It cannot measure an unobserved agent
response to that information.

The replay adapter passes three checks for exact before-images, wrapper
protection and complete modified-test selection. A separate no-pytest check
reports all eight execution cases as skipped individually. That confirms
bookkeeping only. The original runtime subsequently passes all 17 checks, and
the raw-source version passes all 21. The [complete cohort diagnostic](../results/repair_witness_development_2026-11-07/README.md)
records 24 failure-to-pass witnesses, three non-detecting test sets, four
inconclusive comparisons and one missing test set. A witness occurs for one
failed trusted repair; a non-detecting test set occurs for one correct repair.
These observations help assess proposed tests and cannot replace trusted grading.

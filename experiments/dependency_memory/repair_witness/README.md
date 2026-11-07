# Check whether a regression test detects the original bug

This tool is under development. Its intended use is to compare the same tests
against original and repaired production source, without resetting the working
tree. A passing new test is much weaker evidence when it also passes on the
original buggy code. The [development protocol](PROTOCOL.md) specifies the
checks required before use in a new native experiment.

```powershell
python scripts/check_regression_witness.py --root PATH --base HEAD --source src/package --module package --python PATH/python.exe -- tests/test_regression.py -q
```

Declare every production source root and import module involved, repeating
`--source` and `--module` when needed. The baseline commit is explicit. New and
edited tests are identical in both copies. `--runner .context-tool/test.py
--support .context-tool --output-root .context-tool/witness` supports a pinned
pytest wrapper and its ignored dependencies. The output root must not overlap
production source. Copies, commands, source/import checks, case outcomes and
raw logs are retained beneath a unique output directory. Normal use invokes
no model and executes no Git writes, resets or commits.

The five outcome/archive checks and four real-Git snapshot checks pass. The
eight real Python/pytest execution checks are implemented but pending while
the timed native comparison runs. They require a runtime containing pytest;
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

The ongoing [source-reader comparison](../decision_tools/FRESH_PROTOCOL.md)
remains frozen and receives no part of this new tool. Native usefulness and
practical gains remain unmeasured.

The [retrospective replay plan](REPLAY_PLAN.md) covers all 32 saved identities
after collection and runtime verification. It will measure whether the
actor-written tests distinguish original and repaired source, and retain
disagreements with trusted grading. It cannot measure an unobserved agent
response to that information.

The replay adapter passes three checks for exact before-images, wrapper
protection and complete modified-test selection. A separate no-pytest check
reports all eight execution cases as skipped individually. That confirms
bookkeeping only; the paired runtime and cohort replay remain unperformed.

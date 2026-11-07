# Optimal inspection policies for small codebases

This offline experiment compares exact finite Bayesian inspection with the
existing Python context reader on executable authored repositories. Read the
[frozen protocol](PROTOCOL.md) before interpreting its results. Source reading,
query selection, and terminal repair are separate parts of the experiment.

The [findings](../../../research/CODEBASE_POLICY_FINDINGS_2026-11-06.md),
[saved evidence](../results/codebase_policy_2026-11-06/README.md) and
[exact model](MODEL.md) explain the completed comparison. Compact bundles win the
primary reading-cost comparison in two families and tie in the third. Adaptive
reading wins for routed configuration when per-call overhead is zero.

The public finite model contains 64 routed configurations, four adapter-polarity
versions and four local-setting versions. All policies use the same unchanged
reader with a shared observation adapter. Full-repository hashes and global
index metadata are withheld from the policy to prevent finite-world lookup.

```powershell
python -m unittest experiments.dependency_memory.codebase_policy.test_policy -v
python -m experiments.dependency_memory.codebase_policy.run
python -m experiments.dependency_memory.codebase_policy.run --check
python scripts/demo_codebase_policy.py --family route --overhead 0
python scripts/demo_codebase_policy.py --family route --overhead 1
```

The first generation requires the saved design freeze in the default result
directory. Existing evidence is never silently overwritten. The check command
regenerates observations, executes candidate patches, solves every declared
configuration, verifies the optimum independently and compares saved evidence.

The optimum assumes a known finite distribution and decoder. The baseline is a
default reader request followed by optimal continuation, not measured Codex
behavior. Synthetic query costs count serialized response bytes and a declared
per-call overhead; no token, dollar, latency or natural-task benefit is asserted.

Implementation: [fixtures](fixtures.py), [observation adapter](observations.py),
[solver](solver.py), [independent verifier](verify.py), [executable grader](grade.py),
and [reproducible runner](run.py).

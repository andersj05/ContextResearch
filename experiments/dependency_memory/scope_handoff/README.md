# Test handoffs with a late reference

The [derivation](../../../research/LATE_REFERENCE_TEST_SCOPE_2026-11-23.md)
gives the optimal payload for locating one arbitrary changed group and the
optimal number of individual reads for a protected subset under a single
verdict change. The [report](../results/scope_handoff_2026-11-23/REPORT.md)
compares their promises and the parameter-family restriction on archived
binary test runs.

Run from the project root using the standard library.

~~~powershell
python -m experiments.dependency_memory.scope_handoff.evidence check
python -m experiments.dependency_memory.scope_handoff.timing check
python -m unittest experiments.dependency_memory.scope_handoff.test_scope -v
~~~

The check verifies the saved named inputs and regenerates all mathematical
and archive results in memory. The optional build action writes the result
at its registered path. The [original protocol](PROTOCOL.md), [group
extension](GROUP_PROTOCOL.md), and [parameter-family extension](PARAMETER_PROTOCOL.md)
record what was known at each step. The last analysis reused inspected
pairs. The November 16 rounds reuse the same issue dictionaries.

The finite solver enumerates encoder partitions and adaptive decision trees.
The group encoder implements the disjoint-subspace construction. The archive
replay reconstructs the scope and encodes each candidate independently of the
chosen reference. All reread prices are idealized. Estimates of latency or
production frequencies require additional data.

The [two-cut contract](TWO_CUTS.md) places the reference after a mandatory
one-bit update. Its [separate proof](../../../research/TWO_CUT_TEST_PARITIES_2026-11-23.md)
and [exhaustive games](../results/scope_handoff_2026-11-23/timing-evidence.json)
characterize which decisions can survive that update.

## Two-bit comparisons and the pathspec regression

The [two-bit proof](../../../research/TWO_BIT_TEST_HANDOFFS_2026-11-24.md)
derives the exact memory for overlapping two- and three-test scopes. The
[practical result](../results/two_bit_handoff_2026-11-24/REPORT.md)
compares charged log traffic and recovers the configurations hidden in an
archived skipped test. The [full evidence](../results/two_bit_handoff_2026-11-24/evidence.json)
separates finite examples, earlier grades and fresh executions.

~~~powershell
python -m experiments.dependency_memory.scope_handoff.two_bit_evidence check
python -m unittest experiments.dependency_memory.scope_handoff.test_two_bit experiments.dependency_memory.scope_handoff.test_subtest_output -v
~~~

To inspect an individual unittest regression in another checkout, run its
test interpreter with the path to the recorder and its dotted method name.
The JSON retains each enclosing label, inner parameter, outcome and skip
reason. Test output goes to standard error. A failing assertion gives a
nonzero process exit. The recorder uses standard unittest fixtures and
requires the checkout's ordinary test dependencies.

~~~powershell
python scripts/record_subtests.py --root PATH_TO_CHECKOUT tests.test_05_pathspec.PathSpecTest.test_05_match_entries_directories
~~~

The standard offline evidence check re-executes the five pathspec snapshots
with site packages disabled, verifies the stored full-backend execution
and regenerates the other results. For a fresh full-backend repetition on
Windows x64, use Python 3.12.4 with the two original wheels. Set the
`--python` argument below to its executable path.

~~~powershell
py -3.12 -m pip download --only-binary=:all: --no-deps --dest build/two-bit-handoff/wheels hyperscan==0.7.26 google-re2==1.1.20251105
py -3.12 -m pip install --no-index --no-deps --find-links build/two-bit-handoff/wheels --target build/two-bit-handoff/packages hyperscan==0.7.26 google-re2==1.1.20251105
python -m experiments.dependency_memory.scope_handoff.pathspec_subtests repeat --python C:/Python312/python.exe --packages build/two-bit-handoff/packages --wheels build/two-bit-handoff/wheels
~~~

The repetition checks wheel digests and installed Python/native module
bytes before running the unchanged upstream method with and without them.
The [original](TWO_BIT_PROTOCOL.md), [progressive-log](PREFIX_PROTOCOL.md),
[coverage](REGRESSION_COVERAGE.md) and [recovery](BACKEND_RECOVERY.md)
contracts preserve the order of discovery.

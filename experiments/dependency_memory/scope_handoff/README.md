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

# Coding handoff studies

The [offline protocol](PROTOCOL.md) compares direct local execution with
two exact command logs on pinned releases of more-itertools, toolz and
sortedcontainers. The [offline report](../results/handoff_reuse_2026-11-18/REPORT.md)
includes the paired results, costs and decision. The
[online protocol](ONLINE_PROTOCOL.md) describes a separate masked-record
decision experiment with two controlled memory boundaries.

Reconstruct the saved result offline from the repository root:

```powershell
python -m unittest experiments.dependency_memory.handoff_reuse.test_study -v
python -c "from experiments.dependency_memory.handoff_reuse.analysis import analyze; print(analyze()['ratios'])"
```

The six unmodified source distributions include their upstream licenses.
`inputs materialize` checks their SHA-256 hashes and recreates isolated,
pure-Python package trees under ignored build storage. The measured worker
uses CPython with isolated mode, no site imports and disabled bytecode writes.
The acquisition command is separate from analysis. The study runner preserves
completed blocks. Timings from a new installation need their own output and
manifest. No provider request occurs during result verification.

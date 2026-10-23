# Dependency source-context development

The standing goal is to find an actually useful improvement, rather than more
small math-context effects. This candidate compares full current source with
file-local dependency context on executable repairs, measuring success and
total provider-reported token volume. It is standard static source selection,
with no novelty or native-compaction claim.

The [protocol](PROTOCOL.md) fixes 16 calibration tasks and 128 reserved tasks,
two conditions, one generation per repair and a **288-admission ceiling**.
It retains dynamic full-source fallbacks, all failures and all measured usage.
Confirmation requires >=80% success, a <=5% one-sided paired-harm bound,
>=20% aggregate/median total-token reduction and >=20% aggregate reduction in
uncached-input-plus-output. Cached tokens cannot provide a misleading pass.
Actual subscription debit/dollars remain unavailable.

These are authored six-feature libraries with inherited business-rule,
dependency, scheduling and routing semantics. Passing them alone does not
finish the standing goal: actual repository repair tasks and a usable tool
remain a subsequent gate. The calibration is complete and fails its frozen reliability gate; the reserved confirmation remains unperformed.

## Results and preparation

- [Development evidence](../results/dependency_slice_development_2026-10-23/README.md)
  retains the initial selector's poor real-file applicability and its revised
  byte-only profile. These are not model trials or quality measurements.
- The [first prepared bundle](../results/dependency_slice_2026-10-23/README.md)
  was superseded before model admission after an isolated input-byte gate failed.
- The [current bundle](../results/dependency_slice_v2_2026-10-23/README.md)
  reuses exactly the same 144 tasks and bounds large test suites into contiguous
  groups. Every one of the 24 checks remains; no host candidate execution occurs.
- Calibration has 32/32 replies, 12/16 successes per condition and a 20.1%
  total-token reduction. Three full-only successes fail the frozen <=2 gate;
  256 reserved calls stay unperformed. All outputs replay independently.
- A posthoc public-check audit detects all eight failed submissions. Recovery
  remains a separate hypothesis. Fourteen focused invariants and six transport
  probes pass; the real replies establish selected access for those requests.
  No API key or API billing route is introduced.

## Reusable prototype

```powershell
python scripts/source_context.py path/to/module.py function_name
python -m unittest experiments.dependency_memory.dependency_slice.test_slice -v
```

The [CLI](../../../scripts/source_context.py) returns source text and explicit
selection/fallback metadata. It keeps module imports and initialization,
including local definitions referenced by that initialization. It does not
retrieve imported implementations or prove semantic preservation for arbitrary
Python. An index revision mismatch and declared dynamic uncertainty return the
full current file. The full archive still exists and is read by the controller;
no source-storage or disk-I/O reduction is claimed.

Collection is one-time per phase. Prepare/validate make no model calls. Do not
restart any started phase or resend an admitted identity. Verify/replay the
saved evidence instead. The larger standing goal remains active while practical
quality/resource usefulness is unproven.

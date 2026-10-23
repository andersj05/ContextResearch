# Frozen real-function context test

The [manifest](manifest.json) binds **32 distinct real repository functions
across seven modules**, one small authored mutation each, 960 checks and a
**192-admission ceiling**. The [protocol](../../repository_context/PROTOCOL.md)
compares full-first and sliced-first context, with public verification and at
most two full-current-source repairs for either policy. These are controlled
bugs, not naturally occurring production incidents.

[Pre-live validation](pre_live_validation.json) confirms all 32 references pass
and all 32 mutated bases fail. Five independent literal smoke cases pass.
Nine focused offline invariants pass. Expected outcomes measure differential
conformance to the unmodified repository, supported by existing tests; they
are not an independent mathematical oracle. The model run is complete; its frozen gate fails as detailed below.

Reference acquisition initially exceeded the existing 65,536-byte output cap
when request builders returned large objects together. This happened before
an allocation was written and before any model admission. The frozen version
uses at most eight cases per contiguous group, further split for input bytes;
all 30 cases per task remain. State is shared only within a group.

The original [one-attempt calibration](../dependency_slice_v2_2026-10-23/README.md)
stays failed and its 256 reserved requests stay unperformed. The successful
[posthoc recovery](../verified_context_2026-10-23/README.md) motivates this fresh
prospective allocation but is not confirmation evidence for it. A candidate
pass supports only the tested scope of the [file-local context prototype](../../../../scripts/source_context.py).


## Completed result: correct repairs, cost target missed

All **67 admissions receive replies**, with zero unknowns and one rejected
signature-changing patch. Both policies finish **32/32**. Public verification
requires one full-first retry and two sliced-first retries; every call is
charged. Full-first uses **171,786 total tokens**, sliced-first **149,468**:
**12.99% fewer**, below the required 15%. Median paired ratio is 0.81846.
Uncached input plus output is 132,618 versus 105,948 (**20.11% fewer**).
The frozen finite-cohort candidate gate **fails**; do not move its threshold.

[All task/attempt totals](collection/analysis.json) and the
[independent audit](collection/independent_audit.json) retain every outcome.
Every one of the 67 submissions is independently reconstructed and replayed in
the pinned runtime. No public pass fails reserved checks. The conditional
zero-harm bound is 8.94%, assuming independent tasks; these hand-selected,
related functions do not establish that assumption. No broad equivalence,
monetary saving or native-compaction improvement follows.

The standing goal remains active. The complete local readout includes all
108 calls in this goal (32 calibration, nine exploratory recovery, 67 actual-
function calls), their failed gates, 256 unperformed requests and every earlier
test series. Shared prefix calls are counted once physically.

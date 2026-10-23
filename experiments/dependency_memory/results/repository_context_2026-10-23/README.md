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
are not an independent mathematical oracle. Model generation is unperformed
at this freeze.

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

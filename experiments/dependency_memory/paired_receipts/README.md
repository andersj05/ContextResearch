# Short receipts for earlier check outcomes

The [proof](../../../research/PAIRED_RECEIPT_LIMITS_2026-11-18.md) gives the
exact value of a later companion observation, the best single bit for
certifying pass/fail results, and the minimum width for a bounded set of
failures. The [report](../results/paired_receipts_2026-11-18/REPORT.md)
compares those receipts with ordinary suite flags, literal results, a list
of failing test IDs and a complete bitmap. The [transfer report](../results/paired_receipts_2026-11-18/TRANSFER.md)
compares two-ID lists against full or partial reuse of a pre-fix mask, an
ordinary truncated prefix, and an explicit truncation flag. The counting
bound determines the largest number of failures any such two-field message
can guarantee on overflow with complete answers on sparse runs.

Run the checks offline from the repository root.

```powershell
python -m experiments.dependency_memory.paired_receipts.evidence check
python -m experiments.dependency_memory.paired_receipts.transfer check
python -m experiments.dependency_memory.paired_receipts.reference_replay check
python -m experiments.dependency_memory.paired_receipts.truncation check
python -m experiments.dependency_memory.paired_receipts.prefix_inference check
python -m experiments.dependency_memory.paired_receipts.witness_capacity check
python -m unittest experiments.dependency_memory.paired_receipts.test_receipts -v
```

The compact source export and the tracked November 7 and 8 grading artifacts
support these checks. With the original
November 16 grader files present, the optional `check-raw` action verifies
all 64 primary file digests against the earlier patch audit and reproduces
the export. The [initial protocol](PROTOCOL.md) and [sparse follow-up](SPARSE_PROTOCOL.md)
document the first comparison. The [cross-repository transfer](TRANSFER_PROTOCOL.md),
[pre-fix comparison](BASELINE_PROTOCOL.md), [failure-prefix contract](TRUNCATION.md)
and [stronger decoder](PREFIX_DECODING.md) record the information available
when each follow-up was fixed.

The final [capacity calculation](../results/paired_receipts_2026-11-18/witness-capacity.json)
uses only dictionary sizes. It tests the exact minimum count of messages for
two guaranteed failures against all witness families through six tests.

The [next-study note](../../../research/REPAIR_HANDOFF_DIRECTION_2026-11-23.md)
audits the public visibility of overflow cases and replays a TOMLKit
report on six source states. Run
`python -m experiments.dependency_memory.paired_receipts.public_handoff check`
to reproduce that separate development check.

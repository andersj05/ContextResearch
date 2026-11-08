# Bounded continuation for reader-packet reconstruction

November 8, 2026, after the retained `attempt-01` diagnostic and before any
continuation. The first pass pairs all 16 original bundle reads. Every one of
the 16 reader reads is retained as unreconstructed because the original-policy
packet does not match byte-for-byte. Inspection of the first reader mismatch
identifies two index-envelope fields: current elapsed indexing time and the
enumeration label. The reconstructed source snapshot itself matches.

The original actor had a Git index; the archive-only diagnostic used filesystem
fallback enumeration. Build a fresh Git index in each continuation workspace
using only the pinned local source, without network or commits. Require the
same source snapshot and complete original packet identity after setting only
the index elapsed-time display field to its saved historical value before
serialization. Retain newly measured indexing time separately and explicitly
label the reused display value. The copied value is not a new timing measurement.
Do not normalize the enumeration label, source, choices, ranges, hashes, budget,
response length, limits or any other packet field.

Allocate one offline continuation for exactly the 16 failed reconstruction
identities listed in the original summary. Do not repeat the 16 completed pairs.
Preserve the original generator copy, manifest, source bindings and failures;
retain the corrected generator and new bindings in `attempt-02`. The final
diagnostic must reconcile both partitions and keep the initial mismatch visible.
Any further mismatch is reported, not erased or automatically retried. Zero
model calls, no policy or penalty tuning, and no change to historical repairs.

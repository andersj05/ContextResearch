# Retrospective source-choice sensitivity

The [diagnostic contract](../../decision_tools/QUALITY_ABLATION.md) compares
quality weights zero and 1800 on every saved successful C79 source-read request.
It preserves each request's question, source snapshot, byte budget and pre-read
range state. The original policy must first reproduce the captured packet
byte-for-byte. Alternative packets are source-policy calculations, not new
model trajectories or repair outcomes.

The [independent artifact audit](audit.json) reconciles 32 requests across eight
old task clusters. The quality penalty changes source ranges and selected views
on 30 requests; two packets are identical. Across these fixed requests:

| Measurement | Cost objective | Quality objective |
|---|---:|---:|
| Serialized packet bytes | 146,325 | 240,338 |
| Selected supporting definitions, including repeated requests | 1 | 100 |
| Selected public-test views | 0 | 35 |
| Literal source lines independently checked | 1,866 | 3,543 |
| Measured local selection seconds | 9.49 | 10.90 |

The [representation counts](representation_summary.json) separate 74,582 versus
128,205 literal source bytes from the full packet totals. The remaining bytes
include metadata, JSON structure and escaping, not only source content. Of the
quality objective's 100 supporting views, 91 are full bodies and nine are
outlines; cost selects one supporting outline. Thus this diagnostic primarily
observes more supporting code, rather than broad use of every fine-grained view.
The counted bytes are not model tokens.

The penalty spends 64.25% more packet bytes in this diagnostic. That is an
observable information-cost tradeoff, not a token-cost or repair-quality gain.
Over the 31 reads with a defined score, the static uncovered-evidence sum falls
from 138.90 to 46.02. This reflects the optimized proxy and does not calibrate
actual failure risk. One request in each policy falls back without support
optimization and has no score; the score sum excludes it, while the byte and
request totals include it. No case is discarded.

The [first execution](attempt-01/summary.json) completes all 16 original bundle
requests but retains 16 reader reconstruction failures. Reader packets contain
historical indexing time and a Git-enumeration label. The declared
[continuation](../../decision_tools/QUALITY_ABLATION_CONTINUATION.md) initializes
Git locally and reuses only the historical elapsed-time display value before
serialization, while retaining newly measured time separately. All other packet
fields must match exactly. It completes only the 16 failed requests in
[attempt-02](attempt-02/summary.json); the completed pairs are not repeated.
Both generator snapshots, manifests and the original mismatches remain saved.

The audit checks all 64 alternative packets against original archive hashes and
5,409 literal source lines, exact bytes and the complete request partition. It
does not independently implement the selector. Four authored parser/archive
tests pass. [Repository verification](VALIDATION.md) retains nine initial errors
and their declared unchanged passing rechecks, reconciling 1,400 passing IDs and
43 runtime-dependent skips. All 266 scientific categories and paper assembly
pass. No model call or fresh task intake is part of this diagnostic.

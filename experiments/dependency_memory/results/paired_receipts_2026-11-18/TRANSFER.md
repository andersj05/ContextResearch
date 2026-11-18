# What survived on different repositories

A two-ID list recovered all nine failures in the initial 32-patch replay.
Its frozen transfer recovered **one of 37 failures** on four different
upstreams. Three TOMLKit patches each failed the same 12 tests. On each one,
an overflow symbol discarded all 12. Coverage of ordinary passing queries
concealed the practical cost of this behavior.

## Complete-vector transfer

Before examining per-case coverage, commit `408d95d0` bound the formats and
all 32 grades from the earlier November 7 comparison. Its eight issues were
in Jinja, attrs, marshmallow and TOMLKit. The qualifying reference grade
defined 899–1,385 binary test names per issue. Every candidate had the full
dictionary, with zero new names. Eighty out-of-scope case occurrences were
skipped. All original primary grades were available. The full bitmap
recovers 37,328/37,328 answers, including all 37 failures.

| Maximum failures | Plain payload bits | Ranked payload bits | Fully recovered patches / 32 | Exact answers / 37,328 | Failures / 37 |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 28 | 32,458 | 0 |
| 1 | 10–11 | 10–11 | 29 | 33,683 | 1 |
| 2 | 20–22 | 19–20 | 29 | 33,683 | 1 |
| 3 | 30–33 | 27–29 | 29 | 33,683 | 1 |

The one recoverable failed case was on TOMLKit 702. All other failures came
from three candidate patches for TOMLKit 677. The 37 observations include
repeated failing IDs on the same issue. [Frozen transfer](../../paired_receipts/TRANSFER_PROTOCOL.md)
and [primary-grade bindings](transfer.json).

## A pre-fix failure list as a second reference

Commit `5bc51e83` fixed three uses for the same two ID fields before testing
them against either cohort's pre-fix results. A reserved repeated ID can
mean that the **entire** failure set matches the pre-fix set. Alternatively,
the two fields can encode up to two status changes from either the pre-fix
set or all-pass. The [proof](../../../../research/PAIRED_RECEIPT_LIMITS_2026-11-18.md)
gives the representation. An encoder has to compare the entire current mask
before claiming an exact match.

| Complete-vector rule | November 7 development, patches / 32 | Failures / 37 | November 8 separate transfer, patches / 25 | Failures / 5 |
|---|---:|---:|---:|---:|
| Up to two failures | 29 | 1 | 24 | 2 |
| Also permit an exact pre-fix match | 32 | 37 | 24 | 2 |
| Up to two changes from either reference | 32 | 37 | 24 | 2 |

All three sets of 12 were exact matches to the pre-fix mask. The simple
reserved word accounted for the entire development gain. The separate
25-patch transfer covered eight issues in cattrs, typeguard, jsonschema,
TOMLKit and attrs. TOMLKit and attrs overlap the development upstreams.
All 25 primary grades had a complete binary reference scope, including
the patch with unknown terminal model usage. None of the 39 unperformed
admissions entered the analysis. On TOMLKit 705 (task c7), the sole
overflow had three failures and was 96 status changes from its pre-fix
mask of 93 failures. The broader two-reference rule added zero complete
patches over the simpler controls in this transfer.

The November 7 and November 8 dictionaries occupied 52,531–102,283 and
33,747–1,038,721 bytes per issue respectively in compact JSON. The base
ID lists occupied 4–49 and 4–284 bytes. The already-executed pre-fix grades
totaled 96.413 and 571.649 seconds across their eight tasks. A deployment
that needs to run or distribute those baselines must charge that work.
[Protocol](../../paired_receipts/BASELINE_PROTOCOL.md) and [grade-level results](reference-transfer.json).

## Retaining useful failures even when the full result will not fit

The final comparison was specified **after** examining these outcomes. It
changes the contract on overflow. Two IDs in ascending order certify that
the list is complete. Descending order certifies exactly the two reported
failures and says nothing about the remaining coordinates. The first two
failures in dictionary order were chosen throughout. An explicit truncation
flag produced the same answers at one extra payload bit. A conventional
two-ID prefix can retain both failing IDs. Its receiver may be unable to
tell whether further tests also failed. The table below counts the answers
the specified decoders returned.

| Handoff with the two original fields | Nov 16 round two, exact answers · failures | Nov 7, exact answers · failures | Nov 8, exact answers · failures |
|---|---:|---:|---:|
| Overflow discards everything | 23,696 · 9/9 | 33,683 · 1/37 | 50,685 · 2/5 |
| Always treat a full prefix as possibly truncated | 21,745 · 9/9 | 33,689 · 7/37 | 50,163 · 4/5 |
| Encode completeness in ID order | 23,696 · 9/9 | 33,689 · 7/37 | 50,687 · 4/5 |
| Also allow an exact pre-fix match where available | 23,696 · 9/9 | 37,328 · 37/37 | 50,687 · 4/5 |
| Full binary bitmap | 23,696 · 9/9 | 37,328 · 37/37 | 52,106 · 5/5 |

None of the decoded facts was wrong. On the 25-patch cohort, the last
TOMLKit patch still had one omitted failure. Two true failures were
available immediately. Each stored pair occupied 18–22, 20–22 and 20–26
bits respectively. The optional exact-match word uses an already shared
pre-fix mask on the latter two cohorts. No base mask was used in the first.
The counting bound rules out a guaranteed third failure ID at these payload
widths on every dictionary studied. The partial-answer benefit on a valid
overflow follows from the code, even though the empirical comparison was
designed after inspecting the data.

All results concern repeat access to an immutable run. Obtaining the grade,
maintaining identities and validation metadata, or changing a repair were
outside the timed comparison. [Follow-up contract](../../paired_receipts/TRUNCATION.md)
and [partial answers and exhaustive checks](partial-answers.json).

## Giving the plain prefix every verdict it logically implies

Both encoders choose the first two failures in public test order. If those
IDs are 3 and 8, the receiver can infer that 1, 2 and 4–7 passed, even
when it cannot tell whether test 9 failed. We fixed this stronger
comparison at `bcca4369` after the explicit-decoder scores above were
known. Each receiver received every verdict common to all test vectors
that produce its message. Both controls had the same public ordering.
Neither used a pre-fix mask.

| Cohort | Verdicts from plain prefix | Verdicts with completeness in ID order | Complete patches, prefix → order | Failing verdicts, either |
|---|---:|---:|---:|---:|
| November 16 round two | 22,367 / 23,696 | 23,696 / 23,696 | 30 → 32 of 32 | 9/9 |
| November 7 | 35,168 / 37,328 | 35,168 / 37,328 | 29 → 29 of 32 | 7/37 |
| November 8 | 50,471 / 52,106 | 50,694 / 52,106 | 23 → 24 of 25 | 4/5 |

The completeness signal added 1,329, zero and 223 exact verdicts across
the three cohorts. Both prefixes retained the same failures in each.
Charging an explicit flag one more bit reproduced all the order code's
answers. Direct enumeration of 4,188 small message preimages confirmed
that the strengthened decoder returned every logically implied individual
verdict. All graded comparisons returned zero wrong verdicts.
[Decoder contract](../../paired_receipts/PREFIX_DECODING.md) and [counts](prefix-inference.json).

## Minimum payload if any two true failures suffice

The optimum can be calculated from each public dictionary size alone.
Among all fixed-width encodings that recover every run with at most two
failures, the extra payload to retain two true failing IDs on every denser
run was **zero bits on nine of 24 issue dictionaries and one bit on fifteen**.
This charges each against its own minimum-width sparse-or-overflow code.
The sharp widths were 17–20 bits on the November 16 dictionaries, 20–21 on
November 7 and 18–26 on November 8. Those budgets exclude run validation
and the shared name dictionaries. The minimizing code is free to choose a
different pair of failures. The earlier prefix tables keep their original
choice and counts. [Proof, §5](../../../../research/PAIRED_RECEIPT_LIMITS_2026-11-18.md)
and [per-dictionary arithmetic](witness-capacity.json).

A ranked first-two prefix with a truncation flag already gives the
one-extra-bit upper bound. Ranking its complete and truncated messages
together gives its own exact minimum. At the 24 recorded sizes, allowing
the encoder to pick any two failures saved one bit over that optimal
first-two code on eight dictionaries. They tied on the other sixteen.

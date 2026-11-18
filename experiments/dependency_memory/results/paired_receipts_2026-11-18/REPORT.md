# Which earlier test results survive a bounded handoff?

On 32 previously graded patches, two failing-test IDs per patch preserved
all **23,696** eligible binary verdicts, including **nine failures**. A
learned one-bit receipt answered **22,789** of those queries and recovered
**zero** failures. The plain sparse list used 18–22 payload bits per patch
and a combinatorial rank used 16–20. Both had an explicit overflow state.
The archived grades measure what the messages could reconstruct after a
run. No developer made these queries and no grading time was saved here.

The same two-ID list recovered only **1/37** failures on four different
repositories when its overflow word discarded all details. Keeping the
first two failures on overflow recovered **7/37**, and **4/5** on a further
25 patches. Encoding completeness in ID order kept those failures and
certified whole runs that an ordinary prefix could leave ambiguous. The
[transfer and stronger prefix comparison](TRANSFER.md) identifies the
repeated TOMLKit failures, the pre-fix control and the comparisons chosen
after those outcomes were known.

## What was available at encoding

There were eight earlier issues across four upstreams, with four patches
in each of two rounds per issue. We built the test-name dictionary and chose
the one-bit policies from the 32 first-round patches. We then encoded and
decoded each of the 32 second-round patches. The decoder had only the
public dictionary and policy, the target ID, and the allowed patch payload.
The historical run and grader identity are trusted. The dictionaries
contained 347–1,076 unique binary cases per issue and occupied 20,595–81,164
UTF-8 bytes in compact JSON. Every in-dictionary round-two entry was binary.
The 904 out-of-dictionary case occurrences were skipped cases. There were
no new names in the second round. Recording the dictionary, run identity,
integrity information or original checks costs additional resources.

The original grading outcomes and earlier aggregate findings were known
before this replay. Commit `cfbc5dbe` fixed the new one-bit policies, query
weights, chronological split and prior-handoff audit before scoring them.
The additional sparse capacities were fixed at `4ca6e9cb` after the one-bit
results and the total count of nine failing requests were known.

## Asking about any recorded binary test

| Receipt | Exact answers / 23,696 | Failing answers / 9 | Mean fraction answered per patch |
|---|---:|---:|---:|
| One named result | 32 | 0 | 0.16% |
| All eligible tests passed | 17,789 | 0 | 78.13% |
| All tests that passed throughout training passed again | 22,789 | 0 | 96.77% |
| Training-optimal one bit | 22,789 | 0 | 96.77% |
| Full 347–1,076-bit bitmap | 23,696 | 9 | 100% |

The learned group tied the simple training-stable group. Its case-weighted
coverage was 96.17%. All 5,000 additional answers relative to the suite flag
came from two issues, 4,280 from Markdown 1678 and 720 from Cachetools 445.
The learned group descriptor occupied 3,369–10,675 bytes per issue in the
explicit index-and-sign JSON representation, shared across patches. A
deployment that already stores the suite exit or failure list has to count
that information in its baseline.

| Issue | Round-one binary dictionary | Training failure-prone cases | Suite flag, answers in round two | Fitted broad receipt |
|---|---:|---:|---:|---:|
| Boltons 474 | 653 | 0 | 2,612 | 2,612 |
| Boltons 475 | 663 | 0 | 2,652 | 2,652 |
| Cachetools 441 | 347 | 0 | 1,388 | 1,388 |
| Cachetools 445 | 362 | 1 | 724 | 1,444 |
| Humanize 465 | 891 | 0 | 3,564 | 3,564 |
| Humanize 471 | 879 | 0 | 2,637 | 2,637 |
| Markdown 1677 | 1,053 | 0 | 4,212 | 4,212 |
| Markdown 1678 | 1,076 | 6 | 0 | 4,280 |

## Asking about a test that failed in training

Only Cachetools 445 and Markdown 1678 had any such tests. Across their eight
second-round patches these populations provide 28 possible questions,
including seven failing answers. Two further failures occurred outside the
training-defined focus. The broad one-bit receipt answered **0/28**.
Optimizing for these questions answered **8/28**, including **3/7** failures.
One preselected literal tied that result. The whole-suite flag answered 2/28
and the flag restricted to the queried tests answered 4/28. Weighting the
eight patches equally gives the fitted receipt 58.33% coverage. Weighting
the 28 queries equally gives 28.57%. Both scores contain zero false answers.
The six issues with no training failures have no defined focused rate.

## Keeping the failure IDs

| Exceptions allowed | Ranked bits per patch | Plain bits per patch | Complete patches / 32 | Exact verdicts / 23,696 | Failures recovered / 9 |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 25 | 17,789 | 0 |
| 1 | 9–11 | 9–11 | 30 | 21,741 | 5 |
| 2 | 16–20 | 18–22 | 32 | 23,696 | 9 |
| 3 | 23–28 | 27–33 | 32 | 23,696 | 9 |

With one index the reader patches on Humanize 471 and Markdown 1678
overflowed and returned no certified answers. With two indices there was
no overflow on this sample. The [separate transfer](TRANSFER.md) measures
coverage on other repositories. Changed dictionaries and flaky reruns
remain outside the scope of these comparisons.
The comparison concerns binary outcomes from an already executed run.
Assertions, logs, traceback text, skipped outcomes and proof that a changed
patch still passes require different records.

## Where the companion assumption held

In the original 126 held-out timing blocks, 270 of 648 requested invocations
matched the sender's exact scope. An earlier exact outcome for the other
input size of the same operation was available in 54 of those 270 cases.
That was 0/162 eligible small queries and 54/108 eligible large queries.
The receiver order was scripted small first. This is an eligibility count.
No new arm was timed or assigned an independent uniform source law.

## Evidence

The [proof](../../../../research/PAIRED_RECEIPT_LIMITS_2026-11-18.md) gives
the converse for arbitrary encoders, including adaptive paid reads of a
companion. Independent decision-tree enumeration covered all 16 binary and
19,683 ternary one-pair final maps at eight price/disclosure profiles. It
also covered all 65,536 binary parent maps on two pairs at six joint profiles,
all 65,536 one-bit maps on four binary checks at four other laws, and 4,080
small round trips of sparse receipts. These are finite configurations.
[Exact results](verification.json), [compact grade inputs](grade-inputs.json),
[protocol](../../paired_receipts/PROTOCOL.md) and [sparse follow-up](../../paired_receipts/SPARSE_PROTOCOL.md).

The [verification record](VALIDATION.md) covers the final proofs, the
independent replay from committed Git objects and the full repository checks.

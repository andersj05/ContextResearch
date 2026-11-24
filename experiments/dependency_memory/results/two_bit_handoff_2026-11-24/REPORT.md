# A skipped test contained the evidence for three repairs

On pathspec PR 147 the archived test command exited successfully for all
three agent patches. The saved grade marked a regression that had failed
on the original code as **skipped**. Re-executing the same upstream test
method showed that two available configurations exercised the fix and six
optional configurations were skipped. With both missing backends installed,
the original code failed all **16** backend-and-class comparisons. The
upstream fix and each of the three agent patches passed **16/16**.
[One-page brief](../../../../output/pdf/what-a-skipped-test-verified.pdf) ·
[Bound execution records](backend-recovery.json) · [Reproduction](VERIFICATION.md) ·
[Upstream change](https://github.com/cpburnz/python-pathspec/pull/147)

## What the saved verdict could support

The upstream regression tests whether a directory-only ignore pattern
matches directory entries, respects an exclusion, preserves entry paths,
and handles negation. One test method loops over eight backend
configurations and calls the same checks for two public classes,
`PathSpec` and `GitIgnoreSpec`. Its setup explicitly reports skips when
an optional backend is unavailable. A single row in the original grade
could not say which configuration had run.

| Execution of the unchanged regression | Original code | Upstream fix | Each of three agent patches |
|---|---:|---:|---:|
| Simple backend only, two configurations × two classes | 4 failed | 4 passed | 4 passed |
| Skipped optional configurations in that run | 6 | 6 | 6 |
| Simple, Hyperscan and RE2, eight configurations × two classes | 16 failed | 16 passed | 16 passed |

These are nested comparisons of the same behavior. Enclosing successful
configuration events are also recorded and are excluded from the 16.
The matched re-executions used Windows x64 CPython 3.12.4 with the same
upstream test bytes, original source archive and candidate production
snapshots. Site packages were disabled for both arms. The second arm
exposed only the two pinned backend distributions. Candidate-authored
tests were excluded. [Recovery contract](../../scope_handoff/BACKEND_RECOVERY.md) ·
[Execution code](../../scope_handoff/pathspec_subtests.py)

Across all **56 archived candidate grades on 16 issues in eight
repositories**, 42 commands exited successfully. In 39, every
initially failing named check had a recorded pass. In the other three,
all on this pathspec issue, one of two formerly failing checks had a
recorded pass and the other was marked skipped. All 39 green candidates
on the 15 other issues had full named-case coverage. The pathspec
re-execution strengthens the evidence for those repairs on the tested
configurations. It does not change their recorded suite grades.
This was a discovery followed by a cross-issue audit. [Audit contract](../../scope_handoff/REGRESSION_COVERAGE.md)

A project using Python unittest can keep the configuration name, class,
result and skip reason while the method runs. The [recorder](../../../../scripts/record_subtests.py)
uses unittest's result callbacks and preserves nested labels. Run it
against a chosen regression in an environment containing the checkout's
dependencies. The saved subtest records identify which configurations
still need execution. [Usage](../../scope_handoff/README.md) ·
[Python result callbacks](https://docs.python.org/3/library/unittest.html#unittest.TestResult.addSubTest)

## The two-bit dictionary failed its traffic target

The [initial rule](../../scope_handoff/TWO_BIT_PROTOCOL.md) was fixed at
`24bc70c2` before inspecting the new comparisons. It used separate words
for all-pass, the historical base failure pattern, and all-fail. Other
patterns shared an escape word. When the reference arrived, different
words certified a difference. A match in a singleton class certified
equality. Remaining comparisons fetched the complete failure list.

| Fan-out payload, including the historical base where needed | First eight issues | Second eight issues |
|---|---:|---:|
| Ordinary lossless list, sent once | 35 bytes | 122 bytes |
| Green flag, then full list if needed | 43 | 128 |
| Two-bit capped failure count, then full list if needed | 43 | 128 |
| Two-bit dictionary, then full list if needed | 84 | 415 |
| Same dictionary with a list appended immediately on escape | 76 | 413 |

There were 48 and 96 directed reference comparisons. Six directions on
pathspec had a nonbinary scoped verdict and remained unknown. Of the 138
valid directions, 126 had identical vectors and 12 differed. They reduce
to 69 unordered comparisons, including six unequal pairs and just two
distinct unequal vector pairs when counted once per issue. Every definite
answer and every recovered answer was correct. The first cohort had
14 both-failing directions. The dictionary fetched all 14. In the second
it certified 12 of 14 both-failing directions directly, all on one issue.
Its 295-byte base setup there outweighed the eight traffic bytes it saved
against the green flag before setup. This pricing uses a shared receiver
which can cache a candidate's first fetched list. It measures transmitted
payload, with no runtime or dollar conversion. [Detailed directional and fan-out accounting](evidence.json)

## Sending the first byte of the full log

After the failed gate, we [fixed a separate comparison](../../scope_handoff/PREFIX_PROTOCOL.md).
Send the first byte of a pre-existing lossless log. If it differs from
the reference's first byte, the verdict vectors differ. If it completes
the word, the exact vector is known. Otherwise fetch only the unseen
suffix, once per candidate for all its references.

**Payload guarantee.** For a word of length \(L\) bytes, the sender
spends either one byte or exactly \(L\). Both evaluated encodings have
a complete one-byte all-pass word, and no other source starts with that
same byte. For suites of at least two tests the green flag must fetch on
every red/red comparison where the prefix needs a fetch. It then pays
\(1+L\). These facts prove weak dominance in payload bytes over both
controls for one query and for fan-out. A finite search exposed an edge
case in the frozen rule. On a one-test suite the red gap list is
`01 00` in hex. Its first byte determines the sole red pattern but does
not finish the stream. Recognizing that singleton restores the bound
for all suite sizes. All archive dictionaries had at least two tests.
[Implementation and exhaustive checks](../../scope_handoff/progressive.py)

| Cohort | Eager sparse bytes | Prefix bytes | Suffix fetches |
|---|---:|---:|---:|
| First controller cohort | 35 | 35 | 8 |
| Second controller cohort | 122 | 122 | 6 |
| November 7 | 84 | 83 | 3 |
| November 8 | 28 | 24 | 0 |
| November 16, round one | 47 | 40 | 4 |
| November 16, round two | 42 | 37 | 5 |
| **Total** | **358** | **341** | **26** |

The gap-encoded control went from **327 to 310 bytes**, also with 26
suffix fetches. Either format saved 17 bytes over 173 source records with
a usable comparison. An extra byte per fetch would erase the aggregate
saving. The two controller cohorts saved zero bytes against their eager
logs. The other four cohorts had been inspected in draft 0.6, and the two
November 16 rounds reused issues. The recommendation for this traffic is
to transmit the complete failure list. It is small and needs no second
request. Storage, request latency, transport headers and deployed agent
performance were not measured.

The [two-cut proof](../../../../research/TWO_BIT_TEST_HANDOFFS_2026-11-24.md)
answers the separate worst-case question. Under arbitrary changes of up
to two verdicts, an updater can protect three selected tests with two
bits. Supporting any triple of 1,000 requires exactly 999 bits at the
first handoff. These memory limits were imposed on mathematical games.

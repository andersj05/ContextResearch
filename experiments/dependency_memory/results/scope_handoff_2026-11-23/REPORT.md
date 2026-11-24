# One changed test, or one changed group?

On TOMLKit PR 677, an agent comparing two test runs could identify the
affected group with **4, 178, 881, or 1,215 bits**, depending on what was
guaranteed to change. Each figure is an exact worst-case optimum for the
same 1,215-test dictionary and the same zero-reread question. The receiver
already has a complete reference. The sender saves its message before
learning that reference. [Proof and construction](../../../../research/LATE_REFERENCE_TEST_SCOPE_2026-11-23.md) · [Illustrated brief](../../../../output/pdf/late-reference-test-scope.pdf)

| What can change relative to the later reference? | Minimum bits on TOMLKit | Reason |
|---|---:|---|
| At most one test verdict | 4 | Ten possible groups plus no change |
| Any complete parameter families inside one group | 178 | The two largest effective groups contain 96 and 82 families |
| Any number of tests inside one group | 881 | The two largest groups contain 680 and 201 tests |
| Any tests across any groups | 1,215 | Every distinct bitmap must be distinguishable |

The two middle promises allow some changes that the one-test promise
excludes. A single change inside a multi-case family can also break the
complete-family promise. The grouping uses each archived test identifier's
prefix before the first double colon. A group can name a file, a class or
a collector. On the two Markdown issues every name produced its own group.

## What the archived pairs actually did

We used all unordered within-issue pairs of candidate grades on a common
binary dictionary, retaining equal vectors. The first three cohorts provide
89 original candidate grades on 24 issue dictionaries. An additional round
contributed 32 other candidate grades on the **same eight November 16
issues**. Grades, dictionaries and individual pairs are bound in the
[computed evidence](evidence.json). No new model or test execution was
needed. The outcomes below describe pairs of grades. They do not establish
independent issue frequencies or reveal whether a change was desirable.

| Cohort | Pairs | Identical | One flipped test | Multiple flips in just one group | Multiple groups changed |
|---|---:|---:|---:|---:|---:|
| November 16, round two | 48 | 36 | 4 | 3 | 5 |
| November 7 | 48 | 42 | 3 | 3 | 0 |
| November 8 | 36 | 33 | 0 | 3 | 0 |
| Additional November 16 round one | 48 | 38 | 6 | 0 | 4 |

Of the original 132 comparisons, 111 had identical vectors. The single-test
promise covered 118 pairs. Allowing one arbitrary changed group covered
127 and reconstructed all of them exactly. The other five involved multiple
groups and the one-group decoder returned an incorrect location on all five.
In the additional round both promises covered 44/48 and the one-group
decoder was wrong on the remaining four. The nine extra original comparisons
reduced to three distinct pairs of unequal verdict vectors on three issues.
Weighting every unequal pair of distinct vectors once per issue, arbitrary
one-group drift covered 5/8 in the original cohorts and 3/7 in the extra
round. [Group analysis fixed after the TOMLKit and humanize observations](../../scope_handoff/GROUP_PROTOCOL.md)

## A cheap assumption that failed visibly

The four-bit group code XORs the group labels of failing tests on TOMLKit.
It is exact when one test flips. Twelve flips in a single collector
cancelled and produced the same summary as no change. Across the original
132 pairs the group code reported the wrong set 11 times. Six of those
reported **no change**. A conventional extended Hamming syndrome answered
all 118 zero/one-flip pairs, flagged all five two-flip pairs, and returned
three wrong locations among the nine pairs with larger changes. The other
six large changes yielded three flags and three coincidentally correct
group answers. The full bitmap located every change. [Original comparison fixed at 2a3988b7](../../scope_handoff/PROTOCOL.md)

We then used the part of each test name before its first left square
bracket to group parameterizations within a collector. The theoretical
width decreased on 19 of 24 dictionaries under the assumption that each
family flips together. Across the first 132 pairs this guarantee covered
124, three fewer than arbitrary within-group changes. All three exceptions
were the same unequal pair of humanize vectors. Only the two Bengali cases
in a family of **51** changed. The representative stayed unchanged. On
that dictionary the assumption cut 633 bits to 40 and hid the change.
On TOMLKit it cut 881 bits to 178 and recovered the twelve changed cases.
In the additional round, 44/48 comparisons satisfied the family promise.
All four rounds had already been inspected for group-level drift when
this name rule was fixed. [Parameter-family contract](../../scope_handoff/PARAMETER_PROTOCOL.md)

## What this buys an agent

An ordinary lossless list was shorter on the observed patches. As a
descriptive control we encoded the current failing test IDs directly, with
a mode bit and a self-delimiting count, using a raw bitmap if cheaper. For
12 failures the mode and count occupy eight bits and the twelve IDs take
eleven bits each.
The sender needed no reference or change promise. On the four TOMLKit
patches the actual lengths were **140, 140, 2 and 140 bits**. In the
original cohorts this log was shorter than the family code on 85/89
patches. It was shorter on 28/32 additional-round patches. Its median
was two bits in every cohort. Unlike the fixed-width schemes its
worst-case cost can reach the bitmap plus one bit. The count and list
framing were charged and independently decoded. [Per-patch lengths](evidence.json)

The strict group result makes the ordinary bitmap a serious baseline.
On the TOMLKit dictionary the 881-bit code occupies 111 whole bytes. The
bitmap occupies 152. A store that only needs this run could reasonably
spend 41 additional bytes to handle every pattern of change. If the
reference is known to the sender, a direct changed-group ID under
one-group drift also costs just four bits. Snapshot identity, test naming,
reference capture, metadata, and runtime costs are separate in all cases.

With targeted rereads, an exact decision can be cheaper than reconstructing
the run. In a suite with 1,000 tests, five saved bits and at most one
flipped verdict, 16 individual rereads suffice for any protected subset
revealed later. Fifteen are impossible. Full reconstruction takes 31.
A fixed five-verdict literal log can require 995. A public randomized
fingerprint also offers a different price if a specified probability of
missing a change is acceptable. No timing, monetary saving or editor
quality gain was measured in this analysis.

The next question is whether a tool can justify which cases change
together before it discards their results. The humanize example provides
a concrete negative control for a proposed certificate. It must distinguish
locale-specific changes within a shared test function.

There is also an exact cost for the order of events. Under the single-test
promise, requiring the agent to send one bit before it receives its
reference raises the first-cut requirement from 4 to 10 bits on these
ten TOMLKit groups. This is a dictionary-only projection. No archived
editor experienced the imposed second cut. [General timing theorem](../../../../research/TWO_CUT_TEST_PARITIES_2026-11-23.md)
and [independent verification](VERIFICATION.md).

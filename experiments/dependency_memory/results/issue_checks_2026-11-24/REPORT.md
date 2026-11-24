# Which repair checks survived code review?

Two historical NetworkX revisions passed the reporter's example, a second
check written from the issue, and all 34 tests in the original planarity test
file. The accepted code produced the same public verdicts. The final upstream
tests rejected both revisions on three optional-argument cases. The review
history explains why those cases were hard to infer. One reviewer asked to
preserve a live graph view. Three days later the author agreed that requesting
one should raise an exception. [Named outcomes and comparisons](evidence.json)

## What a second issue-written check found

We took the nine issues from the [earlier repair study](../trace_repair_2026-11-24/REPORT.md).
The two motivating failures had known post-grade assertions. On the other
seven, the research agent wrote one additional check from the original issue
and the existing public example. Commit `b8b3055a` froze all seven checks
before retrieval of historical PR versions, construction of partial fixes or
new grading. The earlier draft and aggregate grades were known. Discovery
took place in this research chat and its cost was unmetered. The frozen files
range from 179 to 571 UTF-8 bytes including comments. [Checks and protocol](../../issue_checks/PROTOCOL.md)

| Original issue | Distinct intermediate modules | Passed the example but failed upstream | Caught by the added check | Constructed modules tested |
|---|---:|---:|---:|---:|
| SymPy #28369, Boolean simplification | 0 | 0 | 0 | 2 |
| SymPy #28280, numeric comparison | 1 | 0 | 0 | 6 |
| NetworkX #8188, graph edit distance | 1 | 0 | 0 | 0 |
| NetworkX #7645, planar conversion | 8 | 2 | 0 | 2 |
| Click #3084, optional value | 1 | 0 | 0 | 2 |
| Click #3071, flag defaults | 1 | 0 | 0 | 6 |
| Click #2705, Windows color | 0 | 0 | 0 | 2 |
| **Primary cohort** | **12** | **2** | **0** | **20** |

The issue-written checks accepted every intermediate module and all seven
accepted controls. Ten of the twelve intermediate modules passed upstream.
Even their entire old-suite vectors, plus both public assertion statuses
and execution counts, matched their respective accepted modules on all
twelve. A receiver given only these observations cannot distinguish either
failing NetworkX module from the accepted one on its issue. The comparator
gets the old version of the test file selected by the final upstream change.
The recommendation threshold required added catches on two issues. This
frame supplied opportunities on one. [PR commits and module identities](history.json)

The constructed partial fixes answer a different question. Six of twenty
passed the initial example. Three of those six failed upstream. The
SymPy reporter had supplied a second Boolean simplification in disjunctive
normal form. Checking that exact expectation caught a partial fix on which
the old file recorded 85 passes and one skip. The old tests caught both remaining partial fixes, on
numeric comparisons, and the added check missed them. Neither comparator
rejected any of the three upstream-passing, example-passing variants.
One constructed numeric module coincided with a historical module. The
two calibration issues contributed one historical and ten constructed
versions, plus the two known model submissions. Their published assertions
again rejected both submissions. [Case records](runs) · [Construction rule](../../issue_checks/candidates.py)

## A reviewer found a bug outside the final changed file

The NetworkX reporter wanted conversion to strip internal rotation attributes
from a planar embedding. The December 1 reviewer pointed out that callers of
ordinary directed graphs could legitimately use the same names. The complete
pre-comment commit fixed the example and failed a check that preserves both
caller-owned attributes. Its four changed production files belonged to the
ordinary graph classes. Its planar-embedding module was byte-identical to
the base and consequently absent from the primary intermediate-module frame.
The first subsequent commit passed both checks. The author's public reply
also describes moving the behavior into the subclass. [Reviewer request](https://github.com/networkx/networkx/pull/7750#issuecomment-2509756625) · [Author's update](https://github.com/networkx/networkx/pull/7750#issuecomment-2509810752)

| Complete source condition | Reporter's planar example | Keep ordinary graph attributes | Return a live view | Final upstream file |
|---|---|---|---|---|
| PR first parent | Fail | Pass | Pass | Fail |
| December 1 pre-comment commit, `2b848e14` | Pass | Fail | Pass | Fail |
| Same commit with only the parent's `digraph.py` restored | Fail | Pass | Pass | Fail |
| Next commit, `9ab2e7b9` | Pass | Pass | Pass | Fail |
| December 4 review's anchored commit, `d4249b78` | Pass | Pass | Pass | Fail |
| Accepted merge, `6dc07d7e` | Pass | Pass | Raises ValueError | Pass |

Restoring one file in the early revision reversed both behaviors while
holding the rest of the tree fixed. Testing only the final changed module
would have missed this earlier repair and its regression. The December 1
conversation has no attached commit. The pre-comment and next commits have
committer timestamps at 09:19 and 15:00 UTC on either side of the 12:57 UTC
comment. The December 4 review identifies its commit directly. [Early commit](https://github.com/networkx/networkx/commit/2b848e14587ff69f2c02c66788e054e497b5a2d3) · [Source and discussion provenance](review-sources.json) · [Frozen full-tree controls](../../issue_checks/REVIEW_CHECKS.md)

## When a passing check became a reason to reject the patch

On December 4 a reviewer asked to support `as_view=True`. At the linked
revision the returned graph reflected a node later added to the embedding.
On December 7 the author publicly agreed to reject the option. The accepted
revision raises a ValueError naming it. The earlier reviewer also approved
the final PR. The original issue said nothing about this option.
[December 4 review](https://github.com/networkx/networkx/pull/7750#pullrequestreview-2479991421) · [December 7 decision](https://github.com/networkx/networkx/pull/7750#issuecomment-2525006679) · [Final approval](https://github.com/networkx/networkx/pull/7750#pullrequestreview-2561083873)

We replayed the **final** acceptance decision on the same eight intermediate
modules. Six passed the final upstream file. The concrete later check was
written after seeing accepted behavior and requires a ValueError naming the
option on this call. Every row also requires the original example, second
issue check and old-suite comparison. [Decision replay and access limits](../../issue_checks/DECISION_REPLAY.md)

| Evidence required at final review | Passing modules accepted, of 6 | Failing modules accepted, of 2 |
|---|---:|---:|
| Issue checks and old suite | 6 | 2 |
| Also require the December 4 live view | 0 | 2 |
| Require both dated expectations | 0 | 0 |
| Require the December 7 rejection | 6 | 0 |

These eight versions share one PR and one interface decision. Rereading the
dated decision and running the same check gives the same information. A
future handoff comparison can withhold and then reveal a real change of
requirement, compare a plain chronological review log with a record of the
currently binding check, and grade the next patch. Revisions with compatible
new requests are needed to measure the cost of wrongly discarding an earlier
obligation. This study measured classification of existing code.

## Did another review reverse an expectation?

We froze a separate recruitment screen and read discussions on 12 previously
unused PRs, four each from SymPy, NetworkX and Click. Across 44 nonempty
pre-merge human messages, none supplied two distinct messages requesting
and then explicitly adopting incompatible behaviors on the same input.
Three PRs had no eligible human text. The SymPy release-note bot identifies
itself in its posts despite using a GitHub User account and was excluded.
[Sampling rule](../../issue_checks/TRANSFER_SCREEN.md) · [All decisions, dates and message identities](transfer-screen.json)

Two near misses illustrate the distinction. In NetworkX PR 8048 a reviewer
found a seed exposing a convergence failure after approving the patch.
This added a test input. In Click PR 2940 a reviewer described a past
intuition about aborting and proposed clean end-of-input handling in the
same message. The author's response agreed with the proposal. Neither
exchange establishes a reversed behavioral request under the frozen rule.
The screen covers PR conversations and reviews. One research agent
adjudicated the messages. This yield limits recruitment from this frame.
It gives no estimate of the prevalence of changed requirements elsewhere.
[NetworkX review](https://github.com/networkx/networkx/pull/8048#pullrequestreview-2847839382) · [Click discussion](https://github.com/pallets/click/pull/2940#discussion_r2105687974)

GitHub's GraphQL records independently matched all 35 submitted review
body hashes and submission times across the 13 PRs. Each had a null last-edit
time. The NetworkX author's December 7 conversation comment was edited
at 08:34 UTC, before the 08:42 committer timestamp of the first intermediate
module that rejected the view. [Date audit](review-dates.json)

## Reproduction and cost

The runner verified archive hashes, rebuilt checkouts and ran the original
CPython 3.12.4 environment on Windows. The first pass used 62 distinct
issue/module inputs and four commands each. Fresh checkouts repeated all
33 historical and control inputs. Every named old-suite and upstream status,
public verdict and assertion count matched. The review follow-up added
80 executions, including the complete repeat of all six full-source
conditions. The later-decision check added 20 executions on fresh trees.
In total the 480 commands took 3,400.7 aggregate subprocess seconds including
startup. Workers overlapped and other tests shared the host. Archive transfer
and authoring were unmetered. There were zero new repair-model calls.
[First receipts](runs) · [Independent repeats](repeat) · [Recomputed tables](evidence.json)

To recompute the tables from the tracked receipts, run the first command.
To run the upstream code again, use the original study's [runtime and pinned
archives](../trace_repair_2026-11-24/REPORT.md#reproduction-and-project-use).
The commands below use a local scratch directory for new results. The
source, discussion and date retrieval commands read public GitHub data. All replay
commands use local inputs. To compare a new run, use the named cases, statuses
and assertion counts. Elapsed times will vary.

```powershell
python -m experiments.dependency_memory.issue_checks.analysis
python -m unittest experiments.dependency_memory.issue_checks.test_checks -v
python -m experiments.dependency_memory.issue_checks.replay --output build/issue-checks/verification
python -m experiments.dependency_memory.issue_checks.replay --repeat-historical --output build/issue-checks/verification-repeat
python -m experiments.dependency_memory.issue_checks.review --fetch-discussion build/issue-checks/verification-discussion.json
python -m experiments.dependency_memory.issue_checks.review --collect-from build/issue-checks/verification-discussion.json --output build/issue-checks/verification-sources.json
python -m experiments.dependency_memory.issue_checks.review_replay --output build/issue-checks/verification-review.json.gz
python -m experiments.dependency_memory.issue_checks.decision_replay --output build/issue-checks/verification-decision.json.gz
python -m experiments.dependency_memory.issue_checks.transfer_screen --output build/issue-checks/verification-transfer-text.json
python -m experiments.dependency_memory.issue_checks.transfer_screen --summarize build/issue-checks/verification-transfer-text.json --output build/issue-checks/verification-transfer.json
python -m experiments.dependency_memory.issue_checks.review_dates --output build/issue-checks/verification-dates.json
```

A 105-file clean export of commit `7e1ea644` reproduced the saved tables
and passed all eight focused tests without the source cache. A separate
count directly from its named grades recovered the twelve historical
candidates, ten passes, two failures and zero added catches. All generated
catalog views matched the committed registry. Repository discovery covered
1,565 test identities. The initial run completed 1,281. Rechecks with the
legacy import path and the available test interpreters covered 294 IDs,
including initially failing historical wrappers. Eight local-dashboard
tests required loopback access. Reconciliation gave 1,522 passes and 43 skips.
An additional 40 implementation-validation executions started with new scratch
directories. All six complete-source conditions and ten later-decision inputs
reproduced the saved named test results or assertion outcomes.
The full repository scientific validator passed 310 check categories with
zero errors. The manuscript built with 81 cited sources. A separate audit
of the committed tree resolved 5,098 internal links and all 107 claim rows
at the evidence commit.

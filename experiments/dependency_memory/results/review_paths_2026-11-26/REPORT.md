# How much can a better file list buy a coding agent?

[One-page research decision brief](../../../../output/pdf/agent-research-decisions-2026-11-26.pdf)

**A better ranking could recover at most four of 22 incomplete two-file handoffs in these reviews.** Ten next patches touched a file outside the current diff. Eight more changed at least three files entirely inside it. Those 18 require a wider search or a larger budget. This measures the locations a contributor subsequently edited. Which source files an agent needs to read to produce a correct patch remains a separate question.

## What we ran

We sampled 80 merged changes per project and period from Go, Dart, Chromium and Gerrit. From 640 distinct changes, 69 had an eligible review handoff followed by a nonempty edit on the same parent commit. The rules used file metadata available five minutes after the first eligible outside reviewer comment on the then-current revision. We locked every file list in Git before obtaining the next revision’s changed paths. Zero models generated or graded patches. [February protocol](../../review_paths/PROTOCOL.md) · [June protocol](../../review_paths/TRANSFER.md)

A “complete” file list contains **every** path touched by the next patch. Each rule starts with the current diff. The diff-size rule opens files with the most lines added or removed. The latest-anchor rule opens the file attached to the latest eligible inline comment, then fills the remaining slots by diff size. The multiple-anchor rule promotes distinct commented files before filling. “Best possible” lets a chooser see the next patch while keeping the same candidate set and budget.

| Handoff rule | February, complete / 46 | June, complete / 23 |
| --- | ---: | ---: |
| Two files by diff size | 27 | 15 |
| Latest anchor, then diff size, up to two | 30 | 17 |
| Multiple review anchors, then diff size, up to two | 30 | 16 |
| Best possible two files from the current diff | 32 | 19 |
| Latest anchor, then diff size, up to three | 33 | 18 |
| Entire incumbent diff, any number of files | 38 | 21 |

In February the three equal-budget rules used 79 actual file opens each. The multiple-anchor rule tied the latest-anchor rule on all 46 complete-or-incomplete verdicts. It picked a different pair on five and captured one additional changed-file occurrence in total. On the 26 changes with more than two candidates, complete counts were 9 by size, 12 with the latest anchor, 12 with multiple anchors and 14 with perfect foresight. The prespecified ten-point improvement over both alternatives failed. In June the corresponding counts on the ten changes with more than two candidates were 4, 6, 5 and 8. [February scores](summary.json) · [June scores](june/summary.json)

## Why some misses survive any ranking

Let `D` be the files present in the incumbent diff, `Y` the files the next patch touches, `S` the files selected from `D`, and `k` the file budget. The largest possible number of hits is `min(k, |Y ∩ D|)`. Every selector is limited by both quantities. Choosing that many members of the intersection attains the bound. Complete coverage is therefore possible exactly when `Y ⊆ D` and `|Y| ≤ k`.

For individual **file** misses, the same argument splits the loss exactly into `|Y ∖ D|` outside paths, `max(0, |Y ∩ D| − k)` paths beyond the budget, and `min(k, |Y ∩ D|) − |Y ∩ S|` paths lost through ordering. At the **change** level we classify an incomplete handoff by the first applicable reason below. A change with an outside file can also be wide. These are elementary identities. An independent enumeration checks every candidate set, target set, permissible choice and budget up to four files. [Executable bound](../../review_paths/policy.py) · [Exhaustive check](../../review_paths/test_paths.py)

This bound decides the February spending question for **every** ranking of these candidates. Beating the latest-anchor baseline by ten percentage points required at least five more complete handoffs. Perfect foresight could add only two (2/46, or 4.35 points). In June the same ten-point improvement would require three more and foresight could add only two (2/23, or 8.70 points). Another ranker or more editors on the same recorded cases cannot create room above these limits for this outcome.

| Why the latest-anchor two-file list was incomplete | February | June |
| --- | ---: | ---: |
| At least one path outside the incumbent diff | 8 | 2 |
| All paths in the diff, more than two required | 6 | 2 |
| A different ordering of the same two slots could have succeeded | 2 | 2 |
| **Incomplete handoffs** | **16** | **6** |

In Dart change 354880 the review named three file locations. The entire subsequent content change was one deleted line in an existing VM test, `runtime/tests/vm/dart/exported_symbols_test.dart`, outside the incumbent diff. Even opening all ten incumbent files would miss it. [Original revision comparison](https://dart-review.googlesource.com/c/sdk/+/354880/2..3/runtime/tests/vm/dart/exported_symbols_test.dart)

## What survived the new month

February suggested that a simple third open might beat every possible two-file ordering. We committed that hypothesis before collecting the June changes. It failed the repeat. In February the three-open rule succeeded on two changes the two-file oracle could never cover and missed one that the oracle could cover. In June it added zero against the oracle and missed one. Under the same latest-anchor rule, raising the budget produced three additional complete lists for 26 extra file opens in February, and one for ten extra opens in June. [Independent comparison and crossover costs](comparison.json)

If each open costs one unit and an incomplete list incurs a fixed extra cost of `L` units, the extra open pays when `L × additional complete lists > additional opens`. The observed break-even values are 26/3 and 10. A real file's length, whether an incomplete handoff triggers rework, and the cost of finding an omitted file were unmeasured. The more demanding hypothesis about beating the oracle and the simpler fact that actual three-open coverage rose answer different questions.

| Project | February cases | Latest 2 / best 2 / latest 3 | June cases | Latest 2 / best 2 / latest 3 |
| --- | ---: | --- | ---: | --- |
| Chromium | 14 | 8 / 9 / 10 | 1 | 1 / 1 / 1 |
| Dart | 15 | 8 / 8 / 9 | 6 | 4 / 5 / 4 |
| Gerrit | 8 | 7 / 7 / 7 | 3 | 2 / 2 / 2 |
| Go | 9 | 7 / 8 / 7 | 13 | 10 / 11 / 11 |

## Could the agent copy the missing filename from the review?

Of 15 outside-diff path occurrences, 14 were existing files and one was newly added. After grading, we fixed a literal-name audit and retrieved exactly the 150 inline comments present in the locked handoffs. None of the 15 appeared as a full path. Two appeared by basename, `walk.go` and `arm64.s`. We gave basename credit even when it could be ambiguous. A file was also named for one of the 112 in-diff occurrences, the root file `DEPS`. Most targets already had a location in the diff even when the prose never spelled it out. This check leaves symbol names, other review discussion, issue text and code references available as possible sources for a search. [Frozen follow-up](../../review_paths/MENTIONS.md) · [Exact match counts](mention-summary.json)

## Sample, verification and access costs

| Disposition | February | June |
| --- | ---: | ---: |
| Merged changes sampled | 320 | 320 |
| No qualifying external inline comment on the current revision | 211 | 270 |
| Next upload occurred within the five-minute window | 5 | 2 |
| Last available revision | 3 | 5 |
| Different base or no common single parent | 51 | 20 |
| No real file delta | 4 | 0 |
| **Graded** | **46** | **23** |

Only merged changes in two bounded most-recent-by-update windows were eligible. The next patch can include independent work. Other edits, broader repository context and file length can matter. Project balance in the screened frames did not carry through to the 69 scored changes. In particular, June contributed only one Chromium change. The 69 retrospective cases supply observed paths, not independent tests of a deployed agent. Method priorities were fixed at `8d1640ed` for February and `5a8dd7ee` for June. File choices were locked at `cb6e2562` and `76a6ed3b`. The literal-name audit was fixed at `559c5104` after inspecting the outside paths.

The frame, pre-handoff and outcome requests used 4, 424 and 50 successful public API responses in February, and 4, 368 and 23 in June. Their respective response byte counts were 2,439,423 / 1,717,732 / 33,893 and 1,818,105 / 897,310 / 13,266. The pre-handoff lookups took 135.05 and 114.70 summed successful-request seconds. Seven and three failed attempts before retry are recorded separately. This bulk archival collection includes metadata subsequently discarded. No model tokens or API dollars were spent on grading. The timing is for historical data collection and cannot estimate live agent latency. The separately costed comment audit fetched 69 responses totalling 1,067,441 bytes. [February source requests](before.json.gz) · [June source requests](june/before.json.gz) · [Comment evidence and request receipts](mentions.json.gz)

We independently traversed Git trees for the first two scored changes per project in each period, or all if fewer than two existed. All eight February and seven June file sets matched Gerrit's inter-revision answers, including changes outside the predicted lists. The offline verifier reconstructs tree object IDs from entry types, names and Git object IDs. [February Git comparisons](trees.json.gz) · [June Git comparisons](june/trees.json.gz)

A second implementation reconstructed each handoff directly from source metadata, using a different clock calculation and file selector. It recovered the same two-file, three-file and hindsight results in both periods. Seven February changes had equally recent reviewer locations. Changing only their tie order could produce 29 to 31 complete two-file handoffs, around the frozen lexical rule's 30. Three June changes had tied locations, and every tie order gave 17 complete handoffs overall. [Independent recount and tie ranges](recount.json)

To reproduce without network access, run `python -m experiments.dependency_memory.review_paths.comparison` and `python -m experiments.dependency_memory.review_paths.mentions`. The `trees` module verifies each period with `--period february` or `--period june`. The `analysis` module reconstructs the frozen handoff choices and scores for either period. Online acquisition is a separate opt-in command. Source URLs, revision IDs, server clocks and response digests are in the archives. [Implementation](../../review_paths) · [Gerrit API](https://gerrit-review.googlesource.com/Documentation/rest-api-changes.html)

The project's earlier 64-patch audit illustrates the distance from localization to correctness. Ten of its 13 failing agent patches touched every production path the upstream fix changed. A live follow-up needs to grade the resulting patch and measure search or rework time. [Archived agent patch comparison](../../../../research/CODEBASE_MODEL.md)

Prior research has recommended files from earlier co-changes and studied which changes within a review can be traced to reviewer comments. This replay measures the maximum benefit of a better ordering given the same visible files and open budget. A worthwhile next agent test would compare ordinary repository search with a handoff that points to a related file outside the diff, and charge the time to discover it. Start by measuring rework after the agent misses a file. [Zimmermann and colleagues](https://www.st.cs.uni-saarland.de/papers/icse2004/icse.pdf) · [Fregnan, Petrulio and Bacchelli](https://doi.org/10.1007/s10664-022-10205-7)

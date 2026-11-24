# When a failing test would undo a correct repair

November 23, 2026. Giving a second editor a discovered check did not improve the number of passing patches in this pilot. One issue exposed a more specific opportunity. When a public test contradicted the requested behavior, an instruction to compare the two expectations preserved a correct Rich patch in eight of eight fresh submissions. Ordinary review preserved it in one of eight. On the other qualifying issue, isort, both instructions left all eight submissions failing. The zero-edit baseline equaled the explicit comparison on both issues. [One-page handout](../../../../output/pdf/repair-handoff-pilot.pdf) and [reconciled data](all-results.json).

## What the editors actually saw

Rich issue 2563 reported that capturing console output produced unexpected recordings. The reporter questioned whether captured text belonged in the recording at all. On a first patch, the old public test expected a recording containing both the ordinary output and the captured text. The reader's new check expected only the ordinary output. Both commands ran. The first failed and the second passed. The accepted upstream change revised the existing test to exclude captured text from the recording. The first editor's patch passed that independent suite. In the main pilot, all three second editors changed the patch and lost the passing grade. [Original issue](https://github.com/Textualize/rich/issues/2563), [accepted fix](https://github.com/Textualize/rich/pull/3470), [public log](public/rich-3470.review.json) and [captured check](public/rich-3470.final.json).

We then selected every correctly linked original case with a passing public smoke, at least one failing assertion in the original suite, and a passing reader check on the same first patch. Two cases qualified. Every new editor saw the same highlighted log, source view and starting file as the corresponding original editor. One instruction called for ordinary review. The other asked the editor to state what each check expected and decide which expectation the issue supported. Both allowed keeping the current patch. The prompts, allocation and scoring were frozen before these 32 generations. [Follow-up protocol](../../repair_check_pilot/CONFLICT_PROTOCOL.md) and [all repeated outcomes](conflict/summary.json).

| Publicly selected issue | Keep the starting file | Ordinary review | Compare the expectations |
|---|---|---:|---:|
| Rich #2563, console capture | Pass | 1/8 passed, 7 edits | 8/8 passed, 0 edits |
| isort #1854, spacing after comments | Fail | 0/8 passed, 6 edits | 0/8 passed, 2 edits |

Rich motivated the experiment. Its two checks explicitly disagreed about the same captured text. The isort case qualified on the observed test statuses. Its public suite reported eight failures across several behaviors. The reader asked isort to preserve one blank line in an input that already had one. The upstream test also required it to remove excess blank lines and honor a setting of zero. A passing reader check therefore gave the editor little evidence about those cases. The repeated calls measure how editors responded to these two fixed sets of evidence. Generalization to a new issue remains open. [Reader check](public/isort-1861.final.json) and [upstream spacing test](https://github.com/PyCQA/isort/blob/4e23fcf517ca654bf4a9826ed771b390f5012bd5/tests/unit/test_isort.py).

## The matched handoff comparison

SWT-Bench previously evaluated issue-derived tests as filters for candidate fixes. Our measured outcome is the subsequent editor's submitted source. A check can reveal a defect and the next editor can still leave it unresolved. [SWT-Bench paper](https://proceedings.neurips.cc/paper_files/paper/2024/hash/94f093b41fc2666376fb1f667fe282f3-Abstract-Conference.html).

Every condition had the original issue, the same known production filename, a bounded view of its source, a shared first candidate, and a log of actual public commands. Each condition had two model work slots after the initial edit. Ordinary review could use the first slot for analysis, an edit suggestion or a runnable check. The two reader conditions used that slot to discover a public behavioral assertion. The last editor received the exact reader check and observation either in the log or moved to its top. Comparing those last two conditions changes presentation alone. The primary endpoint was the next submitted source file passing independent upstream regression tests on a runnable scope. [Intake protocol](../../repair_check_pilot/PROTOCOL.md) and [frozen inputs](intake.json).

| Issues evaluated | First patch | Ordinary review and log | Reader check in log | Same check highlighted |
|---|---:|---:|---:|---:|
| Original frozen ten | 2/10 | 1/10 | 1/10 | 1/10 |
| Nine with supported issue links | 2/9 | 1/9 | 1/9 | 1/9 |
| Separate chronological Arrow replacement | 0/1 | 1/1 | 0/1 | 0/1 |
| Corrected ten across four repositories | 2/10 | 2/10 | 1/10 | 1/10 |

Ordinary review fixed the replacement issue about accepting a decimal timestamp. Only that issue separated ordinary review from either reader arm in the corrected set. Removing Arrow eliminates that difference. The two ways of presenting the reader check gave identical pass/fail outcomes on every corrected issue. The sample is too small to establish equivalence. [Replacement records](corrected-row/summary.json) and [paired original results](summary.json).

| Corrected issue | First | Ordinary | Check in log | Highlighted |
|---|---|---|---|---|
| Arrow #1062, Russian quarter formatting | Fail | Fail | Fail | Fail |
| Arrow #1056, Russian seconds plural | Fail | Fail | Fail | Fail |
| Arrow #1033, decimal timestamps, follow-up | Fail | Pass | Fail | Fail |
| pyparsing #279, case-insensitive close matching | Fail | Fail | Fail | Fail |
| Rich #3517, table highlighting | Pass | Pass | Pass | Pass |
| Rich #3417, dataclass pretty printing | Fail | Fail | Fail | Fail |
| Rich #2563, console recording | Pass | Fail | Fail | Fail |
| isort #2174, invalid hanging-indent output | Fail | Fail | Fail | Fail |
| isort #1976, spacing in type stubs | Fail | Fail | Fail | Fail |
| isort #1854, extra lines after comments | Fail | Fail | Fail | Fail |

The independently discovered check failed on the original code and passed on the accepted repair for six of ten corrected issues. On three of eight incorrect first patches it exposed an actual failure also absent on accepted code. Two raised exceptions and one failed an assertion. One strict mechanical extraction of a self-contained assertion or interactive example from the original issue separated the two pins. Reports with prose-only expectations and incomplete snippets count as unavailable under that baseline.

On the corrected first patches, the ordinary smoke and public suite were both green six times and five of those patches failed independent grading. The reader check was green four times, including two incorrect patches. Requiring both to pass approved two patches, one incorrect. These denominators include the two initially correct patches and eight incorrect ones. Each green result refers to a particular command and expectation. [Green-approval rule](../../repair_check_pilot/GREEN_CHECK.md), [actual original logs](green-approval.json) and [corrected totals](all-results.json).

Omitting one textual hunk at a time from multi-hunk accepted patches produced eight constructed variants on three correctly linked issues. Seven failed independent grading. Some reader checks raised exceptions even on the accepted code, so a raw exception count would overstate diagnostic value. These variants did not add issues or model repairs to the primary comparison. [Original variants](summary.json) and [replacement variants](corrected-row/summary.json).

## An intake error that passed both source controls

The original design called for up to twelve issues. We screened 549 PR records to the stopping points of the original and reserve frames. Twenty reached code qualification and ten passed it. The original frame contributed three Arrow, one pyparsing and three Rich tasks. Mistune contributed none. The reserve contributed three isort tasks. None of the six metadata-eligible tqdm tasks produced a usable differential under the recorded Windows test runtimes. Tests that failed on accepted code, failed at collection, or passed on both pins could not qualify an issue. [Reserve rule](../../repair_check_pilot/INTAKE_EXTENSION.md) and [complete stopped intake](intake.json).

The original fallback parser also accepted a closing-reference example inside an HTML comment. It assigned Arrow issue 703, about parsing midnight, to PR 1181, about Korean spelling. The private locale tests genuinely failed on the base commit and passed on the accepted change. The reporter's midnight examples already worked on **both** pins. GitHub records PR 705 closing the issue in November 2019. PR 1181 merged in October 2024 and had no native closing reference. We kept the mislinked row in the frozen analysis, showed the nine-row sensitivity and ran the next qualifying aligned Arrow issue under the original editor contract. [Issue and closure](https://github.com/arrow-py/arrow/issues/703), [unrelated PR](https://github.com/arrow-py/arrow/pull/1181), [source replay](case-evidence.json) and [correction rule](../../repair_check_pilot/LINK_AUDIT_PROTOCOL.md).

| PR metadata sample | PRs | Native or raw-text pairs | Native or visible-text pairs | Comment-only pairs removed |
|---|---:|---:|---:|---:|
| Original six repositories, 2018–2024 pool | 965 | 533 | 452 | 81 |
| Same six repositories, held-out 2025 window | 154 | 44 | 38 | 6 |
| Four additional repositories, held-out 2025 window | 281 | 87 | 87 | 0 |

All 87 removed pairs pointed to that same template example. They occurred on 81 of 200 Arrow PRs in the first pool and six of 15 in the later Arrow window. No native closing link depended on a comment-only textual reference in these samples. The four new repositories supplied no replication of the artifact. A collector can remove HTML comments before fallback text matching and retain native links. We have measured this parser and these PR pools. We have not audited any third-party benchmark built from them. [Per-repository counts and target IDs](link-audit.json).

## Cost, reproducibility and limits

The original comparison used 60 fresh model calls, the replacement six, and the conflict comparison 32. All 98 returned terminal usage, for 887,219 reported input-plus-output tokens. Shared work is charged to each arm below, so arm totals address deployment choices and cannot be added to recover the actual provider total. Model sessions and public executions were timed. Evaluator costs are separate. The subscription exposed no dollar debit or immutable backend revision. [Reconciled results](all-results.json).

| Corrected ten, per deployed condition | Tokens | Model session seconds | Public execution seconds | Final formatting seconds |
|---|---:|---:|---:|---:|
| Ordinary review and log | 270,583 | 364.9 | 146.1 | 0.97 |
| Reader check in log | 270,073 | 359.7 | 144.3 | 0.99 |
| Same check highlighted | 269,530 | 350.2 | 144.3 | 0.99 |

All actors used gpt-5.6-luna at low effort, an empty native session and the pinned client. All arms received the repair filename. Long files were excerpted. Three of ten corrected first edit proposals were syntactically invalid and left the file unchanged. Sample intake, the line-edit interface and scoped upstream tests constrain the conclusions. This trial did not measure native agent performance, production-scale automation or repeated compression.

Each of the 44 genuine first/final submissions across the original pilot and replacement had its grade repeated from the saved edits. They represented 20 distinct issue/source combinations. Counts and named failures matched. The 32 submissions in the conflict follow-up represented 15 distinct sources. Repeating those upstream grades reproduced every recorded outcome as well. The cold audit reconstructs the source submissions, checks the recorded grades and verifies that relocating the reader's log entry preserved its contents. [Reproduction instructions](../../repair_check_pilot/README.md), [original regrades](regrade.json) and [replacement regrades](corrected-row/regrade.json).

The next test is whether an editor can resolve this kind of disagreement on fresh issues more accurately than simply keeping the first patch. Recruit conflicts from public evidence alone, include both passing and failing starting patches, and score preserved repairs and new repairs separately.

[Independent checks of the submissions, committed evidence and handout](VERIFICATION.md)

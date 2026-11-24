# Which repairs could a better handoff have saved?

Only **three of ten issues** had a passing submission anywhere among the
first patch and three later editors. Keeping every first patch passed two.
Always taking ordinary review also passed two. Ordinary review fixed an
Arrow decimal-timestamp bug and broke a working Rich console fix. The same
headline score hid both decisions. Seven issues needed a different patch.
[Ten issues and independent grades](../repair_check_pilot_2026-11-23/REPORT.md)

## What the existing log could tell the next editor

Rich issue 2563 asked what happens to text printed during a console capture.
The working patch returned `Hello` from the capture and kept it out of the
recording. An old public test expected the recording to contain it as well.
The issue-derived reader check asserted both outputs on the same console.
The accepted upstream tests independently graded the submitted source.

| Rich submission | Failures among 91 executed public cases | Issue-derived check | Independent grade |
|---|---:|---|---|
| Keep the first patch | 1 | Pass | Pass |
| Ordinary revision | 9 | Exception | Fail |
| Reader check supplied in the log | 0 | Assertion failed | Fail |
| Same check highlighted | 0 | Assertion failed | Fail |

All four sources are distinct. All four public suites also skipped the
same seven cases. One number in the existing log distinguished the first
patch from the ordinary revision even though **both commands exited with
failure**. A grader given only that exit flag must give those two files
the same verdict. Their independent grades differ. The two reader-guided
revisions illustrate the limit of the failure count.
Both made the public suite fully green on the executed cases and
broke the requested behavior. Repeating the reader's check exposed that
regression on both. [Saved checks, source identities and grades](../repair_check_pilot_2026-11-23/grades/rich-3470.json)

## What it cost to choose a patch

We fixed a rule that keeps the first patch when a check that passed there
fails on the ordinary revision. Its control stops before ordinary review
whenever the check already passes. The published issue grades and the Rich
conflict were known. The failure-count control was added after inspecting
the one-to-nine increase. It compares changed files only, with the same
command, executed count and skip count, and no collection errors.
[Original rule](../../repair_check_pilot/PATCH_SELECTION_REPLAY.md) ·
[Later count control](../../repair_check_pilot/PUBLIC_FAILURE_COUNT.md)

| Decision | Corrected ten passed | Original ten passed | Calls charged on corrected ten | Reported tokens charged | Extra revision rechecks |
|---|---:|---:|---:|---:|---:|
| Keep first | 2 | 2 | 10 | 89,678 | 0 |
| Take ordinary review | 2 | 1 | 30 | 270,583 | 0 |
| Stop if ordinary suite passes | 1 | 1 | 18 | 163,105 | 0 |
| Reject a change from passing to failing ordinary suite | 2 | 1 | 30 | 270,583 | 1 |
| Stop if ordinary reviewer's check passes | 2 | 1 | 26 | 235,328 | 0 |
| Reject a regression on ordinary reviewer's check | 2 | 1 | 30 | 270,583 | 0 |
| Stop if reader's check passes | **3** | 2 | 32 | 286,896 | 0 |
| Reject a regression on reader's check | **3** | 2 | 40 | 359,231 | 1 |
| Reject an increase in ordinary test failures | **3** | 2 | 30 | 270,583 | 2 |

The last three rows selected the same submitted source on every corrected
issue. In the ordinary arm, only Rich and the corrected Arrow issue had
changed files. Public smoke and suite executions on those two revisions
took 10.2194 seconds in the archive. That is incremental local work. The
token totals sum the original receipts for the model stages each policy
requires, including discovery. There were zero new calls and no new
end-to-end timing. The original ten overlap the corrected ten on nine
issues and include the previously documented mislinked Arrow task.

The two historical reader arms each passed one corrected issue. Applying
the same count rule to their revisions retained that score in both arms.
It rejected one isort revision and one Arrow revision, respectively. Both
starting files also failed there. On the motivating Rich issue, the
count rule accepted both wrong revisions. Four reader checks passed on
the first file in the corrected ten, including two independently failing
patches. Passing the check alone was insufficient to certify a repair.
[All decisions, costs and cohort memberships](replay.json)

## What the Arrow editors could see

On three of the eight incorrect first patches, the reader produced a check
that failed on both the original source and the first patch, and passed
on the accepted fix. All three were Arrow issues. Ordinary review repaired
the decimal-timestamp issue. We inspected the other two after grading.
Both issue titles named Russian, both involved `arrow/locales.py`, and
both accepted changes were inside `RussianLocale`.

| Issue | Source lines visible to each final editor | Lines of the relevant class visible | Accepted source change |
|---|---:|---:|---|
| Russian plural for seconds, #1056 | 711 | 0 of 79 | Replaced two lines |
| Russian quarter formatting, #1062 | 656 | 0 of 83 | Inserted six lines |

All three editors per issue had those omissions, including the editors
who received the failing check. We matched every numbered line in each
sent packet to the reconstructed first submission. On both pinned base
checkouts, `rg -ni '^class .*russian' arrow/locales.py` returned one
definition at line 1481. This demonstrates an inexpensive way to reach
the missing implementation. The effect of showing it to an editor remains
unmeasured. Both cases involve the same class and a supplied filename.
[Reproducible source audit](../../repair_check_pilot/source_visibility.py) ·
[Actual editor packets](../repair_check_pilot_2026-11-23/packets/final.json.gz)

## Where this applies

For a study that compares several edits of the same file, keep the
incumbent as an explicit option. Count fixes gained and working patches
lost. On a fixed collection, the largest possible number of successes
from choosing among saved submissions is the number of issues with
**any** passing submission. Independent grades give this ceiling after
the study. An editor can act only on evidence available at decision time.

Here the first patch and ordinary revision already covered all three
attainable successes. Both the additional reader and a simpler use of
the command log preserved the known Rich fix. A distinct reason to
preserve an issue-specific check is visible in Rich's other two revisions,
where it detected an error despite a green suite. Both observations come
from one issue. For the seven remaining issues, a useful test would give
an editor an observable failure and measure whether it can produce the
first independently passing patch. That comparison needs fresh issues.

## Reproduction

An isolated Python process reproduced the replay from 108 Git blobs at
`dc8485f3` (570,379 bytes). An independent calculation used the original
public observations, model receipts and repeated upstream grades to check
the count-based choices and the tokens charged to the selected stages.
Counting every combination of one of four saved labels per issue gave
the same ceilings of three on the corrected ten and two on the original
ten. Sources can coincide across labels.

Repository-wide unit discovery covered 1,553 test IDs. Reconciliation gave
1,510 passes and 43 skips. This includes 284 historical tests run with
their legacy import path, four wrapper tests with the existing project
test interpreter, and eight dashboard tests with local loopback access.
The repository scientific validator passed 301 check categories. The
separate Arrow audit binds all six excerpts to their model receipts and
both reconstructed first submissions to their independent grade records.

Run the replay from the repository root.

```powershell
python -m experiments.dependency_memory.repair_check_pilot.patch_selection
python -m experiments.dependency_memory.repair_check_pilot.source_visibility
```

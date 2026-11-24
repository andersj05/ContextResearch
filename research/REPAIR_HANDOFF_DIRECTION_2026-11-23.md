# Which observation changes the next repair?

November 23, 2026. Research recommendation and retrospective feasibility
check. The proposed editor comparison has not been run.

**Study whether a second editor can recognize and correct a plausible but
incomplete patch using a check obtainable from the original issue.** A
reported crash can disappear while the operation still produces the wrong
result. A useful handoff would give the next editor a way to observe that
difference and decide whether to keep working.

## How much opportunity was there in the earlier benchmark?

Only four of the 89 evaluated patches exceeded the two-ID capacity. Three
were attempts on TOMLKit #677. Each failed the same twelve parameterizations
of one test function. The fourth, TOMLKit #705, failed three cases in two
functions. None of the 39 failing case occurrences had an exact name in
the public suite collected in the original task qualification. This is a
comparison of collected names. The underlying behavior could still be
probed with public APIs. Feeding the grader's names to an editor would give
it clues from tests that the original actors could not see. [C93]

If two policies act identically on the other 85 fixed patches and differ
only on overflow, even rescuing every overflow could increase binary repair
success by at most **4/89, or 4.5 percentage points**, on this archive.
Repeating those patches gives more attempts on the same two issues. It
does not provide more independent repair problems. [Earlier transfer](../experiments/dependency_memory/results/paired_receipts_2026-11-18/TRANSFER.md)
and [case-name audit](../experiments/dependency_memory/results/repair_handoff_direction_2026-11-23/feasibility.json).

## A public example that distinguishes partial fixes

TOMLKit issue #675, fixed by PR #677, reports a bulk update that should
complete and serialize. The reporter later described an untouched setting,
`d = 1`, disappearing after two assignments. That clarification came after
a contributor discussed a proposed fix. We used both observations for this
development check. A future initial-issue comparison must timestamp its
inputs and keep later comments out of the initial context. [Original issue and discussion](https://github.com/python-poetry/tomlkit/issues/675)

We reran the public operations on the pinned base, accepted production
source and all four saved candidate patches. No evaluator test was copied
into a probe. We compared the outcomes with the old independent grades.

| Source | Bulk update and dump completed | Untouched value survived bulk update in memory and serialized output | Earlier candidate grade |
|---|---|---|---|
| Original source | No, `IndexError` | Operation raised | — |
| Accepted fix | Yes | Yes | — |
| Round 1, bundle | Yes | No | Fail |
| Round 1, reader | Yes | No | Fail |
| Round 2, bundle | Yes | Yes | Pass |
| Round 2, reader | No, `IndexError` | Operation raised | Fail |

The crash-only check let two incorrect patches through. Checking the
untouched setting as well rejected all three incorrect patches and
accepted the one passing patch. The separate-assignment example serialized
on all six sources and preserved the setting only on the accepted fix and
the passing candidate. A first exploratory replay held a table proxy
across edits and changed the original base behavior. The reported replay
looks up the table afresh, as the issue did. This issue was chosen after
its grades were known. The four candidates came from a study whose authored
prompt already mentioned sibling preservation. This establishes a
diagnostic distinction on one issue. Its effect on an editor is unknown.
[Replay and source bindings](../experiments/dependency_memory/results/repair_handoff_direction_2026-11-23/feasibility.json)
and [earlier actor contract](../experiments/dependency_memory/results/decision_tools_fresh_2026-11-06/CONTRACTS.md).

There is a precise next question for the theory. Group candidate patches
by whatever observations a receiver can see. A decision rule that must
accept every known-good candidate can reject a bad candidate only when
its group contains no known-good candidate. Rejecting exactly those groups
attains the bound on that fixed candidate set. Here the crash-only signal
put two bad candidates in the same group as the good one. The untouched
value separated them. In a larger pilot, estimate how many *previously
indistinguishable* bad candidates each additional public check separates
per unit of discovery and execution cost. Use fresh candidates and
independent grades to evaluate any check selected using earlier examples.

## The next experiment

1. **Screen fresh issues.** A practical first allocation is three
   consecutive eligible issues on each of four new repositories. This
   twelve-issue pilot estimates feasibility and calibrates the later trial.
   Freeze intake before seeing candidate grades. Keep the original issue,
   public checkout and a first editor's ordinary candidate and command log.
   A separate reader can use that public material to produce one runnable
   check with an input, operation, expected behavior and observed output.
   Compare it with the issue's own example and ordinary public tests.
   The evaluator can privately score the check on the original source,
   accepted fix and independently graded partial patches. Record the
   inability to find a check, checks that reject a correct patch, discovery
   time and token cost. Report results per issue and for the entire intake.
2. **Pair three fresh editors on the same frozen candidate.** Arm A gets
   the original issue, ordinary searchable command log and reruns. Arm B
   adds the reader's exact commands and observations to that log. Arm C
   has the same log and the same check, highlighted with the command and
   expected behavior at handoff. All can inspect the same source, write
   their own checks and rerun. Budget B and C for the full cost of discovery
   and charge C for preparing its handoff. Count unsuccessful searches in
   both. Use independent sessions and keep the reference repairs and grader
   cases private. Freeze the time allowance, model, assignment and analysis
   before starting. Use observed public evidence for any deployment trigger.
3. **Grade the next submission.** The primary outcome is an independently
   passing patch within the same total work allowance. Secondary outcomes
   are elapsed time, tests rerun, regression on an initially correct patch
   and which edit immediately followed the observation. Count independent
   issues as units, show paired differences and repeat the estimate leaving
   out each repository. Choose a practical decision threshold and adequate
   sample size from a separate calibration before a confirmatory run.

If B improves on A with costs included, acquiring the check earned its
keep. If C also improves on B, placing the check in the handoff made a
further difference. Keep the ordinary log if the paired uncertainty
interval rules out the prespecified practically worthwhile quality gain
and neither intervention improves time at comparable quality. A wide
interval leaves the question open. A benefit confined to
preselected failing candidates establishes a conditional result only.
SWT-Bench already evaluates issue-derived tests as filters for proposed
fixes. The new endpoint here is the subsequent editor's independently
graded repair under an equal total work allowance. [SWT-Bench](https://proceedings.neurips.cc/paper_files/paper/2024/hash/94f093b41fc2666376fb1f667fe282f3-Abstract-Conference.html)

For the separate repeated-compression question, use a genuine later
clarification like the untouched-value observation. Match issue evidence,
timing, rerun access, and final handoff size. Compare the usual early cut
with a receiver whose first editor can retain the entire trace until the
clarification arrives. Check whether the two policies can actually deliver
different evidence before spending model calls. [Successive-cut result](PAIRED_RECEIPT_LIMITS_2026-11-18.md)

The retrospective check can be reproduced from the repository root.

```powershell
python -m experiments.dependency_memory.paired_receipts.public_handoff check
```

An export made solely from committed Git objects at `eb6a1d80` reproduced
the four overflow records and both public operations on all six source
states.

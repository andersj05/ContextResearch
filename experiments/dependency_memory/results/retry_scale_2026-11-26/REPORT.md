# Which check should earn another editor turn?

A useful piece of agent memory is a **test that previously caught a patch after the public examples passed**. On two real reviews, a single input chosen from earlier editors’ failures exposed 32 of 33 later public-passing patches that disagreed with historical behavior. An expert-selected example caught the same 32. Counting only new, distinct implementations reduced the comparison to four detections among five. In the fresh exercise study, the rule succeeded only where independent editors repeated a mistake. [One-page design brief](../../../../output/pdf/agent-check-selection-2026-11-26.pdf) · [Cross-cohort replay](review-replay.json) · [Prospective exercise replay](next-check.json.gz)

## Which test should an agent run before stopping?

We assigned four fresh editors to each of 32 Python exercises. Every editor saw the task, starter and up to three public tests. We evaluated all initial submissions on the original suite. For each public-passing patch with complete test results, the selector bought one private test. It chose the test that had caught the most earlier public-passing patches on the same task. Ties followed upstream order, including the first patch on a task. Replicate order and budgets were fixed before observing the answers. The deeper review replay trained on a November 24 cohort and froze its choice before scoring a separately launched November 25 cohort at the same review. [Selection protocol](../../retry_scale/NEXT_CHECK.md) · [Review replay design](../../retry_scale/REVIEW_REPLAY.md)

| Evaluation group | Public-passing patches | Wider failures | First test caught | One uniform test, expected | One history-selected test caught |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fresh exercises with complete grades | 115 | 5 | 0 | 0.44 | 3 |
| Later Click review editors | 15 | 15 | 0 | 2.50 | 15 |
| Later SymPy review editors | 18 | 18 | 0 | 1.77 | 17 |

Four distinct List Ops implementations all folded a list from the wrong direction for a noncommutative operation. After the first such failure, the next three patches were caught. The first Markdown failure, on closing a list between paragraphs, had no predecessor. Trying the first three private tests caught zero of the five. The history rule caught three at either budget. A hindsight choice of one fixed test per exercise could catch all five. One added check on each of 115 patches took 9.61 milliseconds summed for upstream order and 9.99 milliseconds for history in the local in-memory grader. Each figure sums method-level median times over three repetitions and excludes process startup and history collection. [Selected methods and misses](next-check.json.gz) · [Measured local check costs](check-time.json.gz)

The review training cohorts contributed 13 public-passing Click and 12 SymPy proposals, or five and four distinct methods. Click’s chosen input asked for help text for choices containing a duplicated value. SymPy’s chosen input printed an unevaluated reciprocal. Each choice matched the detection count of the prior expert-selected example. On the 12 later editors whose prompts lacked a new historical example, the history-selected check caught all 12. Only five later distinct methods were absent from the earlier proposals. It caught three of three on Click and one of two on SymPy. The last SymPy failure appeared only in the wider 96 inputs, outside the 48 available to the selector. At a three-test budget the first three tests already caught 17 on SymPy and still caught zero on Click. All 33 later patches had a wider failure, so this cohort gives no estimate of rejecting good review patches. These are reused cohorts on two known reviews. [Exact inputs, baseline comparisons and source fingerprints](review-replay.json)

We also enumerated all 2,304 ways to choose one of 48 inputs for each review. Forty choices reached the observed total of 32. All eight Click inputs tied for best coverage in training caught the same 15 later failures. All five SymPy training ties caught the same 17. The source-order tie break had no effect on the result. These are counts of test choices on two fixed reviews. [Exact choice distribution](choice-sensitivity.json)

## What happens after the agent receives feedback?

Seven distinct failing implementations each received two fresh editors. The seven included every eligible List Ops detection and every detected, distinct later review implementation absent from the training cohort. Both editors saw the same incumbent and learned that an extra regression check failed. One also saw the input, expected result and actual result. Every starting patch failed the selected example. For List Ops, full success required the upstream suite. For Click and SymPy, it required the public review assertions and all 144 historical comparison inputs. [Frozen disclosure rules](../../retry_scale/WITNESS.md) · [Matched starting patches and packet hashes](witness-freeze.json)

| Feedback | Selected example fixed | Full grade passed | Actual tokens | Summed editor-seconds | Median assignment |
| --- | ---: | ---: | ---: | ---: | ---: |
| Failure notice | 1/7 | 0/7 | 33,033 | 217.76 | 34.32 s |
| Notice, input, expected and actual result | 6/7 | 2/7 | 28,676 | 126.96 | 16.21 s |

Both complete repairs were List Ops implementations. The concrete example fixed the review input on all three Click incumbents and the one SymPy incumbent. None of their resulting patches passed the wider grade. Across all stages we observed 169 science turns and two calibrations, all metered, for 677,623 reported tokens. [Final grades and measured time](witness-results.json) · [Turn receipts](witness/episodes/)

**One Click repair fixed 48 previously failing inputs and broke 48 previously passing inputs.** Its failure count stayed at 48 out of 144. The other two Click edits given the concrete example introduced 44 and 60 new failures. SymPy’s example-guided edit reduced 17 mismatches to four without introducing one. Saving the identities of passing and failing inputs lets an agent distinguish these outcomes. A post-hoc replay tried the first previously passing input and the closest previously passing input in the original 48-case pool, counting unequal argument positions and breaking ties by fixture order. Both chose the same input and missed all four regressions among the five repairs that passed the selected example. These data support a wider acceptance check and leave the best cheap protection rule open. [Matched inputs gained and lost](witness-changes.json) · [Exploratory protected-input comparison](passing-guard.json)

## When can a checker waste an editor turn?

The original native cohort returned 128/128 metered first patches using 483,986 reported tokens, 1,605.17 summed editor-seconds and 601.37 seconds from first admission to last completion. Median assignment time was 10.84 seconds. The primary grader recorded 110 full-suite passes, 15 failures and three unknowns. An offline replay allowing the three implementations to import Python’s standard-library random-number helper passed all three. The frozen comparisons retain their original grade. Eight fresh patches across two exercises gave different, independently valid answers on public inputs. All eight occurred among the 16 editors on four tasks selected for observed tolerance. None occurred among the other 112 assigned editors, which include the three primary unknowns. The sample intentionally favored this failure mode. [Assignments and environment](actor-freeze.json) · [First-patch grades](editors-grades.json.gz) · [Runtime sensitivity](rng-sensitivity.json.gz) · [Timing](accounting.json)

We selected 24 distinct real starting proposals, including seven different valid alternatives, ten public-test failures and five private-only failures. Each retry rule started with the same patch. Both sent all ten public failures for repair and left the five private-only failures in place. Each had one independent fresh edit when it requested one. An incumbent kept its original grade at zero calls. [Selection and dispatch](repair-freeze.json) · [Repair grades](repairs-grades.json.gz)

| Decision on the same 24 patches | New calls | Valid alternatives sent back | Final full-suite passes | Would request another edit |
| --- | ---: | ---: | ---: | ---: |
| Keep every incumbent | 0 | 0 | 9 | — |
| Require literal public reference output | 17 | 7 | 13 | 7 |
| Use the official public tests | 10 | 0 | 14 | 5 |

The seven unnecessary calls consumed **30,923 tokens and 132.40 summed editor-seconds**. Every starting implementation passed the full suite and its alternative satisfied the documented contract on the input that triggered the retry. Every repaired alternative still passed. The one-patch difference in total pass counts arose on a public-failing incumbent where both rules asked independent editors for the same repair. Both rules missed all five private-only failures. Subscription dollar charges and checker authoring time were unavailable. [Matched outcomes and actual costs](accounting.json) · [Metered participant receipts](repairs/episodes/)

## How much tolerance should a checker learn?

We enumerated all 142 practice exercises in the pinned track. The local one-file, module-function interface admitted 105. All 105 workers completed. Of 1,504 methods, 1,503 passed ordinarily and one upstream test skipped. Repeated observations identified 1,197 stable returns. Deterministic interventions produced 2,618 changed-return occurrences and 2,555 distinct call/output pairs. One unstable intervention was excluded from the classifier comparison. These are changes to an observed return within one method, distinct from modifying a whole program. [Pinned source and license](track-sources.json.gz) · [Eligibility](track-frame.json) · [Raw observations](track-observations.json.gz) · [Upstream code](https://github.com/exercism/python/tree/479f11b44b02337b0413e805b948491c2179615a)

On held-out test methods, 31 interventions passed upstream and 930 failed. Learn tolerance per exercise, function and operation only after two distinct passing training methods and zero training rejections. Use literal equality elsewhere. The blanket rule tolerated every listed formatting, ordering and one-step numeric perturbation. [Scoring and sensitivities](track-analysis.json)

| Decision rule | Upstream passes rejected / 31 | Upstream failures accepted / 930 |
| --- | ---: | ---: |
| Literal equality | 15 | 0 |
| Blanket tolerance | 1 | 384 |
| Function-specific evidence | 1 | 0 |

A cold-start replay removed every training example from the target exercise and pooled results by return type and transformation. It made exactly the same decisions as literal equality on these 961 held-out changes. The improvement depended on knowing the contract of the particular function. [Cross-exercise sensitivity](unseen-function.json)

Counting each distinct held-out input and proposed output once gave 13, 1 and 1 upstream passes rejected, and 0, 369 and 0 failures accepted. Splitting by input instead of method, the learned rule matched all 20 upstream passes and all 805 upstream failures. Differences from literal equality in the primary split occurred on four tasks. These results measure agreement with the existing checker on selected transformations. They do not certify a new equivalence rule for all inputs. [Held-out scores and task breakdown](track-analysis.json)

The independent contract audit inspected 40 accepted distinct changed returns across tasks and operations. Twenty-six satisfied a documented equivalence, two violated the requested verse count, and 12 had unresolved ordering or input-domain language. The last held-out disagreement was a duplicated verse. A range test built its expected text by calling the same function for a single day and reading element zero. It silently discarded the extra verse. Two identical call/output pairs received opposing upstream verdicts in different test contexts. For an output-only decision, each such group incurs at least the smaller of its pass and failure counts. Choosing the majority separately in every group attains that bound, giving an exact minimum of two disagreements across these resolved occurrences. A correct task-level judge can deliberately disagree with a fixture. [Audited witnesses](contract-audit.json) · [Conflicting test contexts](track-analysis.json)

## What does an observed retry establish?

**Agent benchmark traces.** Four fixed release shards supplied 1,024 sampled trajectories from 34 issue instances, 21 repositories, 34 released model labels and six scaffolds. We recognized 6,035 test-command invocations in 894 episodes. The receipts supported 680 runner failures, 58 test errors, 120 dependency diagnoses, 73 collection failures and 126 other command failures. Of 1,057 such events, 544 were followed by a test command. Only 89 later repeated the identical command and working directory. Four had only classified reads or no intervening tool operation and no unclassified side operation in the command. Of those four, one later showed success, two failed and one was unresolved. Three were immediate. No pair supplied aligned wall timestamps. The one available tool duration among the four was 126.73 seconds. Different commands may run equivalent tests and the commands themselves can affect state. [Release](https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories) · [Sample and source hashes](trace-shards.json) · [Command results and within-project breakdown](trace-summary.json.gz)

The original extraction missed a Go test after an embedded script and a module-qualified Gradle invocation. It also mistook a formatting-plus-test command for a clean rerun. We preserved the original extractor in commit `2a2ea2ea`, reviewed 40 recognized and 40 keyword-excluded commands, then reviewed a disjoint 20+20 sample after revising it. In that validation sample all 20 recognized commands requested a runner and no excluded command did. The outcome label agreed with inspection on 17/20. Two setup failures were unresolved and a mixed command reported both a missing utility and passing Go tests. This is a single-researcher receipt audit. Ad hoc scripts and equivalent command strings remain outside the measured retry rate. [Manual labels and disagreements](trace-audit-results.json) · [Fixed validation sample](trace-validation-sample.json)

**Public CI.** The agent-associated replication table held 71,241 joins for 69,434 unique workflow IDs. All 800 requested historical endpoints returned HTTP 404. Their original retry outcomes remain unknown. A separate 14-day listing from the 24 prespecified repositories returned 44,903 pull-request workflow runs, including 1,423 with repeat attempts. The 320 sampled reruns all had matching workflow identity and trigger SHA on attempts one and two. Of these, 165 first required an action, 131 first failed, 22 were cancelled and two succeeded. Among the 131 initial failures, 55 next succeeded, 64 failed again, and 12 were cancelled or failed to start. These recent workflows carry no agent attribution. Neither the author of a rerun nor the cause of recovery is established. [Archived release](https://doi.org/10.5281/zenodo.17867301) · [PR workflow frame](ci-recent-frame.json.gz) · [Paired attempts, costs and bounds](ci-analysis.json) · [GitHub rerun semantics](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs)

Among the enumerated recent runs, 2,651 stopped after one failed attempt. The 1,103 unsampled reruns leave a worst-case interval of 1.42%–29.81% for the share of initial failures observed to pass on their second attempt. Expanding the hash sample at its selection weight gives 7.56%. Both quantities concern what was rerun under existing practice. Ten sampled initially failing workflows supplied complete attributable timing of re-executed jobs with positive coverage. Their combined retry cost was 158,842 job-seconds. Median summed job time was 9,761 seconds versus a median span of 2,517.5 seconds. Parallel jobs account for the different units. Public benchmark command receipts and production workflow attempts answer different questions. [Job-level accounting](ci-job-times.json.gz) · [CI frame and coverage](ci-analysis.json)

The 24 recent CI listings paginated completely. Fifteen repositories had runs in the window and 38 of the 55 verified recoveries came from a single repository. Among the 80 job-level lookups, 35 workflows initially failed and ten supplied second-attempt executions satisfying the strict timing checks. This concentration and missing timing coverage limit transfer of the measured cost. [Repository breakdown](ci-analysis.json)

## How to use the result in an agent

The four observed regressions among review repairs that passed the selected example also give a finite limit on defending acceptance. Only three had any newly failing input among the 48 previously available inputs. With uniform draws from each incumbent's passing inputs, one, three and five guard tests would detect an expected 1.40, 2.56 and 2.88 of the four. These are exact sampling expectations on recorded outcomes. Across all possible samples, a miss occurs precisely when every draw comes from the inputs that still pass. Wider input coverage is necessary for the fourth case. [Guard choices and exact expectations](passing-guard.json)

For an agent working repeatedly on a stable interface, retain the test ID, input, permitted result, observed result and code or contract revision whenever a public-passing patch fails a wider check. On the next proposal, run one of those inputs before accepting. If it fails, show the mismatch to the repair editor. For acceptance, compare the identities of cases gained and lost against the incumbent on an independent suite. On these Click repairs, even the nearest passing input gave false reassurance. If a review changes the contract, update the expected result before reusing the record. [Selection implementation](../../retry_scale/next_check.py) · [Earlier evidence on changing requirements](../review_transfer_2026-11-24/REPORT.md)

The selection function accepts ordered test IDs and sets of failures from earlier public-passing proposals. Empty history falls back to suite order. A team can replay its existing patch ledger before giving the rule authority to request paid edits.

```python
from experiments.dependency_memory.retry_scale.next_check import choose_tests

tests = ["empty_list", "sum", "right_fold_division"]
earlier_failures = [{"right_fold_division"}, {"right_fold_division", "sum"}]
selected = choose_tests(tests, earlier_failures, budget=1)  # ["right_fold_division"]

failed_before_edit = {"right_fold_division"}
failed_after_edit = {"sum"}
new_regressions = failed_after_edit - failed_before_edit  # {"sum"}
```

## What is worth publishing?

The case for a technical note is the full path from a prior mistake to a selected check, a later real patch, a paid repair and independent evaluation of what still fails. History-based test prioritization, property testing and restarted builds all have established literature. The transferable contribution is the matched measurement and its failure boundaries. A production-wide gain remains open. The next independent replication should select new recurring workflows before observing their failure types, retain passing proposals for false-alarm measurement, and compare whole-task outcomes at the same wall-clock or invocation budget. [History-based test selection](https://www.cs.umd.edu/users/aporter/Docs/icse2002.pdf) · [QuickCheck](https://research.chalmers.se/en/publication/?id=237427) · [Restarted builds](https://arxiv.org/abs/2003.11772) · [Recent GitHub Actions study](https://arxiv.org/abs/2602.02307)

## Reproduce the analysis

The study package contains the [frozen sampling protocol](../../retry_scale/PROTOCOL.md), [editor launch contract](../../retry_scale/LAUNCH.md) and the [unchanged test-selection function](../../retry_scale/next_check.py). All science participants used a new isolated native session with tools disabled. The client executable was version 0.169.1, with requested model alias `gpt-5.6-luna` at low effort. The provider supplied neither immutable model weights nor a numeric generation seed. SHA-256 ranks determine allocations. Offline replay uses the saved hashes, labels and cohort records. The original parquet files are recoverable using the pinned release manifest. Reported token fields include cached inputs, and time spans from overlapping calls do not add across arms. [Participant records](actors/episodes/) · [Study evidence verification](../../retry_scale/verify.py)

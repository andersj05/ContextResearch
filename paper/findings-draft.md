# Before an agent forgets: inspect, retain, or recover?

Living findings draft v0.67 — November 26, 2026. Six previously unused reviews test which verification results deserve another editor turn. [One-page brief](../output/pdf/which-inputs-broke-2026-11-26.pdf) · [Fresh-editor report](../experiments/dependency_memory/results/guard_feedback_2026-11-26/REPORT.md) · [Manuscript](manuscript.md) · [Claim register](claims.csv)

## What is worth doing for coding agents?

**Measure how often a diagnostic can change what the editor sees.** Across 46 usable first proposals, final patches passed every held-out input on 37 with failure totals, 40 with change counts and 37 with concrete newly broken inputs. Only three proposals exposed a new failure. They shared one tabulate behavior. On those three proposals the respective scores were 0, 0 and 0. All 35 first proposals that passed the remembered input and the visible panel also passed their private checks. In the changed-input arm, keeping these patches would have avoided 35 of 46 final calls and 174,569 reported tokens. The replay yielded 38 complete patches versus 37 with every final call. [C138] [C139] [Matched results](../experiments/dependency_memory/results/guard_feedback_2026-11-26/TABLES.md)

**Check a replacement before discarding the working patch.** One retained passing input caught 21 unusable final edits in 138 local reruns taking 20.08 seconds altogether. All 21 broke module loading on the same tabulate review. Simply importing the submitted module caught the same 21. A replay keeping the prior patch on failure reduced withheld errors from 289 to 14 in the named-input arm. The more ambitious claim that agents generally need detailed regression examples remains open. [C141] [Import-only check](../experiments/dependency_memory/results/guard_feedback_2026-11-26/import-check.json.gz)

**Use a remembered failure to guide the edit. Judge the result on other behavior as well.** In seven paired fresh repairs, showing the input, expected result and actual result fixed the selected example six times, compared with once for a failure notice. Full success was two versus zero, both on List Ops. On Click, one edit fixed 48 failing inputs and broke 48 previously passing ones. Even the total number of failures concealed the trade. This is a case for retaining per-input results and testing the acceptance decision separately. We have a reproducible methods note and insufficient evidence of a general improvement in deployed coding agents. [C135] [Paired repair outcomes](../experiments/dependency_memory/results/retry_scale_2026-11-26/witness-results.json) · [Per-input changes](../experiments/dependency_memory/results/retry_scale_2026-11-26/witness-changes.json)

**Keep a small, executable record of a mistake likely to recur.** One test chosen solely from an earlier cohort’s public-passing failures caught 32 of 33 later wider failures across the Click and SymPy reviews. An expert-selected example matched it. Only five distinct later methods were absent from training, and four of those were caught. In the 128-editor exercise replication there were five private-only failures. Learning from history caught three, all repetitions of the same right-fold error. The result supports using failure history on recurring tasks with stable contracts. Transfer to unrelated tasks remains open. [C134] [Selections and held-out review outcomes](../experiments/dependency_memory/results/retry_scale_2026-11-26/review-replay.json)

**Check what the verifier permits before paying for a correction.** Eight full-suite-passing submissions on two tasks returned alternative valid answers. Literal matching sent seven distinct implementations for an additional 132.40 summed editor-seconds and 30,923 tokens. Learning tolerance per function also avoided the 384 upstream failures a blanket formatting rule accepted in the held-out exercise audit. The larger public CI and benchmark datasets measure how often different kinds of failures lead to checks being rerun. They cannot establish how often a model rewrite was unnecessary. [C132] [C133] [C136] [C137] [Costs and independent contract checks](../experiments/dependency_memory/results/retry_scale_2026-11-26/REPORT.md)

**Test what makes the agent spend its next turn.** In 16 fresh editors, a generalization of the timestamp repair-site check flagged zero natural edits. Our own grader, meanwhile, flagged a correct patch because it produced a different optimal subsequence. We tested that retry decision on strings and graph orders. Both retry rules sent two genuinely broken starting programs back for repair. Literal equality also sent both correct starting programs back, costing 56.95 summed editor-seconds and 8,232 reported tokens. All four final programs in each arm passed the behavioral checks. The literal rule still rejected its own four final outputs on the triggering examples. This supports a methods note on auditing retry decisions. A population claim needs a sample of real retry events drawn before inspecting their outcomes. [C128] [C129] [C130] [C131] [Study, costs and checker](../experiments/dependency_memory/results/repair_feasibility_2026-11-26/REPORT.md)

**A trace found a shared helper where the required repair was already impossible.** One editor added a Boolean guard to a timestamp helper outside the diff. The seconds example and all 19 selected upstream tests passed. In milliseconds mode, `False` and valid integer `0` both reached that helper as `0.0`. No rule based only on the arriving argument can distinguish them. A second-format check exposed the incomplete patch in under a second at the median. This is one verified repair-site counterexample with an elementary proof. [C127] [Patch, value checks and timing](../experiments/dependency_memory/results/review_search_2026-11-26/REPORT.md)

**Starting search from a reviewed function showed no patch advantage on the three reviews with complete comparisons.** Ordinary and function-guided search each passed 4 of 6 final patches. Failing-example search passed 3 of 6. The guided methods showed the historical outside test file on both permutation repeats, yet every permutation editor missed wider cases. On a fourth review both ordinary sessions stopped without a patch. Across all assignments, median end-to-end times were 12.6, 14.2 and 14.8 seconds respectively. [C125] [C126] [Matched results and measured costs](../experiments/dependency_memory/results/review_search_2026-11-26/restart/summary.json)

**A better ranking of the same two files has little room to help on the reviews we tested.** We screened 640 changes from four unfamiliar review projects and could score 69. Opening the latest reviewer’s file and filling from the current diff covered every file the next contributor edited on 47 changes. A chooser with perfect knowledge of the future could cover only 51 under the same rule of two slots and current-diff files. Of the 22 misses, four were ordering mistakes, eight needed more than two in-diff files and ten reached outside the diff. [C121] [C122] [Results by project and month](../experiments/dependency_memory/results/review_paths_2026-11-26/REPORT.md)

| Decision | What has earned its place |
| --- | --- |
| How should we save an agent’s time? | On 32 functions with authored bugs and all edit requests known up front, batching same-file edits with full source cut reported tokens 35.97% and preserved all 32 passing suites. In 72 separate bounded command handoffs, a plain log answered 18/36 without reruns, versus 9/36 for a rule that kept slower commands. Use these ordinary baselines when testing an agent. [Batching study](../experiments/dependency_memory/results/batched_context_2026-10-23/README.md) · [Command handoffs](../experiments/dependency_memory/results/handoff_model_2026-11-18/REPORT.md) |
| Can we trust the score? | On the same 18 SymPy patches, grading against an old expectation rewarded hiding the reviewer’s decision. The revised expectation rewarded showing it. This is worth a reproducible technical note. All three earlier decisions happened to be the last message. [Dated tests](../experiments/dependency_memory/results/review_transfer_2026-11-24/REPORT.md) |
| What did the math establish? | In the specified uniform four-bit example, an irreversible two-bit then one-bit handoff has exact error 9/32. A three-bit first handoff reaches 1/4. This is an existence result about timing and capacity. Applying it to editor tokens would require a separate model. [Exact finite result](../research/EXACT_CHAIN_OPTIMUM_2026-09-19.md) |
| Where is there room for a better tool? | Fourteen of the 15 outside-diff file occurrences already existed. The visible inline prose named two by basename and zero by full path. A search could in principle recover an existing file even when every current-diff ranking misses it. [C124] [Literal-name audit](../experiments/dependency_memory/results/review_paths_2026-11-26/mention-summary.json) |

Even perfect two-file ordering falls short of the ten-percentage-point improvement we required before spending on new editors. It could add 4.35 points in February and 8.70 in June over the simple rule. A third open beat the best possible two-file ordering 33 to 32 in February and fell short 18 to 19 in June. Relative to the actual two-open rule, the third slot cost 26 extra opens for three more complete lists and ten for one. We have yet to measure an agent’s search time, rework, or patch quality from this policy. [C123] [Budget comparison](../experiments/dependency_memory/results/review_paths_2026-11-26/comparison.json)

**Research decision.** Keep ordinary search as the comparison for future editors. Require a behavior check before treating an outside file in the next human commit as a necessary edit. A separate 300-comment screen found zero eligible reviews with an outside production edit under the fixed timing rules. The narrower lead is to predict whether a proposed edit site still has the information needed to treat neighboring inputs differently. Its predictive value on new reviews remains open. [C126] [C127] [Follow-up recruitment](../experiments/dependency_memory/review_search/NECESSITY.md)

## Which test was the editor supposed to satisfy?

In SymPy, changing the date of a single test reversed which handoff appeared to work. With the reviewer's decision, all 12 fresh patches passed the revised test and none passed the old one. Without the final decision, five of six passed the old test and none passed the revised one. These were the same 18 patches on the same checkout. The reviewer asked the printer to display an unevaluated denominator as `1/(3²)`. The old test required `1/9`. On Click the old substring check accepted both historical implementations of single-choice brackets. [C112] [C114] [Dated tests and patch-level evidence](../experiments/dependency_memory/results/review_transfer_2026-11-24/REPORT.md)

| PR | Decision only | Full review through decision | Final message withheld |
| --- | ---: | ---: | ---: |
| NetworkX #7750 | 8/8 | 3/8 | 0/8 |
| Click #2365 | 6/6 | 5/6 | 2/6 |
| SymPy #28696 | 6/6 | 6/6 | 0/6 |

Each cell counts editors whose method implemented the dated public behavior and passed the declared regression checks. Giving only the decision used 33.8%, 7.7% and 17.6% fewer total editor tokens than the full review on NetworkX, Click and SymPy respectively. The NetworkX quality difference shrank on Click and disappeared on SymPy. The final resolution helped relative to withholding it on every case. The two transfer cases came from reading an imbalanced independent frame for disagreements. All three decisions were the latest messages at the chosen cutoff. [C108] [C113] [New editor results](../experiments/dependency_memory/results/review_transfer_2026-11-24/summary.json)

Across 38 previously unexamined PRs we found two new exception assertions in 40 changed test files. One matched a phrase absent from the linked issue and parent implementation. Reusing the diagnostic the reporter had actually seen failed both upstream cases. Doubling only the spaces of the accepted diagnostic also failed both. Removing just the wording requirement let both edits pass, while the same tests still caught an incorrect exception class. No review in the 38 met the frozen definition of a second prospective request to raise. This independently tests the grading mechanism on another project. [C111] [SymPy wording controls](../experiments/dependency_memory/results/review_transfer_2026-11-24/wording.json)

The revised test also missed a regression. All 12 SymPy patches that saw the decision fixed ten of the incumbent's errors on a 48-input grid and broke the same five previously working integer reciprocals. Each matched 43/48. A one-condition change informed by these failures brought the first decision patch to 48/48 and 30/30 on additional inputs. All 13 Click patches that passed the public checks kept the incumbent's duplicate handling. The actual reversion restored an earlier method that printed repeated visible choices, which differed on eight grid inputs. [C115] [Input-level results and offline repair](../experiments/dependency_memory/results/review_transfer_2026-11-24/REPORT.md)

The case supports a short technical note with a runnable example. Grading with an obsolete expectation can reward discarding a decisive review message. Estimating how often this changes an agent evaluation requires an independently chosen population of reviews. [Related work](related-work.md)

## What did one observed output buy the next editor?

We selected one pre-review output that exposed a known failure on each of Click and SymPy. Among 36 fresh editors, showing the targeted example yielded 0/6 patches on each project that met the public checks and all 48 historical outputs. Showing a nearby example of equal token length yielded 0/6 and 1/6, respectively. Decision alone yielded 0/6 on each project. The SymPy packets differed only in the evaluation flag of a reciprocal. Both showed the same output. [C116]

Running the targeted call on the submitted patches flagged 15/15 public-passing Click patches and 17/18 public-passing SymPy patches. The one survivor passed all 48 primary inputs but missed eight of the 96 additional inputs. Printing a fraction in compact form and grouping a rational denominator exposed errors outside the demonstrated case. No first edit passed the wider grade. [C117]

The ordinary version-history baseline also mattered. Returning Click's immediate parent method reproduced the subsequent implementation, passing the public checks and all 144 grading inputs without an editor call. The same rule on SymPy failed the review request and matched only 38/48 and 75/96 outputs. Click's restoration was already known when we froze this comparison. [C118] [Experiment and input-level results](../experiments/dependency_memory/results/review_examples_2026-11-25/REPORT.md)

A separate repair round started from the first failed decision-only patch on each project. All editors saw the proposed code and the expected result. Four of four SymPy editors additionally shown what the candidate actually printed passed the public checks and all 48 primary inputs. Zero of four given the expected output alone passed. All four repairs still missed parentheses around a fractional base on the 96 further inputs. In Click, two of four editors shown the mismatch recovered the repeated visible choice, but none passed the 48-input grade in either arm. The practical result is local to these two starting patches. For a new review the open question is whether a selector can find the right check before anyone sees later code or tests. [C119] [Matched repair outcomes](../experiments/dependency_memory/results/review_examples_2026-11-25/repair/summary.json)

The one-condition SymPy fix from the previous study had passed 48 primary and 30 additional inputs. Replaying the same module on the new 96 inputs found four misses, all involving the rational base 2/3. Publishing which inputs were actually checked matters even for a correction informed by an earlier grader. [C120] [Wider replay](../experiments/dependency_memory/results/review_examples_2026-11-25/previous-fix.json)

## Did giving the next editor the settled decision help?

On the NetworkX review reversal, 8 of 8 fresh editors given the author's
final message submitted a patch that implemented the agreed behavior and
preserved ordinary conversion. With all 14 messages available, including
that same commitment, 3 of 8 did so. With only the final message removed,
0 of 8 did. The decision-only handoff used 33.8% fewer total editor tokens
than the full thread. Five blocks favored the decision and three tied.
The prespecified sign test gave p = 0.031. A sensitivity check preserving
the dispatch-order restrictions gave p = 0.056. Selecting the message
was investigator work. All 24 editors worked on the same method at the
same historical revision. [C108]

No fresh patch passed all 39 upstream tests. The author agreed that two
options should raise exceptions. The later tests additionally specified
ValueError and matched particular wording. The fresh patches that raised
exceptions used NetworkX exception classes. Removing just the message
matcher left every upstream grade failing. In a follow-up using the
grader, correcting both exception details made all 11 behaviorally
correct submissions pass the upstream suite. [C109]

We exported the corrected first editor's patch. It passed all 36
incumbent tests, all 39 upstream tests and nine additional checks on a
clean checkout. It also matched the accepted method on five calls for
each of the 1,016 planar graphs in NetworkX’s small-graph atlas. [C110]
[Fresh patches, controls and follow-up tests](../experiments/dependency_memory/results/review_editors_2026-11-24/REPORT.md)

The next transfer question is whether an editor can find the current
decision on an unfamiliar PR cheaply enough to retain this advantage.
That comparison should charge for reading and selecting the decision,
and establish which acceptance details were public at the handoff.

## Which acceptance check was still binding?

We wrote a second check from each of seven issue reports before retrieving
intermediate pull-request revisions. All twelve historical module versions
passed both public checks. Two failed independent grading. Both belonged to
one NetworkX PR and matched the accepted code on every one of the old test
file's 34 verdicts. The added check did catch one constructed SymPy partial
fix by testing a second expectation the reporter explicitly gave. [C106]
[Seven-issue comparison](../experiments/dependency_memory/results/issue_checks_2026-11-24/REPORT.md)

The NetworkX discussion supplied information the original report lacked.
On the complete early commit, fixing the planar example also removed
caller-owned attributes from ordinary directed graphs. Restoring one
superclass file reversed both effects. A different review request changed
over time. On December 4 a reviewer wanted a live graph view. On December
7 the author agreed the same call should raise an exception. At final
review, enforcing the earlier request would accept the two failing
intermediate modules and reject all six passing ones. Replaying the later
decision classified all eight correctly. This was one historical decision
replayed after grading. A fixed search of 12 unused PRs found no second
explicit reversal in 44 human review and conversation messages. [C107]
[Dated decisions and complete-source controls](../experiments/dependency_memory/results/issue_checks_2026-11-24/REPORT.md#when-a-passing-check-became-a-reason-to-reject-the-patch)

## What did a passing example establish?

On nine fresh issues, tracing and ordinary search each passed zero independent
repair grades. Fifteen of eighteen episodes lost a usable reply or token
record, leaving no uninterrupted pair. Both editors that changed code made
their public example pass. The NetworkX example exercised one generator
source and missed duplicate inputs. The SymPy example checked that flattening
returned an object and missed its incorrect value. After grading, one stronger
assertion per example rejected its saved patch and passed the accepted source.
This gives the project two reproducible cases where a useful debugging
example was an insufficient acceptance check. [C105]
[Live study and independent regrades](../experiments/dependency_memory/results/trace_repair_2026-11-24/REPORT.md)

## Which repairs could a better handoff save?

On ten issues, keeping the first patch passed two and ordinary review
passed two. One issue was fixed and one working patch was lost. Even
with the independent grades in hand, choosing among all four submissions
per issue could pass only three. Comparing ordinary public failure counts
preserved the one lost patch at the same model cost, with two extra local
rechecks. On two other revisions of the same Rich issue the public suite
turned green while an issue-specific assertion caught the regression.
The remaining seven issues needed a new patch. On two of them, Arrow's
final editors saw a failing example and hundreds of source lines, yet
none from the Russian locale class named by a simple search. Both
accepted fixes changed that class. [C104]
[Ten-issue replay](../experiments/dependency_memory/results/patch_selection_2026-11-24/REPORT.md)

## Which configurations did a green repair verify?

On pathspec PR 147 all three archived candidate grades marked a regression
as skipped. We repeated the unchanged upstream test with the optional
backends installed. The base failed all 16 configuration-and-class
comparisons. The upstream fix and each candidate passed all 16. An audit
of 56 grades located the three ambiguous green commands on this one issue.
A [reusable recorder and report](../experiments/dependency_memory/results/two_bit_handoff_2026-11-24/REPORT.md)
preserve each outcome. An ordinary failure log cost less than a two-bit
dictionary after charging setup in both cohorts. The separate [two-bit
theorem](../research/TWO_BIT_TEST_HANDOFFS_2026-11-24.md) gives exactly
999 first-cut bits to protect any later triple among 1,000 tests when up
to two verdicts may change. [C101] [C102] [C103]

## Receiving the reference one step later can cost the whole first record

Suppose at most one of 1,000 test verdicts changes and any subset may
later be protected. Both workflows must send one final bit, with no test
rereads. If the complete reference arrives just before that cut, ten bits
at the first cut suffice. If it arrives just after, all 1,000 first-cut
bits are necessary. The outgoing bit must then encode the protected
parity, and every independent parity must remain available at the first
cut. Allow both of two protected tests to change together and even a full
first record cannot guarantee the answer through one final bit.
[Two-cut theorem and proof](../research/TWO_CUT_TEST_PARITIES_2026-11-23.md)

## The same test question can cost 4 bits or 881

A coding agent saves a test run before it knows which reference a later
reviewer will use. On a TOMLKit suite with 1,215 binary tests and ten
groups, four bits identify the affected group if only one verdict can
flip. If any number of tests in one group can flip, 881 bits are necessary
and sufficient. In that setting, any summary that always identifies the
group can also recover every changed verdict. With unrestricted changes
the minimum is the whole 1,215-bit bitmap. [Proof](../research/LATE_REFERENCE_TEST_SCOPE_2026-11-23.md)

A structural assumption gives an intermediate answer. If parameterized
cases within a family change together, the exact cost on TOMLKit falls
to 178 bits. Twelve cases did change together on one archived repair.
On humanize, only two of 51 cases changed, and the representative missed
both. Allowing one arbitrary changed group covered nine additional pairs
in the first 132 comparisons and zero in a separate 48-pair round on
already used issues. An ordinary variable-length list of failures cost two
or 140 bits on the four TOMLKit runs, below even the 178-bit fixed-width
family guarantee. [Results and illustrated brief](../experiments/dependency_memory/results/scope_handoff_2026-11-23/REPORT.md)

## When a failing test would undo a correct repair

Across ten correctly linked issues, ordinary review produced two passing
next patches. Giving a separate reader one work slot to discover a public
check produced one. Highlighting exactly that check also produced one.
One original admission paired an issue with an unrelated PR through a
hidden template example. The frozen ten, nine aligned original rows and
separately run replacement all remain available. [Handoff study](../experiments/dependency_memory/results/repair_check_pilot_2026-11-23/REPORT.md)

On Rich #2563, the public suite expected captured text to enter a recording.
The new check and the accepted upstream change excluded that text. All
three second editors changed a first patch that already passed independent
grading. In a follow-up with the same evidence, ordinary review kept the
passing repair in 1/8 fresh submissions. Asking the editor to compare the
two expectations kept it in 8/8. On the other qualifying conflict, isort
#1854, both instructions repaired 0/8. Keeping the initial patch matched
the comparison instruction on both issues. Rich motivated the follow-up.
[One-page brief](../output/pdf/repair-handoff-pilot.pdf) and [32 follow-up outcomes](../experiments/dependency_memory/results/repair_check_pilot_2026-11-23/conflict/summary.json).

## Two failing test IDs can survive every overflow

A one-bit summary answered 96.17% of 23,696 possible questions about an
earlier test run and missed all nine failures. We tried the ordinary fix
of keeping up to two failing test IDs per patch. It recovered all nine.
On 32 patches from four different upstreams, the same frozen capacity
recovered only one of 37 failures. Three patches on one TOMLKit issue
each had 12 failing tests. [Round-split replay](../experiments/dependency_memory/results/paired_receipts_2026-11-18/REPORT.md)

There is a sharp guarantee at this budget. Send up to two failures in
ascending ID order. When more fail, send the first two in descending order.
The first form certifies every verdict. The second always identifies two
true failures. On every dictionary studied, no code using those same bits
can guarantee a third failure on every overflow and still certify all sparse
runs. For 1,000 tests, two 10-bit slots allow about one million messages.
Distinguishing the necessary failure sets for a third guarantee would
require over 166 million. [Proof](../research/PAIRED_RECEIPT_LIMITS_2026-11-18.md)

If the two reported failures can be any pair, the minimum price over a code
that discards all overflow details is **at most one bit**, for any suite
size of at least three. Split the IDs into two balanced groups. Any three
failures put two in the same group, so those within-group pairs suffice.
A classical graph bound shows that no smaller family of pairs will do.
Nine of the 24 archived issue dictionaries needed zero extra bits and
fifteen needed one. A rank for the first two failures plus a truncation
flag already achieves the one-bit upper bound. Compared with an optimally
packed first-two list, choosing any two saved one bit on eight dictionaries
and tied on sixteen. For 1,000 tests, guaranteeing one, two or three
failures costs exactly 19, 20 or 28 total bits respectively.
[Exact widths](../experiments/dependency_memory/results/paired_receipts_2026-11-18/witness-capacity.json)

Against an ordinary first-two prefix, both methods retained 9/9, 7/37 and
4/5 failures. Encoding completeness added 1,329, zero and 223 known verdicts
in the three cohorts after giving the plain prefix every inference its
ordering permits. An explicit flag tied at one extra bit. On the 25-patch
cohort, a separate pre-fix reference added zero complete recoveries. All
of this reuses archived grades and a shared test dictionary.
[Transfer and controls](../experiments/dependency_memory/results/paired_receipts_2026-11-18/TRANSFER.md)

Only four of the 89 patches overflowed. None of their 39 failing case
occurrences matched a name in the measured public base suites. There was
another way to expose an incomplete repair on one of the two affected
issues. Three of four candidate patches made the reporter's bulk update
finish. Two of those three quietly removed an untouched setting. Checking
the setting accepted the one passing patch and rejected all three failures.
This replay used a later reporter comment and known grades. The proposed
fresh-issue pilot asks whether discovering that kind of check, then making
it easy to find in the handoff, changes the next independently graded patch.
[Public example and study design](../research/REPAIR_HANDOFF_DIRECTION_2026-11-23.md)

## A plain command log beat selective retention on three held-out repositories in aggregate

In [codebase draft 0.5](../research/CODEBASE_MODEL.md), the frozen rule kept
only checks that took at least two milliseconds at capture. Every arm answered
648/648 named requests correctly. Across 126 paired blocks the plain log took
52.934 seconds, the rule 54.715 and direct execution 55.811. Direct execution
won on toolz. A cheap warm check can still avoid an expensive cold receiver
operation. These are three selected upstreams and seven authored handoff
workloads. [Offline results](../experiments/dependency_memory/results/handoff_reuse_2026-11-18/REPORT.md)

In 72 separately frozen online decisions the model reused 27 exact records
and requested 45 actual reruns. A simple exact-key matcher made the same
decision every time. The plain log supplied twice as many usable answers as
the rule. A direct two-row cut reproduced every final notebook, so the data
cannot isolate an effect of successive compression. The next proposed test
starts from the original issue and measures whether finding an executable
counterexample changes an independently graded repair.
[Model results](../experiments/dependency_memory/results/handoff_model_2026-11-18/REPORT.md)

## When incomplete evidence probing is worth its cost

[Codebase model draft 0.4](../research/CODEBASE_MODEL_DRAFT_0_4_2026-11-14.md) specifies a known
all-required parity task, independent exact-or-erased probes and fixed-price
reliable complete recovery. Its exact optimum is `min(F, b + G + (1-P)F)`.
The classical order sorts probe cost divided by failure probability; probing
helps precisely when `b + G < PF`. In one authored example, cost falls from
12 to 11.08; at recovery price 6, bypassing probes is optimal. [C83]

Rational checks cover 1,554 parameter vectors, 9,324 recovery/setup cases,
97,434 permutation costs, 336 full-world decision problems and 64 concrete
payload/mask executions. Twelve focused tests include correlation, silent
wrong evidence and individual recovery. These are synthetic mathematical
objects. Known requirements, independent detectable erasures, ideal decoding
and fixed recovery cost are assumptions, not measured repository properties.
The [source review](../sources/CODEBASE_RECOVERY_SOURCES_2026-11-14.md) attributes
sequential testing and expands the code-navigation comparison. No new ordering
principle, extractor calibration or practical-agent gain is claimed. [C83]

## A common model for relationships and navigation tools

The [retained model draft 0.3](../research/CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md) specifies versioned
typed relations, assertion evidence, compatible graph views, agent observations
and costs. It derives concrete tool contracts and three source-grounded
navigation questions plus a local countercase. Elementary written arguments
cover incidence reconstruction, monotone positive queries and path lifting.
The finite reference core passes 15 focused tests, with exhaustive authored
checks over 30 incidence cases, 256 relation triples, 768 query bounds, 2,304
independent assignment comparisons and 32,768 lifting configurations. [C82]

These counts describe deterministic finite objects, not independent trials.
Established relational, provenance and incomplete-information ideas supply
the foundations; no novelty, general extractor soundness or practical speedup
is claimed. The [review](../research/CODEBASE_MODEL_REVIEW_2026-11-14.md) records
unsupported features and separates source examples from runtime evidence.
The work adds no model calls and does not upgrade C81's proof status. [C82]

## A foundation for codebase evidence acquisition

The [version 0.1 model](../research/CODEBASE_EVIDENCE_MODEL_2026-11-13.md) separates
program semantics, extracted graphs, permitted observations, memory and costs.
Its elementary written proofs cover sufficient decisions, certificate discovery,
adaptive routing, ideal tool simulation and restart ranking under a stipulated
task law. It consolidates established ideas and the earlier finite models;
independent proof review, imperfect-graph extensions and real-code validation
remain open. This mathematical draft adds no empirical tool-benefit result. [C81]

## Optional availability produces no observed helper use

The [ordinary-tool transfer comparison](../research/NATIVE_TOOL_TRANSFER_FINDINGS_2026-11-08.md)
closes at its frozen accounting stop: 25 admitted identities, 24 known native
completions, 23 passing saved patches and 39 unperformed identities. One
600-second timeout has no terminal usage. All 19 helper-enabled admissions
have zero recorded calls. No complete-cost or source-optimizer gain is established,
and this stopped allocation cannot isolate the repair-evidence penalty. [C80]

All 25 saved patches reconcile 52,686 case outcomes under fresh-source replay.
One replay retains a pytest cleanup error despite matching every case; its
single declared unchanged recheck passes. The artifact audit preserves missing
usage, all original bindings and an earlier cache-export correction without
repeating a model. The prescribed-use candidate below remains a separate result.
Direct tool delivery is a next hypothesis, not a demonstrated repair gain. [C80]

## A source bundle passes the selected-cohort quality gate

The [complete-root follow-up](../research/DECISION_TOOLS_FINDINGS_2026-11-07.md)
finishes all 32 native identities. The bundle passes 15/16 trusted repair suites
versus 13/16 for the current reader, with 2.08% more reported tokens and 4.46%
less agent time. All 32 saved patches independently reproduce 37,408 case
outcomes. Complete accounting and the unchanged quality-gain gate pass; the
total-token efficiency gate does not. [C79]

This time all 16 bundle reads exercise selection. Requested source stays complete,
10 packets include public-test source, and all captured reads pass literal-source
and budget checks. Selected views are mostly full bodies: 66 full and three
outlines. There is one helper read per episode, so neither the finest views nor
repeated adaptive reading has a separately demonstrated benefit. [C79]

The two additional successes are second-repetition TOMLKit repairs. Eight selected
task clusters, a combined tool treatment and unavailable server revision leave
broader transfer and mechanism uncertain. The first sandboxed offline replay
times out and its next attempt is interrupted; both remain retained. All grades
then reproduce under the unchanged original grading environment. This is a
candidate practical quality gain, with fresh transfer testing still needed. [C79]

## Finer source selection was implemented but bypassed in the coding workflow

The [follow-up comparison](../research/CONTEXT_CONTROLLER_V2_FINDINGS_2026-11-06.md)
closes at 32 terminal records across eight further historical bugs: 31 native
completions and one retained timeout. Both arms have 13/16 passing saved patches;
all 32 patches independently reproduce 794,304 case outcomes. Completed-and-passing
native runs are reader 12/16 and revised controller 13/16. The missing usage
counter and a nine-original/23-corrected test-runner split prevent a complete
cost comparison and leave the original gain gate ineligible. [C78]

The new controller has four exact source levels and a static omitted-evidence
penalty, but all 16 quality-arm reads explicitly request the shared full-source
path. The optimizer and its use of prior ranges are never exercised. All 32
initial packets replay exactly and give identical source across modes. Changing
only detail to auto in an offline diagnostic changes all 32 source selections
and reduces summed packet bytes by 21.25% versus the default reader. No actor saw
those outputs; this is not evidence of better repairs or model-token savings.
Strict timestamp-message and private cache-reset checks also expose task-contract
limitations, without changing primary scores. A practical gain remains
unestablished. The next interface should give the selector a role while retaining
access to full source, and its actual use must be checked before evaluation. [C78]

## The practical source selector did not improve the fresh coding workflow

The [fresh native comparison](../research/CONTEXT_CONTROLLER_FINDINGS_2026-11-06.md)
completes all 24 episodes on eight historical bugs from four new repositories.
The current reader passes 6/8 trusted suites; fixed batch and adaptive each pass
5/8. Adaptive uses 18.73% more total reported tokens and 13.17% more agent time.
Its secondary uncached-input-plus-output total is 14.31% lower, illustrating why
cache counters, latency and correctness must be kept separate. All 24 production
patches independently reproduce all 18,678 test-case outcomes. [C77]

Every episode has one successful initial read. The three narrow adaptive views
are forced by the menu or size constraints. A post hoc replay reproduces all 24
actual helper packets; fixed and adaptive source is identical on 19 requests.
The uncalibrated byte-cost objective therefore has limited effective contrast
and does not establish a quality-preserving efficiency gain. One episode per
policy/task, selected Python repositories, the study sandbox and unavailable
server revision limit generalization. That result motivated the finer observation
menu and repair-evidence proxy tested in the separate follow-up above. [C77]

## Query size and call overhead change the best inspection policy

The [finite codebase experiment](../research/CODEBASE_POLICY_FINDINGS_2026-11-06.md)
executes two candidate repairs across all 72 authored versions. Under the primary
zero-error byte-plus-call cost, a compact source bundle costs 21.49% less than
the default reader for routed configuration, 19.65% less for adapter parity, and
the same for a local setting. All primary repairs succeed. At zero per-call
overhead the routed optimum instead uses two adaptive reads. Exact rational
values are checked by independent bottom-up recursion and executable grading.
[C76]

The known finite model supplies task semantics, candidate repairs and query
likelihoods. The 144 sensitivity configurations and 684 policy comparisons are
constructed calculations, not independent coding trials. Shared metadata
redaction prevents identifying a version from its hash. This establishes a
restricted calibration result, with no new LLM outcomes or practical-agent,
provider-token, dollar or unrestricted-optimality claim. [C76]

## A larger public quantizer gives a small finite improvement

The [six-block price code](../research/EXACT_PRICED_GROUP_CODE_2026-10-02.md)
has error at most 27.047565% at 12288 blocks. Its upper bound is below
the named C74 code's base lower bound; the same comparison holds at 6144.
All six inspected bounds tighten, but the 384-block code still loses to
exact C69. The parent remains 2k bits including flag and scalar tail,
then one child bit before J. [C75]

The improvement trades resources: 66513 packed actor bytes, or 94754
including finite-planning weights, versus 1288 before. Local large
encodes take 11–19 seconds. Byte packing does not bound JSON/Python RAM
or establish token/provider-cost savings. Eight unsuccessful five-block
starts and the first failed six-block start remain in the record. All
41943040 source assignments across ten starts match an independent
complete tensor minimum calculation and literal loss/CDF grading. [C75]

A separate public entropy-slack schedule has actual limit
[0.269017091392,0.269017091393], better than fixed C72 but worse than
growing C72. The finite five-degree selector's actual limit is unproved.
Generic ECVQ/tensor/arithmetic methods are established or elementary.
External correctness/priority, useful near-C67 finite coding and natural
agent benefit remain open. Zero new model calls or natural episodes. [C75]

## Finite overflow costs less when weighted by the loss it adds

The [new finite certificate](../research/LOSS_WEIGHTED_OVERFLOW_2026-10-02.md)
uses the same C72 arithmetic actors and 1,288 public table bytes with a
new public oracle count. Error is at most 27.450867% at 768 blocks,
below the six-block control's exact 27.472579%, and at most 27.064671%
at 12,288 blocks. Seven new checked codes have upper bounds below the
named prior C72 codes' base-error lower bounds. Three smaller codes
still provably lose to C69; the 96-block allocation is unchanged. [C74]

Weighting overflow by its excess error gives a stronger certificate
than bounding its probability alone. Exact cell sums and outward roots
produce a discrete convex objective in the public allocation. The selector
minimizes each of five bounds over every integer count, preserving forty
minima and forty old margin-grid comparisons. This is certificate
optimization, with actual-risk/global optimality and the new selector's
limiting risk open. Only the flagged 2k-bit parent and then one-bit child
cross boundaries; no source/histogram/archive reread is supplied. [C74]

All 384 inspected fixed-response/centroid starts failed the stronger
C72 entropy/distortion comparison. They retain original bytes and exact
grading of 11,403,264 source assignments and 14,706 interpolations.
ECVQ is established [@chou1989entropy], with bounded Section III primary
reading added. Complete small actors execute 915,840 queries; larger
constructed inputs execute 540 diagnostics. Local cold planning at
12,288 blocks took 31.651 seconds, while three warm encodes took
0.022–0.044 seconds. These are single local samples. Twenty-nine bindings,
zero model calls or natural episodes and unproved practical-agent benefits
keep the finite bit-model scope explicit. [C74]

## A computable family reaches the optimal limit, slowly

The [deterministic public code](../research/DETERMINISTIC_NEAR_LIMIT_CODE_2026-10-02.md)
now converges to C67's 26.189898% optimum under the same two parent bits per
block and one child bit before J. Its builder and actors have polynomial
bit complexity in the full input length. Greedy distortion covers, exact
population selection before X and fixed group labels make the coding
existence constructive. Generic coverage and source coding are established
[@nemhauser1978greedy; @polyanskiywu2016coding]; greedy lossy coding also has
direct precedents [@smieja2015entropy]. [C73]

Useful finite convergence remains open. The small three-block code has
27.593316% error, above C69's 27.472579%. Under the polynomial schedule,
three-block groups first occur at 536,870,912 blocks. One conservative bound
below 26.560821% uses a group of ten billion blocks, first allowed at
k=2^(99,999,999,999). Those large books were not built. Public response
payload is 2/16/96 packed bytes for the supplied g=1/2/3 codes; public
parameters, program/runtime/framing and construction workspace are separate.
This resolves formal convergence while preserving the need for useful
algorithms and external proof/priority review. [C73]

Independent routed matrices check all 16,843,008 small distances and 768
final-builder choices. Complete small actors execute 454,848 final queries;
constructed product/tail inputs execute 3,552 diagnostics. Fifty-four
conservative bounds retain weak results; two original probes preserve
150 inspected thresholds. Sixteen bindings preserve upstream evidence.
Zero new model calls or natural episodes; no agent/token/cost gain. [C73]

## Coordinating equally good answers uses less memory

For a weight-two four-bit source, zero and one are equally good constant
answers when the queried coordinate arrives later. Choosing each tie alone
is wasteful: coordinated pair choices keep the same error and lower output
entropy. The [new result](../research/COORDINATED_TIE_CODE_2026-10-02.md)
proves a restricted pair minimum with source counts [121,85,25,25]/256 and
uses public weighted covers for larger groups. Error stays 5/16 on those
groups; full majority signatures give 1/4 on the others. [C72]

At 12,288 blocks, the implemented eight-block family has error at most
27.080384%, below both C71 codes' base-error lower bounds. Its actual limit
is 26.929308%; a separate polynomial growing-group family tends to
26.782918%, still above the optimal 26.189898%. Both fit the same two parent
bits per block, including a fallback flag, and one child bit before J.
Public data increase from ten bytes to 1,288 for the fixed-eight design;
program/framing and the growing table are separate. [C72]

The entropy-limit proof applies published weighted greedy-cover theory
[@cardinal2008entropy] to the compatible-answer source; generic entropy
quantization remains established [@chou1989entropy]. Forty finite bounds
retain selected smaller-length losses. Literal quantizers execute 153,792
queries and complete small arithmetic populations 915,840; large constructed
inputs execute 1,008 diagnostics. Large population risks are bounded
analytically, not measured by those spots. This is a toy-model advance;
external correctness/priority, efficient codes reaching C67 and natural-agent/
model/token/cost benefit remain open. Zero new model calls or episodes. [C72]

## A computable code improves the larger finite control

The [hard-cap arithmetic code](../research/HARD_CAP_ENTROPY_CODE_2026-10-02.md)
uses exactly two parent bits per four-bit source block, including its fallback
flag, and one child bit before the final coordinate query. It compresses a
public mixture of two constant responses and full majority signatures. A fixed
arithmetic midpoint stores the quantizer outputs when they fit; failure emits
zero. No source, old parent or auxiliary output list reaches the final actor.
The tables use 10 packed public bytes; public descriptors and program/framing
are separate from instance bits. Encoder/updater bit complexity is polynomial.
[C71]

At 12,288 blocks a retained simple schedule has error at most 27.198892%, below
C69's repeated six-block 27.472579%. The new default has a weaker bound there,
27.204464%, but its actual limiting risk is about 27.075301%. This remains
above the optimal 26.189898% limit. Both schedules provably lose at the four
checked smaller lengths; the simple control gives stronger finite bounds at
three larger lengths. Sixteen exact overflow/excess-loss bounds establish
these comparisons without enumerating the huge source populations. [C71]

All small sources and every public allocation at k<=3 execute 608,640 final
queries. Twelve constructed large inputs execute 864 additional diagnostics;
those spots do not measure a population risk. Exact integer frontier checks
and a whole-population proof supply the larger bounds, which are conservative
rather than exact average errors. Entropy-constrained quantization and time
sharing have classical precedent [@chou1989entropy]. This implements a specific
toy-model construction; near-optimal efficient codes, external correctness/
priority and natural-agent/model/token/cost benefit remain open. Zero new model
calls or prospective natural episodes. [C71]

## Query probabilities and early query information have different effects

The [new extension](../research/QUERY_PRIOR_TIMING_2026-10-02.md) divides uniform
four-bit blocks into two equal public classes. If the fixed source-independent
query prior p is known before compression, optimal limiting error is
min pD(r_L)+(1-p)D(r_R) over r_L+r_R<=4, with D from C67. At p=1/4 the
exact enclosure is [0.257186606420,0.257186606421], below the uniform
26.189898% limit. Five rational witnesses have strict combined coding slack
inside the same two parent bits per block and one child bit before J. No
efficient finite encoder near these limits is supplied. [C70]

If p is unknown to parent design, worst-case error instead tends to D(2).
A finite opposite-orientation pair preserves C69's 27.472579% for every fixed
source-independent p using 24 parent bits for twelve blocks, no orientation
state and the same 120 public label bytes. Known-prior unequal allocation is
a stronger control away from balanced queries: at p=1/4 a simple 1/3-bit
allocation gives 26.5625% and beats that pair. Fifty-two exact segments cover
known-prior reencoding of the fixed six-block book; this is not finite optimality.
The original frozen encoder can lose its product advantage under skew. [C70]

If the actual class T arrives before the parent, three-bit signatures for
its n blocks achieve 25% using 3n bits inside the common 4n cap. T is
independent of the source and R/O/J remain late. This early cue differs from
knowing query probabilities: its timing changes which source values need
retention. The late uniform limit has an additional 1.189898 percentage points
of error. These are local C33/C67 consequences and checked controls, with
generic allocation/symmetry/side-information novelty, external proof/priority,
adaptive/biased laws and natural-agent benefit open. Zero model calls or new
natural episodes; 589,824 final routing checks are not twelve-block source
enumeration. Earlier milestones below retain their dated scope. [C70]

## A stronger product control still leaves a small joint gain

The [new six-block construction](../research/CONDITIONAL_SIX_BLOCK_CODE_2026-10-02.md)
reduces error from 27.475315% for two refined three-block components to 27.472579%
at the same 12 parent bits and one child bit. The component has 40,514 errors
on 147,456 outcomes and no improving single-word replacement among all 262,144
candidates. Its product nevertheless has an improving single six-block word;
eight changes avoid 33,040 errors on 1,207,959,552 outcomes. This is a small
finite gain and a scoped counterexample, not a general quantization novelty.
Claim C69; the current unrestricted three-block bracket has width 442 errors.

The independent checker uses 16 groups of left sources and weighted actor
queries to cover all 16,777,216 six-block sources. It physically executes
11,783,592 actor queries representing 1,207,959,552 outcomes. Public labels occupy
120 payload bytes; instance memory is separately 12 bits. Independent six-block
segments preserve the result at k=6*n and beat the refined three-block product
at common k=12*n. Final six-block locality/optimality, external correctness,
priority and useful natural-agent gains remain open. No new model call or
prospective natural episode is added. Earlier milestones below retain their
dated scope, including C68's weaker repeated-code comparison.

## A finite encoder now improves the four-block controls

The [fixed trellis code](../research/FINITE_TRELLIS_CODE_2026-10-02.md) achieves
867,837 errors on all 3,145,728 four-block outcomes, versus 869,376 for two
independent pairs. The parent still has eight bits and the child one bit formed
before the late coordinate. Exact reverse Viterbi uses 16 states and 1024*k
branch relaxations; the fixed response labels occupy 96 packed public bytes.
Independent four-block groups preserve the error 289279/1048576 for every
k=4*n at two parent bits per block. At common k=12*n, the existing three-block
product has lower error, leaving the best known asymptotic upper bound unchanged.
This gives a particular implemented finite
construction, while finite optimality and codes approaching C67's curve remain
open. Claim C68. The same long-cycle tables perform worse at k=1,2,3, and all
33 initial permutation attempts failed. Generic trellis/Viterbi and product
coding are established methods. No model call or prospective natural task is
added; external correctness and publication priority remain open.

## The full asymptotic bit-model curve is now characterized

The [new unrestricted theorem](../research/UNRESTRICTED_RATE_CURVE_2026-10-02.md)
closes the gap between the eight earlier support points. Forty-eight exact
polynomial comparisons prove that the unsigned decoder attains every
positive-slope minimum. Its scalar quadratic therefore parametrizes limiting
error at every parent rate under the same uniform four-bit source and one-bit
child. Claim C67. The curve goes from 1/2 at zero rate to 1/4 at about 2.548795
bits per block; the support transition occurs near 0.620690 bits per block.
Channel mixing provides strict coding slack inside floor(k*r) bits. Arbitrary
joint encoding and heterogeneous tables are included. This is an exact
parametric asymptotic model result, with finite optimal codes and efficient codes approaching the curve,
external correctness and priority still open. No new model or natural-task
outcomes are added.

## Complementary decoders suffice under the balanced source

The [new completion argument](../research/COMPLEMENTARY_COMPLETION_2026-10-02.md)
works for every block count and parent capacity, with the old encoder unchanged.
Public child-label swaps preserve one-bit memory and timing. Claim C66. It gives
a short alternative proof of the existing unrestricted three-block lower bound
and reduces the supporting comparison to six families. A biased source
has unrestricted zero error versus complementary minimum 1/6, and some individual
sources are harmed: this is a population-average theorem with explicit source
and query assumptions. Whole-code completion/reassignment improves the preserved
auxiliary books to 40,738 errors, still above the unchanged 40,529 witness.
The numerical frontier, model outcomes and natural-task count stay unchanged.

## The theoretical penalty now has a wider certified spectrum

The [new parent-rate result](../research/PARENT_RATE_SPECTRUM_2026-10-01.md)
encloses limiting error at eight rational early-memory rates while the child
remains one bit. Each slope covers every allowed final decoder; all interval
widths are below 2e-11. Claim C65. About 0.973 parent bits per block give 29.695%
limiting error, while 2.541 bits give 25.009%. These are bit-model calculations,
not token or workflow measurements. A separate unsigned-family proof reduces
every positive-slope objective to one mass and identifies a unique support
transition near 0.620690001029 information bits per block. C65 alone leaves
the unrestricted curve between slopes unproved; C67 supplies that comparison.
Finite encoders and publication priority remain open. No model call or natural
task is added.

## A stronger source-analysis control removes the need for more calls on this classifier

The [new AST control](../research/STATIC_SCOPE_CONTROL_2026-10-01.md) recovers a
finite-catalog-complete dispatch contract from source alone. With one common
codec, it and the authored contract answer 24/24 under unchanged byte caps;
five saved model contracts also reach 24/24, while two remain oversized.
Cached outcomes still use less memory. Claim C64. Three inspected repository
programs and a constructed late-key family agree on 51,566 finite rows, but
quota uses whole-input fallback. These are development checks, not a universal
Python proof or independent workflows. No model call or natural task is added;
the original missing answer and unassessable criterion remain unchanged.

## The finite bound now allows every final decoder

The [all-decoder proof](../research/ALL_DECODER_THREE_BLOCK_COVER_2026-10-01.md)
encloses the unrestricted three-block optimum D_3(6) in
**[27.1756%, 27.4855%]**, with six parent bits and one child bit. Claim C63.
It includes noncomplementary and repeated endpoints and permits tied ideal
predictions. An oracle-defect gate and 46,492 near mixed orbit cases cover all
allowed final decoders; 46,436 new exact target witnesses supplement the 56
complementary cases. Seven independent tests check the proof ingredients and
preserved auxiliary evidence. The existing 40,529-error construction remains
the upper endpoint. Exact finite optimality, external correctness and source
priority remain open. This is a three-block bit-error result; the asymptotic
frontier and evidence for natural agent workflows are unchanged.

## Earlier extension to complementary decoders

The [complementary-decoder proof](../research/COMPLEMENTARY_DECODER_COVER_2026-10-01.md)
extends the 27.1756%–27.4855% bracket to all 256 complementary decoder tables
per block, with possibly different tables across blocks and predictions that
depend on the late coordinate. Claim C62. Six symmetry orbits and 56 mixed cases
have exact cover witnesses; all 229,376 column instances are checked. Five tests
use direct routes, another symmetry construction and direct source sums rather
than the generator's convolution. Forty-six cases cannot improve the incumbent;
ten remain possible. Noncomplementary endpoints are outside C62's proof;
the all-decoder extension above leaves exact finite optimality and external
proof/priority review open.

## Complete scope can still exceed the memory budget

The [source-only inference launch and separate unattempted suffix](../research/SCOPE_INFERENCE_FINDINGS_2026-10-01.md)
finish all eight allowed dispatches: seven metered answers and one permanent
timeout. All seven contracts preserve classifier answers on 14,505 constructed
catalog rows. Five narrow contracts score 12/24 imposed late queries; two closure
contracts retain the entire accounting object, exceed the parent cap and score
0/24. Existing fixed-schema and cached-outcome controls score 24/24. Claim C61.
The frozen eight-answer criterion remains unassessable; no prompt ranking or
natural-task advantage follows. Known cost is 0.2232910 planning credits, with
7.65 retained for unknown usage. Actual debit and fully priced cost remain unknown.

## A finite lower bound for the construction's decoder family

A [separate cover proof](../research/JOINT_THREE_BLOCK_COVER_2026-10-01.md)
puts the restricted three-block optimum between 27.1756% and 27.4855% with six
parent bits and one child bit. Claim C60. The decoder's prediction must be
independent of the late coordinate J. Four tests check the finite ingredients,
including all 16,777,216 source/column pairs, and reject other endpoint decoders
from the bound API. This narrows a finite restricted problem; it does not tighten
the unrestricted frontier or prove optimality or publication novelty.

## A tighter explicit finite coding bound

The [three-block construction](../research/JOINT_THREE_BLOCK_WITNESS_2026-10-01.md)
uses six parent bits and one later child bit. All 147,456 possible delayed-query
outcomes give 40,529 errors, versus 40,992 for the existing pair-plus-one
concatenation. Average bit error falls from 27.7995% to 27.4855%. Claim C59.
The complete codebook and parent table are saved, with independent route checks.
This is an achievable upper bound, not a finite optimum, LLM performance result
or certified publication novelty. The known asymptotic frontier remains stronger.

## Separate field selection from serialization cost

The [new offline control](../research/SCOPE_CODEBOOK_CONTROL_2026-10-01.md)
reuses the existing public dictionary schema on eight inspected historical
attempts. Under the unchanged 4,096/1,536-byte caps, ordinary authored JSON
answers 12/24 constructed late queries; the same fields with the fixed schema
answer 24/24, as do cached public-program outcomes. All 14,505 constructed
catalog rows agree with the original classifier. Claim C58. A failure of this
JSON encoding is not an information-theoretic memory obstruction.

The separately [frozen source-only learner](../experiments/dependency_memory/scope_inference/PROTOCOL.md)
tests inferred contract completeness on one known program. Its prelaunch freeze
and offline control are preserved; the later live findings are recorded above.
Neither this offline result nor the source-only calls establish
natural-workflow prevalence, dictionary-coding novelty or production savings.

## Check whether the task needs earlier memory

The [next local audit](../research/WORKFLOW_METHOD_AUDIT_2026-10-01.md) narrows
the comparison. In the known exact-table grammar, checked writers with fallback
retain the same latest receipts as direct projection at both boundaries, even
with binding caps. A separate specification agrees with the grader on 158,340
constructed queries; 5,652 proposals and 52,780 bounded chains have zero state
disagreements. Claim C56. Original JSON presentation can still affect model
answers; this is no empirical accuracy or production-cost theorem.

The first actual task also needs no parent memory for its primary query: B
reruns every required check. It gives the same answer and run IDs as the full
history, and direct memory fits both caps. Claim C57. Keep this easy control
and screen future actual tasks without manufacturing delayed obligations.

The [frozen four-arm runtime](../experiments/dependency_memory/workflow_prospective/README.md)
implements direct, indexed, prose and full views with a common final check.
Checked memory is an offline canonical shadow. A six-slot scripted control
checks interfaces, not model performance. Prospective intake, external review
and the provider/budget contract remain unfinished.

## Retaining evidence does not ensure its correct use

The [October 1 offline investigation](../research/EVIDENCE_USE_AUDIT_2026-10-01.md)
audits all 319 observed final answers in three recent inspected studies, including
53 errors. In 31 errors a hand-written public-rule interpreter recovers the correct
answer from the retained memory. One additional prose answer overlooks a retained
success. Another typed memory is already wrong; seventeen are empty and three
cannot be checked by this parser. These are correlated development observations,
not an estimate of error prevalence in independent tasks.

A guard that sees only the admitted final request and proposal contradicts 32
wrong proposals, but also leaves 39 correct proposals uncheckable. Its hypothetical
readout agrees with full-ledger grading in 258/259 parseable cases. Vetoes and
readouts do not count as executed repairs. The controls show that omission of a
later failure can leave exactly the same admitted inputs as a complete successful
history; consistency cannot certify coverage or authenticate a receipt. Claims
C53–C54. Known-rule interpretation is a diagnostic control with prior verification
and memory-use precedents [@tiermem2026; @mem2act2026], not a new general method.

The [next intake](../experiments/dependency_memory/workflow_intake/README.md)
uses this repository for actual development tasks, prospective observations and
separate evaluator manifests. This current task is inspected development evidence.
Future tasks require a method/grader freeze and explicit serialized actor access;
folder names do not make them blind. That intake adds no model call or private
held-out result.

The first new [registered development task](../experiments/dependency_memory/workflow_intake/development/E0001/README.md)
contains six actual successful checks at two pinned source revisions. Direct
receipt memory uses 728 parent bytes and 1,455 child bytes and fits both existing
caps, preserving both snapshots. This is one easy control, not a measured model
improvement. Claim C55. All 434 tests pass at the second source checkpoint.

## Executed workflows: interrupted comparison and an interpretation error

A [separate follow-up](../research/EXECUTED_WORKFLOW_COMPARISON_2026-09-29.md)
captures 48 actual subprocess outcomes across twelve scripted local scenarios,
including narrower queries, failures and recovery. Its 108-call Luna 6 schedule
stops on request 17; a frozen extension of only never-dispatched identities stops
on its ninth request. Combined evidence has 24 metered answers, two permanent
transport gaps and 82 never-dispatched requests. The known cost is 0.2567650
planning credits; two unknown-usage reservations prevent another dispatch under
the unchanged ceiling. The original twelve-case comparison is unassessable.

Eleven of twelve observed final answers are correct. Direct records fail once by
requesting a test rerun despite a sufficient 203-byte successful receipt. No
false-ready response occurs. This demonstrates a final-model interpretation
failure after successful retention, but only one case is fully paired: it does
not rank methods or establish a cost benefit. The scenarios are authored controls
with observed executions, not untouched real-world evidence. [C52]

## Observed handoff development comparison: direct records remain strongest

A separately frozen [36-call Luna 6 medium comparison](../research/WORKFLOW_LUNA6_COMPARISON_2026-09-29.md)
uses one actual local validation/build capture and three constructed continuations.
Checked memory, direct records, indexed raw recovery and full history each score
4/4; strong prose scores 3/4. All writers are charged. Direct records use 0.0325430
model planning credits versus 0.2940470 checked, 0.1968765 indexed, 0.2858350 prose
and 0.2012055 full history; cache-neutral costs preserve direct's advantage.
The entire launch uses 1.0105070 planning credits, with no retries or transport
failures. These are model-cost observations, not fully priced production savings.

The prose failure unnecessarily marks a repository check as needing work even
though the exact successful receipt remains in its unclipped 814-byte child.
Two checked children omit a JSON closing bracket; fallback preserves the correct
records from their bounded parents. The checker therefore handles a concrete
format failure, but offers no observed success advantage over direct records.
The four conditions are correlated development controls, not four untouched
workflows. The twelve-episode held-out study remains unperformed. [C51]

## Decoder-compatible handoffs after the cross-record failure

A [versioned offline correction](../research/DECODER_COMPATIBILITY_REPLAY_2026-09-24.md)
now checks whether a parent table can actually be selected and decoded at the
second boundary. On the twelve saved cross-record parent proposals, the old
ID check passes nine and the new compatibility check passes three. Six
proposals accepted by the old check have unsupported columns. Conservative
fallback before source deletion produces twelve compatible parents, and all
252 possible two-owner child handoffs pass deterministic checks. A subsequent
branch audit found and fixed a parent-pass/child-fail counterexample beyond
these saved inputs; admission now runs the actual child checker for every pair.
The saved results are unchanged. The certificate permits wrong or missing
non-ID state, so it does not establish semantic sufficiency or improve the
frozen study's terminal scores. An externally observed executable workflow,
strong indexed/direct controls, and a separately evaluated terminal guard
are the next empirical test. [C50]

## Cross-record dependencies: retention succeeds, decisions fail

The latest [cross-record test](../research/CROSS_RECORD_RECOVERY_2026-09-22.md)
splits each constructed workflow's evidence across shuffled tool results and
charges a raw and projected full-workflow index. The 348-call original protocol
stopped on a provider error after 199 dispatches. A separate frozen extension
sent only the 149 never-attempted calls; the combined ledger has 347 answers
and one permanent gap. The original 36-pair primary criterion is unassessable.
On 35 fully answered paired futures, automatic direct tables make 7 exact
terminal errors, versus 3 for strong prose prompting, 4 for hand-written
direct and 1 for raw indexed recovery. Automatic is cheaper than prompting
under the declared synthetic experimental price, but direct and raw recovery
are both cheaper and more accurate. Its tables contain sufficient facts for
all 36 futures under deterministic reconstruction. The failures arise in
final-model interpretation, including one simulated unsafe `publish`.
The checked-proposal arm also has a specific parent-check/child-decoder
mismatch that empties six child memories. This constructed post-stop result
does not establish cheap automatic checks as a terminal-performance or
total-cost contribution. [C49]

## New schema structures: narrow success, stronger recovery control

The separate [prospective transfer test](../research/SCHEMA_TRANSFER_PROSPECTIVE_2026-09-22.md)
froze six constructed retry, CI and data-job evaluation traces with schemas
different from escrow/package development. It removes custom ID/reference
annotations and runs 126 fresh Luna medium calls on 18 paired terminal cases.
Generic exact-ID and owner/path checks fit both byte boundaries. Automatic
direct fails 1/18 versus 2/18 for stronger prompting and hand-written direct,
at 0.12645 versus 0.43840 experimental credits for prompting. The
prespecified **narrow primary criterion is met**. Indexed recovery is cheaper
and succeeds on 18/18, so automatic direct does not win the full cost frontier.
All six model-written parent proposals are prose and require fallback; the
checked-proposal arm fails 2/18. A certified automatic table still leads to one
wrong target ID at final execution. Evaluation schema definitions were visible
in the frozen casebook, so this was not a blind unknown-schema test. This small
constructed result neither establishes general automatic survival detection
nor production savings. [C48]

## New frozen traces: automatic checks tie the controls

The [schema-derived follow-up](../research/SCHEMA_CHECKS_UNSEEN_TRACES_2026-09-22.md)
froze new retry, CI handoff and multi-stage data-job traces before writing its
extractor. A generic table retains schema-annotated exact IDs and reference
roles through two byte boundaries; two checks detect ID changes and role
reassociation. Seventy-two GPT-6 Luna medium calls compare stronger prompting,
automatic tables, hand-written direct records, indexed recovery and full
history on 12 paired terminal cases. Every arm scores 12/12. The automatic arm
costs about 0.0731 experimental credits versus 0.2537 for prompting, but
direct records and indexed recovery cost less. **The prespecified fewer-failure
criterion fails** because prompting also makes no terminal error. The traces
hold out values within development schema families and the schemas explicitly
label IDs/references; general automatic extraction and production savings are
not established. [C47]

## Live memory failures and a stronger cost control

The [new GPT-6 Luna medium pilot](../research/LUNA6_DELAYED_FAILURES_2026-09-22.md)
made 117 fresh calls after freezing its gate, byte budgets and grader. Structured
memory succeeds on 8/16 delayed decisions, prose on 12/16, and checked replacement,
direct dependency rows, indexed recovery and full history each on 16/16. One
structured continuation releases a simulated service after its open blocker is
cut off at the second memory boundary. Other saved summaries lose explicit
negative evidence or change exact identifiers. The histories are constructed
and their continuations correlated; native compaction is not tested. [C44]

Checked replacement uses 8.9% fewer model credits than the original structured
pipeline while fixing its observed errors. Direct serialization and indexed
recovery are much cheaper still. Both cache-discounted and cache-neutral costs
are reported, including all memory-writing calls. The adapter is hand-written
for a known executable gate, and many summaries are overlong, so this is not a
general extraction or fully monetized production-saving result. [C45]

A separately frozen 24-call follow-up announces that public rules are repeated
and asks for service facts first. It eliminates all clipping but still succeeds
12/16: summaries shorten exact IDs and confuse approval with the current artifact.
This supplies concrete failures beyond truncation. The prompt is cheaper, while
direct checked rows and indexed recovery remain the best observed controls.
Both studies total 141 calls and 1.3190825 planning credits. [C46]

## A real handoff distinction and a cheap memory repair

The [historical workflow replay](../research/HISTORICAL_WORKFLOW_REPLAY_2026-09-22.md)
uses eight actual attempt records. Three failed-status requests had dispatched
and settled; a fourth failed before dispatch. A later plan that retries all four
would duplicate three generations, while holding all four would miss one eligible
first submission. These are local counterfactual plans. The historical transport
events were observed; compaction was not shown to cause them. [C41]

Checked decision receipts preserve request identity, dispatch class and exact
accounting in 1,231 bytes, compared with 1,649 for lossless compact fields. Through
1,536/768-byte boundaries and with whole-record archive recovery available, a
common allowance of 62,501 synthetic units yields 24/24 repaired continuations
versus 18/24 for compact fields. The direct-receipt baseline also succeeds on all
24 and needs less work. Cheap retrieval and expensive checking can make repair
lose. All 45 allowance frontiers are retained; the routes reuse one inspected
workflow and are not independent trials. No dollar savings are measured. [C42]

Eleven scope controls show when old receipts must be invalidated, including
changed settlement, newly present usage metadata and changed request/checker
identity. The new adapter matches the original source on 1,388 adversarial
inputs. Reading current evidence for invalidation has an explicit cost. Automatic
extraction on unseen task structures and production benefit remain open. [C43]

## Novelty verdict: no new feedback algorithm established

The [stricter investigation](../research/FEEDBACK_NOVELTY_AUDIT_2026-09-22.md)
finds close context-management and formal-methods precedents and gives an exact
elementary reduction of our finite repair objective to accepted recovery
strategies and weak hypergraph coloring. Independent checks cover 7,203 small
subset/budget cases, 1,029 colorings and all 12 existing audit fixtures. These
reuse prior finite domains and narrow the claim; they are not a new algorithm
or evidence of model improvement. [C40]

A useful systems contribution remains possible if we can extract sound delayed
failure witnesses from realistic workflows at acceptable cost. The inspected
historical replay supplies one bounded adapter; the annotated-schema test above
does not cover unannotated tool results or show superiority over strong simple
retention. The older
delayed-query coding results have separate unresolved priority questions.

## Feedback-loop follow-up: preserve the failure constraints

The [new offline adapter](../research/FEEDBACK_BEFORE_FORGETTING_2026-09-22.md)
executes the receipt workflow through two memory boundaries and uses checked
collision failures to revise a finite retention schema. Accumulated feedback
repairs a 32/48 initial schema to 48/48; keeping only the newest failure cycles.
However, a simple critical-field rule also gets 48/48 with fewer full audits.
The same strong baseline matches feasibility across all 48 capacity/recovery
contracts. This is useful calibration, not a demonstrated better compactor. [C37-C38]

A separate control shows why one record cannot be equated with one bit: choosing
which tagged receipt to keep can encode four source states. A public catalog
decoder exploits that identity, while a receipt-only executor does not. Other
controls cover a later binding memory limit, missed obligations, and feedback
that reveals a deleted value as an additional information channel. [C39]

The [prior-art check](../research/FEEDBACK_PRIOR_ART_2026-09-22.md) confirms that
feedback loops and cumulative preservation constraints are established. The
next test must make the retention rule nontrivial to infer and compare full
costs against an equally informed critical-field baseline. No new model calls
or natural-task gains are claimed.

## New direction: challenge a memory before accepting it

We have built a [finite compaction auditor](../research/COMPACTION_COLLISION_AUDIT_2026-09-21.md) that asks whether any policy can finish from a proposed memory within the allowed recovery budget. It groups histories with identical retained and public state, considers every adaptive use of the declared tools, and produces a checkable obstruction when the budget is insufficient. It also computes the smallest additional message alphabet that would repair the declared task family before the future task is revealed. [C35]

The first 12 constructed specifications expose a useful audit failure: every pair of three histories can share a correct action, while the whole group has none. One extra retained bit repairs that example. Another fixture needs two recovery calls adaptively but four in a fixed batch. Controls ensure that free public evidence, harmless lost details and sufficient recovery budgets do not trigger unnecessary memory. These are executable finite results, not LLM trials or evidence of deployed-system gains. [C36]

This changes the active research direction from tightening a small coding bound to testing a proposed memory against future execution requirements. The [literature check](../research/COMPACTION_AUDIT_PRIOR_ART_2026-09-21.md) attributes existing summary repair, typed commitments, state abstraction and hypergraph coding. Novelty of the specific audit protocol remains provisional. The next decisive test is a sound execution-task adapter; inferring semantic equivalence between arbitrary prose summaries is not implemented.

## The question

An agent can finish a piece of work before it knows which details will matter later. A summary may preserve “the build succeeded” while losing the exact receipt needed to release the result. Keeping more history is one option. Learning which receipt matters before deleting anything, or retrieving it afterward, are two others.

We study when those choices are useful. The working hypothesis is that context management should consider the timing of future obligations and the cost of recovering evidence, alongside the size and quality of the retained summary. This is a hypothesis about useful agent behavior; it is not yet a measured LLM improvement.

## What we have found

**1. Individually adequate memory budgets can become incompatible when used in sequence—and we now know the exact penalty in the small example.** Two initial bits achieve 3/16 error for the isolated first task, and one later bit suffices for 25% error when its encoder sees the original source. With delayed relevance and a two-bit memory compressed again to one bit, the best error is **9/32 = 28.125%**. That is a 3.125 percentage-point penalty relative to the later task's isolated optimum. Three initial bits recover the 25% target. [C03–C05, C21; exact result](../research/EXACT_CHAIN_OPTIMUM_2026-09-19.md)

The September 19 computation examines all 171,798,901 partitions of the 16 possible source strings into four nonempty parent states. An independent decoder check grades a winning representation on all 192 outcomes. This closes the exact-optimum question for this finite example; it does not establish a new general compression theorem or an LLM effect.

**2. The obstruction survives a particular scaling construction.** For k independent four-bit blocks with the specified late block/subset reveal, exactly 3k initial bits are needed to attain error 1/4. With 2k initial bits, error is strictly greater than 1/4 + 1/512, even with joint encoding across blocks. A local audit added an analytic entropy proof and independent finite checks. External review and novelty assessment remain open. These are information bits, not receipt slots or model tokens. [C11–C12; derivation](../research/CREATIVE_RESEARCH_DIRECTIONS_2026-09-18.md)

**3. Recovery can remove the economic case for early inspection.** We built a deterministic workflow with two memory boundaries, delayed receipt requirements, revisions, optional early inspection, and a charged late recovery tool. We then computed an exact reference for a restricted class of record-selection policies under a known uniform routing distribution. It chooses retained records before seeing the hidden final query.

For six jobs, two possible required jobs, two receipt slots at each boundary, and no revisions, the best success rate before recovery is 1/3 without inspection and one with inspection. At an inspection price of one synthetic unit:

| Recovery price per missing receipt | Cheapest route to perfect success | Expected extra cost |
|---|---|---|
| 1 unit | Retain, then recover a miss | 2/3 unit |
| 4 units | Inspect before the first boundary | 1 unit |

Both costs exclude the same mandatory ten-unit workflow. All episodes contribute to cost accounting, including failed retention followed by recovery. The exact break-even recovery price is 3/2. These are model expectations over all routes, not estimates from a sample. [C17–C18; results](../experiments/dependency_memory/results/recovery_frontier_report.md)

**4. Better retention need not produce a cheaper completed task.** With only one receipt slot at the second boundary, inspection raises pre-recovery success from 3/10 to 1/2. Nevertheless, when inspection costs one and recovery costs four, reaching perfect success costs 3 extra units with inspection versus 14/5 without it. A later memory limit can erase enough of the early clue's benefit that inspection is no longer worth its price. [C20; exact reference](../experiments/dependency_memory/RECOVERY_FRONTIER.md)

The revision rule matters too. Our public schedule refreshes the smallest candidate job. A reference policy can exploit that schedule, raising uninspected success to 4/5 and moving the inspection break-even recovery price to five. This is a property of that schedule; pooling revision conditions would conceal it. [C19]

## Storing blocks together changes the penalty

The [September 21 extension](../research/JOINT_BLOCK_CODING_2026-09-21.md)
shows that independently compressing each small block leaves performance
on the table. A shared four-bit memory for two blocks achieves **27.64%
error**, below the **28.125%** one-block optimum at the same two bits per
block. Every one of its 6,144 possible outcomes is checked. The code is an
explicit achievable construction; the best possible two-block error is
still unknown. [C31]

A separate analytic construction proves an asymptotic upper bound of
**26.30% error** at two bits per block. Its rate calculation is certified
by an exact integer inequality, but no finite encoder at that error has
been implemented. We also derive a precise distinction: approaching the
25% target needs about **2.549 bits per block**, while attaining it exactly
at any finite size still needs **three bits per block**. Rare overflow
cases can become negligible in the first setting; they cannot be ignored
in the second. [C32-C33]

## Earlier mathematical milestone: the remaining penalty is sharply bounded

The [decoder-complete follow-up](../research/DECODER_COMPLETE_FRONTIER_2026-09-21.md)
places the best limiting error between **26.18989799% and 26.18989801%**.
The lower endpoint also bounds every finite block count. This is a
mathematical certificate, not a statistical confidence interval. [C34]

The check covers all **1,679,616 final-decoder tables**, including constant
and noncomplementary prediction pairs, grouped into 4,751 symmetry classes.
An analytic information bound then covers arbitrary joint encoders, while
a rational channel supplies an asymptotically matching construction.
Every decisive comparison uses exact integer or rational bounds.

The unavoidable excess above 25% is therefore about **1.189898 percentage
points**, over six times our previous guaranteed minimum. The candidate
contribution is this sharply quantified penalty with every legal decoder
allowed. No practical finite encoder at this error is supplied, and no
model-performance improvement is established. The machinery comes from
established coding theory; external correctness review and publication
priority remain open. [C34]

## The resulting decision rule

Let p_0 and p_1 be the best probabilities of retaining the required receipt without and with inspection. With reliable recovery at price c_R, inspection at price c_I reduces the expected cost of perfect success exactly when

```text
c_I < (p_1 - p_0) * c_R.
```

This is elementary cost accounting within our declared model. Its value is as a reference against which to test an agent's decisions. We have not shown that a model can estimate these probabilities or use the rule effectively in ordinary work.

## What contribution is still plausible?

Successive refinement, functional compression, and costed side information already provide relevant theory. Recent compaction work also discusses query timing and recovery. The [literature comparison](../research/LITERATURE_POSITIONING_2026-09-18.md) therefore supports a narrow direction: a restricted compatibility result, plus a reproducible experiment that identifies when an action before compaction changes later task success and total cost. Broad novelty claims would be premature.

The current evidence comprises checked mathematics, offline invariant tests, the exhaustive finite-chain computation, 2,640 complete-route scripted episodes, and a 3,000-configuration exact reference grid. The earlier 320-case workflow and 810-case retention diagnostics remain separate constructed examples. None of these counts represents independent LLM trials. Archive storage, model tokens, provider state, latency, and API dollars have not been evaluated by the recovery model.

The [correctness audit](../research/CORRECTNESS_AUDIT_2026-09-19.md) reproduced the complete finite search and fixed two validation gaps without changing those numerical results. It also exposed an evaluation limit: reliable recovery lets an agent forget everything and still finish. The pilot must measure what survives before recovery and the cost of completing the task; completion alone cannot demonstrate good memory. [C23]

## First Luna development results

The [pilot design](../docs/LLM_PILOT_SPEC.md) separates inspection choice with ideal scripted retention from inspection with model-selected records. Its historical full schedule reserves 432 requests; only the 96-request development tranche has run. The four held-out families now have offline clue renderers, while request integration and model evaluation remain unfinished. [C22, C28]

The development renderer and strict request interface are now implemented. In fake-client checks, both optimal and forget-all controls completed 36 episodes with 96 requests; their pre-recovery availability differed, 26/36 versus 0/36. These are software controls on one route, not model trials. [C24; implementation and audit](../docs/DEVELOPMENT_PILOT.md)

The [first live run](../experiments/dependency_memory/results/luna_development_2026-09-19/report.md) completed all **96 Luna requests** through the existing Codex subscription, with no schema or transport failures. Ten of the 12 calibration decisions selected the exact lower-cost action. The two disagreements involved revisions, and identical repeated prompts produced different choices in those cells. This is a debugging observation, not an estimated general accuracy rate. [C25]

All 36 workflow episodes finished, but the required receipt survived before recovery in only **21/36**; the other 15 needed recovery. Never, always, and model-selected inspection had availability 3/12, 10/12, and 8/12, and synthetic action costs 154, 140, and 137. These totals describe one paired route. They do not establish population superiority, and a different valid tie-break can change the result on that route. Reliable recovery explains why completion alone would hide the retention differences. [C25; detailed findings](../research/LUNA_DEVELOPMENT_FINDINGS_2026-09-19.md)

The run used 276,048 input and 27,140 output tokens, including reasoning within output. Its conservative accounting equivalent was **2.5395 credits** under a 20-equivalent cap; the experiment's actual subscription debit is unknown. There was no API billing, credit purchase, reset redemption, or held-out call. The [transport contract](../docs/LUNA_DEVELOPMENT_RUN.md) declares fixed background instructions and restricted wrappers, fresh processes and threads, zero configured retries, and a one-generation guard. It does not expose remote internals or make the mutable model alias an immutable revision.

The [completed offline analysis](../experiments/dependency_memory/results/revision_analysis_report.md) now isolates three strictly worse first-boundary choices, all in uninspected revision cases. The other 33 parent choices attain the reference for their public view. All 36 observed later choices are optimal given the surviving records. This matters because a miss on one realized target can also be an equally good tie choice; the analysis distinguishes those cases from avoidable parent loss. It reuses existing responses and makes no new model calls. [C26]

The mechanism is concrete. If the smaller member of the future pair will be refreshed, retaining the two largest keys gives ideal later availability 4/5. The observed low-key pairs instead give 3/5 or 8/15. With no refresh, all two-key parents tie at 1/3. This is an exact calculation for the declared uniform-pair model, not a claim about Luna's hidden reasoning.

The separately authorized [24-request diagnostic](../research/REVISION_LUNA_FINDINGS_2026-09-19.md) is now complete. Every response selected an optimal full pair: `job-4/job-5` in all eight refresh-first cells, `job-0/job-1` in all eight refresh-last cells, and that same low pair in all eight no-refresh cells, where all full pairs tie. All eight matched direction shifts equal eight, unlike the prespecified static controls. Exact regret is zero throughout; its paired form is algebraically equivalent to the direction shift for full outputs, not independent confirmation. The result shows rule-sensitive choices in these simplified prompts, but the changed framing and explicitly optimal later selector prevent calling it a fix for the first workflow's errors. The 30 evaluated routes per answer are exact scoring continuations, not extra model trials. [C27, C29]

That follow-up had no policy/transport failures, retries, or held-out calls. Reported usage was 66,200 input and 5,651 output tokens, or **0.58328 conservative credit equivalents** under its separately authorized 12-equivalent cap. Attributable subscription debit is unknown. These two earlier allocations total 120 model requests; no API billing, purchases, or resets occurred. They motivated the separately frozen matched comparison below. [C29]

## Completed matched retention study

The [1,536-request transfer study](../research/TRANSFER_LUNA_FINDINGS_2026-09-19.md) is complete. Across 32 generated blocks it varies six versus twelve jobs, compact versus workflow presentation, the stated skill of the later selector, generic versus prospective guidance, and which member of a future pair will be refreshed. Priorities are randomized independently of job names. The workflow presentation adds three short events; it does not recreate a long natural workflow. The prospective instruction asks the model to consider what will arrive again and protect what must survive. [C30]

There are **1,533 valid responses**, with three charged responses permanently lost during a local quota post-check. A continuation completed only the 648 cases never dispatched in the first 888-call phase. The original cases, allocation, missing outcomes, and source phases remain preserved; there were no retries or replacement cases. Overall, **1,422/1,533 selections are optimal** under the exact later-selector reference. With refresh, the count is 912/1,022; without refresh, it is 510/511, where all full pairs tie and the one exception is an empty selection. [C30]

The main comparison has no missing answers: 128 matched pairs across 32 blocks, using workflow presentation, an unspecified later selector, and a refresh rule. Generic guidance gives **114 optimal selections**, prospective guidance **118**. Thirteen pairs favor prospective guidance, nine favor generic guidance, and 106 tie. Mean normalized regret benefit is **0.02090**, with descriptive 95% block-bootstrap interval **[-0.02031, 0.06055]**. It includes zero, so an improvement is not established. This normalized number measures the fraction of the best-to-worst full-pair loss range, not percentage points of task success. Raw availability benefit is -0.365 percentage points at six jobs and +0.840 at twelve. These results do not establish that the guidance has no effect either. [C30]

Among 111 suboptimal choices, 100 match at least one descriptive pattern: the smallest job names, the largest job names, or the optimum for the opposite refresh rule. Categories overlap; they are observations about answers, not explanations of the model's internals. The original first-eight-block checkpoint and every condition summary remain available. Independent recomputation agrees with the final counts, primary estimate, and interval. [C30]

The study used **48.78528 conservative credit equivalents** within its original 200-equivalent cap. Actual subscription debit is unknown. There was no API billing, purchase, or reset. Each response is an isolated record choice scored over all possible later routes; those routes are not extra model trials. The later selector is assumed optimal but never invoked, and its two slots can hold both candidates. Consequently this is evidence about early retention potential, with a nonbinding second boundary. It does not test the repeated bit-compression theorem, native provider compaction, or full-agent performance. [C30]

The next behavioral design should make the later memory decision matter and check actual downstream behavior. It should retain matched inputs, declared information channels, and a frozen analysis. More repetitions of the current reminder alone are not a demonstrated route to a better memory system; the completed study provides the baseline and failure cases for a different, explicitly specified test.

The [held-out semantic checkpoint](../docs/HELDOUT_RENDERERS.md) covers alias chains, package prerequisites, validation scopes, and deployment handoffs. All 15 candidate pairs in both explicit and inferred formats resolve to the same intended pair, giving 120 clue forms and 240 pair/target checks across the four families. The renderer has no final-target or receipt-value input. This is offline software evidence only, with no change to the reserved routes or previous model results. Final request integration, boundary deletion checks, and a complete launch freeze remain necessary. Catalog sizes differ, and the tiny one-route-per-family sample cannot establish generalization or isolate family effects. [C28]

An [external review packet](../research/EXTERNAL_REVIEW_PACKET_2026-09-19.md) is ready, but no reviewer has been contacted. External mathematical review and novelty remain open, and the single-block exact gap does not strengthen the all-k bound automatically.

For each update, revise the result paragraphs and the claim register together, link the supporting artifact, and retain null or negative findings. Keep proposed work visibly separate from completed evidence.

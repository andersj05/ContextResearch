# When should a failed check trigger another agent edit?

**Give the checker a second valid answer before giving it control of retries.** In a fresh editor run, our grader rejected a correct longest-common-subsequence patch because it returned a different optimal string. We reproduced the same failure on topological ordering. On the two tasks, changing the retry decision from literal equality to the documented property kept both valid starting patches and still sent both genuine defects for repair. The two unnecessary calls under equality consumed **56.95 summed editor-seconds and 8,232 reported tokens**. [One-page brief](../../../../output/pdf/agent-retry-decisions-2026-11-26.pdf) · [Cost ledger](accounting.json) · [Graded outputs](retry/standard-replay.json)

## What happened to actual patches?

Sixteen fresh editors received eight small QuixBugs programs, two editors per program. Each could edit the whole module. Our frozen grader marked 15 submissions as passing their public and withheld examples. On inputs `TATAGC` and `TAGCAG`, the sixteenth returned `TAGC` in place of `TAAG`. Both occur in both input strings in order. Four is the maximum possible length. The function's own specification permits any longest answer. Substituting this property for equality on that task brings the first-patch result to **16/16 on the selected examples**. The exact-match mistake was in our grading harness. The original verdict and all submitted code remain available. [Original grades](agent-grades.json) · [Corrected grades](accounting.json) · [Upstream function and contract](https://github.com/jkoppel/QuixBugs/blob/4257f44b0ff1181dedaedee6a447e133219fcebf/python_programs/longest_common_subsequence.py)

We froze a follow-up using two starting patches per task. Each pair included the actual upstream bug and a valid alternate implementation. On strings the alternate was the real rejected model submission. On graphs we reversed a known-good implementation's input iteration order. The public example in each task both exposed the original bug and admitted multiple legal answers. Each failed check dispatched one fresh editor. We then graded all four final patches per rule, including incumbents that a rule kept. [Follow-up protocol](../../repair_feasibility/ORACLE.md) · [Public inputs, sources and admission decisions](retry/freeze.json)

| Retry decision | Valid incumbents sent back | Genuine defects sent back | Final patches passing all property checks | Final patches the same public check would send back again |
| --- | ---: | ---: | ---: | ---: |
| Equal the reference output | 2/2 | 2/2 | 4/4 | 4/4 |
| Satisfy the output contract | 0/2 | 2/2 | 4/4 | 0/4 |

Every repaired patch also passed the documented property on all ten original string examples or all three original graph fixtures. We stopped after one retry. The last column rechecks the returned code. It identifies four further retry signals, with no further calls charged or observed. The six dispatched repairs took 61.0 seconds of overlapping block time and 113.1 summed editor-seconds. The two calls on already-valid incumbents took 24.69 and 32.26 seconds individually. Computing all four decisions from already observed outputs took a local median of 7.5 microseconds for equality and 34.3 for validity over 100 counterbalanced repeats. Checker development time and subscription dollar charges are unmeasured. [Controlled retry receipts](retry/episodes/) · [Time and tokens](accounting.json) · [Final public outputs](retry/standard-replay.json)

Our first restricted replay marked two graph submissions invalid because its built-ins omitted Python's `id()`. Both patches used object identity to count incoming edges. We repeated the evaluation offline with ordinary CPython and the upstream node class, and checked each finite answer against an independent enumeration. The table uses that replay. All other final semantic grades agreed. [Restricted replay](retry/grades.json) · [Standard-runtime replay and differences](retry/standard-replay.json)

## How to test a retry decision before deployment

1. Find a task where the written contract permits several outputs. Run a known-good implementation twice under a transformation that preserves the set of valid answers. Here, exchanging the input strings preserves every common subsequence. Permuting the order of supplied graph nodes preserves every precedence constraint.
2. Give the checker both observed answers for the same task. A rejection of either known-valid answer demonstrates an unnecessary retry. Add an independently known invalid answer close to the boundary. For strings, test both a common string that is too short and a string of optimal length that is absent from an input. For graphs, test a reversed edge and a repeated or missing vertex.
3. Apply the calibrated checker to saved first submissions. Log which decisions change, the actual cost of a triggered edit, and the contract grade afterward. This allows a team to estimate whether the engineering work would pay off on its own traffic.

| Independently enumerated inputs | Inputs allowing multiple answers | Inputs where the transformed reference exposed a different valid answer |
| --- | ---: | ---: |
| All 3,969 ordered pairs of binary strings of length 0–5 | 1,028 | 1,028 |
| All 543 DAGs on four labeled vertices | 351 | 227 |

Graph order reversal missed **124** ambiguous inputs. Agreement on a transformed input leaves the checker unverified. On both finite domains the property checker agreed with explicit enumeration. The string check tests membership in both inputs and optimal length. The graph check requires every original vertex exactly once and every edge to point forward in the returned order. The finite results concern precisely these domains. [Finite audit](retry/grades.json) · [Input-level record](retry/finite.json.gz)

The reusable CLI takes a trusted checker and independent labeled controls. It reports valid answers sent back, defects accepted, and undecided checks. The included nine controls exercise both sides of the decision. The validity checker accepts all four valid controls and catches all five defects. The literal checker rejects two of the four valid controls. [CLI](../../../../scripts/audit_retry_gate.py) · [Example controls](retry/controls.json)

```powershell
python scripts/audit_retry_gate.py experiments/dependency_memory/results/repair_feasibility_2026-11-26/retry/controls.json --checker experiments.dependency_memory.repair_feasibility.gate_controls:validity
```

## What happened to the original repair-site idea?

We screened all 40 QuixBugs programs. Nine lacked JSON fixtures, seven lacked an `if`, five lacked a determinate public failure and five lacked a public pass under the fixed split and budget. The final cohort had 14 programs and 20 branch sites. Every eligible program had a passing reference, at least one public pass and failure, and usable private examples. During intake we corrected support for standard-library imports inside functions, which restored two cases before any editor dispatch. [Protocol](../../repair_feasibility/PROTOCOL.md) · [All inclusions and exclusions](intake.json) · [Pinned upstream release](https://github.com/jkoppel/QuixBugs/tree/4257f44b0ff1181dedaedee6a447e133219fcebf)

| Search over condition edits | Patches materialized before stopping | Program executions | Sum of per-program median time |
| --- | ---: | ---: | ---: |
| Ordinary fail-fast search | 150 | 204 | 461 ms |
| Exclude branches a failing run never reached | 126 | 223 | 481 ms |
| Also try forcing each possible branch decision | 118 | 271 | 482 ms |
| Also compare original truth and observed operand values | 118 | 309 | 497 ms |

Of 152 possible mutations, coverage ruled out 24 over three sites. Trying both branch outcomes ruled out another eight at one prime-factorization site. Conflicting required actions at identical observations added zero. Eighteen of 20 sites had at least one forced execution revisit the branch, where this single-visit test abstains. Every excluded mutation independently failed a public example on the uninstrumented program. All four searches found the same single public-passing repair, in knapsack, which passed its available private examples. A source-ordered search with unlimited attempts keeps the same first passing patch when it removes only certified failures. The scoped policy would break even against ordinary search here if each avoided patch materialization incurred another 1.11 ms. This is a conditional cost model. The observed local search ran slower. [All sites and mutations](audit.json.gz) · [Eight counterbalanced timing rounds](timings.json.gz) · [Totals](accounting.json)

Only **one of the 16 natural proposals** changed just one predicate. It broadened the condition to read whether any coins remained and passed. No natural submission triggered any veto. The prespecified two-program threshold therefore closed the branch intervention. The editor block consumed 50,056 reported tokens, a median 9.04 elapsed seconds per editor and 48.26 seconds of overlapping block time. The separate transport calibration used 2,547 tokens and 5.39 seconds. These were isolated text-only sessions on one model alias. Public challenge code may have appeared in training. [Allocation and access contract](../../repair_feasibility/LAUNCH.md) · [All sixteen receipts](episodes/) · [Reusable site checker](../../../../scripts/check_repair_site.py)

Reapplying the corrected string property to the original branch study retained the same public and private inputs. All twelve string mutations kept their public and private grades and veto decisions. The mistaken exact grade changed the assessment of a natural editor's broader rewrite. [Sensitivity replay](semantic-search.json)

## Would a better patch selector help?

We also paired consecutive fresh first submissions made under the same task and policy. A perfect selector can improve on a public-failure retry only on a pair with one correct candidate and a **public-passing wrong alternative**. Averaging the two arrival orders, each such pair buys half a success. On the new challenge cohort, all eight pairs had two passing patches after the string-grade correction. On the historical repository-search cohort, seven complete pairs had two correct patches and four had zero. One more pair lacked both submissions. On the earlier review-example cohort all 18 pairs had zero correct patches under its joint grade. A perfect selector added zero over a public-failure retry in each separate cohort. Generating different candidates, supplying feedback or changing the target grade would produce different comparisons. [Pairing rule and derivation](../../repair_feasibility/SELECTION.md) · [Every pair and its original grades](selection.json) · [Challenge regrade](accounting.json)

## Research judgment

This is enough for a reproducible methods note on **auditing the decision that spends the next model call**. Property-based testing, checking alternate valid outputs and forcing branch outcomes are established techniques. The evidence here connects an actual misgraded editor response to a measured retry, verifies the same failure on a second task, and supplies an executable check. Both follow-up tasks were chosen for their multiple-answer contracts. The priority for a broader paper is to estimate how often independent reviewers find this failure in an untouched sample of production retry events, including legitimate rejections, with time and final correctness recorded. [QuickCheck](https://research.chalmers.se/en/publication/?id=237427) · [Angelic Debugging](https://homes.cs.washington.edu/~bodik/ucb/Files/2011/icse11.pdf) · [Nopol](https://arxiv.org/abs/1811.04211) · [QuixBugs](https://jkoppel.github.io/QuixBugs/quixbugs.pdf)

# Which review decision was the next patch supposed to satisfy?

November 24, 2026. This study follows an eight-block editor experiment on NetworkX #7750. Its central question is whether running the project's tests on a patch measures what the editor was asked to do at the historical handoff. The transfer audit and the two formatting comparisons have different selection rules. [NetworkX experiment](../review_editors_2026-11-24/REPORT.md) · [Transfer protocol](../../review_transfer/PROTOCOL.md) · [Formatting experiment](../../review_transfer/FORMATTING.md)

## What the independent screen found

We took all 38 unused review candidates left in a previously screened set of 275 PRs. The remaining cases comprised 32 SymPy, five NetworkX and one Click PR. We froze the frame before reading this set's discussions, then froze judgments of the 250 eligible public discussion messages before opening test changes. Under the prospective rule, zero reviews adopted a new requirement to raise on an identifiable public call. Two nearby cases show why the denominator matters. A Beam contributor suggested adding validation as one of two alternatives. In a matrix-constructor review the reporter wanted early failure, and both the incumbent and its successor already raised `ValueError`. The reviewer changed how a valid matrix was recognized. The screen supplies no second instance of the precise NetworkX exception handoff. [All 38 judgments](review-judgments.json) · [Both constructor implementations](borderline-validation.json)

Comparing the 40 changed test files against their merge parents found two new exception assertions across two PRs. One required only `ValueError` for `BlockDiagMatrix(2, 2)`. The other required `TypeError` and matched a phrase for two complex-to-integer conversions. The remaining 36 PRs had no new assertion of these kinds. These are counts within a finite sample with a strong SymPy imbalance. The audit includes direct exception assertions in changed Python tests. [Test functions and Git blob IDs](test-contracts.json) · [All changed test hunks](test-diffs.json.gz)

The 250 messages comprised 143 conversation posts, 98 inline comments and nine review bodies. The remaining 138 records comprised 97 empty messages, 32 automated posts and nine late publications. Account type is an observable attribute. Authorship of the prose and unrecorded conversations are unknown. One investigator classified the review text. The code and test excerpts retain their source paths and revisions. [Public review records](discussions.json.gz) · [Click license](licenses/Click.txt) · [SymPy license](licenses/SymPy.txt) · [NetworkX license](licenses/NetworkX.txt)

### One public message can be a plausible fix and still fail the new grader

SymPy issue 28221 reported that `int(I / 3)` raised `TypeError` with “Cannot convert complex to int”, while `int(I / 200)` returned zero. A contributor suggested testing comparability. The accepted test required “Cannot convert non-comparable expression to int” for both. That phrase appeared in none of the parent checkout's Python files under `sympy/`, including the tests. It was absent from the captured issue, issue comments, PR description and public review. Both the phrase and test were available in the submitted code once the fix was published. This is an issue-to-test comparison. [Original issue](https://github.com/sympy/sympy/issues/28221) · [Accepted test](https://github.com/sympy/sympy/blob/9b0be93481734535b8e99008d5c25e0c091a6a1b/sympy/core/tests/test_expr.py#L2233)

| Production module in the accepted checkout | Original test, cases passed | Same test with only the message matcher removed |
| --- | ---: | ---: |
| Parent module | 0/2 | 1/2 |
| Accepted module | 2/2 | 2/2 |
| Accepted message with doubled word spaces | 0/2 | 2/2 |
| Message from the public issue on the new branch | 0/2 | 2/2 |
| Different exception class on the new branch | 0/2 | 0/2 |

The two wording substitutions leave the branch, inputs and exception class intact. The last row confirms that the relaxed grader still checks the required class. The study determines exactly what changed the grade. Whether diagnostic formatting is an API promise requires separate evidence from the project. [Prespecified spacing intervention](../../review_transfer/PROTOCOL.md) · [Additional controls](../../review_transfer/WORDING.md) · [Per-case execution records](wording.json)

## The date of the test changes its interpretation

Two formatting disputes surfaced during the review-first pass. We froze their editor protocol after identifying them and before scoring any editor. These cases are exploratory transfers selected for a visible disagreement. The authenticated source histories recover a real incumbent in each case. [Original Click branch](original-click.json) · [Original revision and review anchors](formatting-sources.json)

In Click #2365 an editor removed the brackets around a single distinct type shown in option help. On June 30, 2023 a maintainer chose brackets. The decision was edited 14 seconds after publication. We used that edit time, recovered the October 2022 commit the editor would have inherited, and verified the July 2023 reversion. The present PR commit list was rewritten in November 2024. The old assertions searched for substrings, so both `TEXT` and `[TEXT]` satisfied the old requirement. The incumbent passed all five old parameter cases and only one of the five revised cases. The historical correction passed all five under both versions. [Maintainer decision](https://github.com/pallets/click/pull/2365#issuecomment-1614987153) · [Original incumbent](https://github.com/pallets/click/commit/361ba7129cd4b1057f123d791706b70186ed416e)

In SymPy #28696 the author asked what to print for an unevaluated power. The incumbent printed `1/9` because the test required it. A reviewer asked to preserve the unevaluated denominator, giving `1/(3²)`. The named test switched its expected LaTeX string. The incumbent passed the old test and failed the revised one. The next historical method failed the old test and passed the revised one. Each pair was run with only the method or dated test function replaced on the same checkout. [Reviewer decision](https://github.com/sympy/sympy/pull/28696#discussion_r2598421170) · [Original and revised functions](formatting-methods.json) · [Historical control executions](formatting-controls.json)

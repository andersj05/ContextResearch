# One historical example in a patch handoff

Showing the targeted example produced zero primary passes in six fresh editors on each project. Executing the same example on their submitted methods was more informative. It flagged every public-passing Click patch and 17 of 18 public-passing SymPy patches in the full cohort. The surviving SymPy patch matched all 48 primary outputs but failed eight of the 96 additional inputs. [First-round outcomes](summary.json) · [Patch-check counts](gate.json)

Giving a second editor the actual wrong output changed the result on SymPy. All four such editors passed the public checks and all 48 primary cases, compared with zero of four given the same candidate and expected output alone. Neither arm passed that grade on Click. No repaired method matched every additional output. [One-page brief](../../../../output/pdf/patch-handoff-research-brief.pdf) · [Second-edit outcomes](repair/summary.json)

## The first 36 patches

| Project and evidence given | Public checks and revised named test | Public checks plus all 48 outputs | Also matched all 96 additional outputs |
| --- | ---: | ---: | ---: |
| Click, decision alone | 6/6 | 0/6 | 0/6 |
| Click, nearby example | 4/6 | 0/6 | 0/6 |
| Click, targeted example | 5/6 | 0/6 | 0/6 |
| SymPy, decision alone | 6/6 | 0/6 | 0/6 |
| SymPy, nearby example | 6/6 | 1/6 | 0/6 |
| SymPy, targeted example | 6/6 | 0/6 | 0/6 |

All 36 submissions were applicable. Eighteen independent sessions per project produced eight distinct normalized replacement methods on Click and five on SymPy. On Click, five of six editors given the repeated-choice example still collapsed the repeated literal. One reproduced it but failed a public check. On SymPy, none of the six editors shown the unevaluated reciprocal reproduced its output on the submitted patch. Comparing targeted with nearby on the primary outcome, Click tied in all six blocks. SymPy favored nearby in one and tied in five. Both the exact two-sided conditional probabilities and both Holm-adjusted values are 1.0. The public and revised named test gave the same patch-level pass/fail decisions on these submissions. [All method outputs and test cases](editors.json) · [Randomized comparisons](summary.json)

## Running the example on the submitted patch

Among the 15 Click and 18 SymPy patches passing their public checks, the nearby example accepted every patch. Requiring the targeted example as well accepted zero Click patches and one SymPy patch. On the 48-input grade this rejected all 32 false passes and retained the single true pass. On the broader grade every one of the 33 public passes failed, including the surviving SymPy patch. It printed a stacked fraction where short-fraction mode called for `1 / 13`, and omitted parentheses around a rational base. Even among the twelve decision-only editors who never saw an example in their prompt, executing the targeted example flagged all twelve failing submissions. The subsequent implementations passed both checks and both grids. Each extra check reports a concrete mismatch on one family of inputs. [Prespecified policy comparison](../../review_examples/GATE.md) · [Both grades and all confusion counts](gate.json) · [Reference controls](controls.json)

Every fresh first edit failed the wider grade. Rejecting every submission would therefore catch all 33 public passes that failed it. For 32 of those patches the targeted check identifies a specific input and incorrect output that another editor can inspect. The complete upstream positive controls passed the check.

## What each editor saw

Both projects had a concrete formatting choice and a nearby failure in [the earlier editor study](../review_transfer_2026-11-24/REPORT.md). We chose the examples after seeing those failures. We committed the assignments, input packets, grading programs and reference outputs at `da0aa910` before the first new editor call. Six independently shuffled three-editor blocks per PR compared the decision alone, the decision plus a nearby example, and the decision plus a targeted example. Every editor had the same issue and incumbent method as the earlier decision-only arm. Both example arms included the version observed, the public call and its returned string.

* On Click #2365 the maintainer settled whether to show brackets. The previous implementation of option help could also display repeated choices. One call to the parent of the singleton-formatting change showed `[mint|sage]`. Repeating the first choice showed `[mint|mint]`. The two resulting packets were both 2,760 UTF-8 bytes. Decision alone was 2,497 bytes. Matching the parent on repeated choices measures fidelity to historical behavior. The maintainer's message addressed brackets. [Original review decision](https://github.com/pallets/click/pull/2365#issuecomment-1614987153) · [Parent checkout](https://github.com/pallets/click/commit/243b4b3cf889d706572ab11fb7c6dfc8c952bbb4)
* On SymPy #28696 the reviewer asked the printer to keep an unevaluated power in a denominator. Both added examples displayed an ordinary reciprocal using base 19 and exponent -1 on the incumbent checkout. The call with `evaluate=True` and the call with `evaluate=False` both returned the LaTeX for 1/19. Only that flag differs between the two packets, which are 4,231 and 4,232 bytes respectively. Decision alone was 4,090 bytes. [Original review decision and anchored line](https://github.com/sympy/sympy/pull/28696#discussion_r2598421170) · [Four recorded calls](observations.json)

Success on the primary outcome requires every dated public behavior check and all 48 historical outputs. The 96 additional inputs use different values, including new choice combinations, fractions, negative bases and printer settings. Neither displayed example appears on either grid. We compared the grading reference on all 146 calls, including the two examples, against the entire subsequent upstream checkout. Every string matched on each project, as did the revised named tests. [Exact inputs and controls](controls.json) · [Whole-revision executions](whole-revision.json) · [Frozen protocol](../../review_examples/PROTOCOL.md)

## What Git history could recover directly

On both projects we replaced the incumbent method with the method at the same path in its immediate first parent. Historical restoration was already known to be promising on Click. We recorded the rule before retrieving SymPy's parent. On Click, restoring 698 UTF-8 bytes of method source passed the public checks, all five revised cases, 48/48 primary inputs and 96/96 additional inputs. It exactly reproduced the subsequent method. On SymPy, restoring the 2,249-byte parent method failed the public and revised checks and matched 38/48 and 75/96 inputs. It still printed the disputed numeric power incorrectly. The rule made zero editor calls on both projects. [Frozen restoration rule](../../review_examples/RESTORE.md) · [First-parent methods and Git identities](parent-methods.json) · [All restoration outputs](parent-grades.json)

## A second editor on the first failed decision-only patch

We froze a separate allocation after the first experiment. Each project supplied the first decision-only patch in its original schedule. The Click candidate returned `[mint]` for a repeated visible choice where the parent had returned `[mint|mint]`. The SymPy candidate displayed the equivalent of `1/(19¹)` for a reciprocal that previously displayed as `1/19`. Both candidates passed the public checks and revised named tests. They matched 40/48 and 43/48 primary outputs, respectively.

Four pairs of fresh editors per project saw that project's same candidate, issue, decision, targeted historical call and expected output. Both arms explicitly asked the editor to check the candidate. The output line either stated that the candidate return had been withheld or gave its literal measured value. Only this comparison holds the starting patch and repair instruction fixed. Comparing the first and second experiments also changes the starting code and the task. [Second-round protocol](../../review_examples/REPAIR.md) · [Exact candidates and shuffled allocation](repair/freeze.json)

| Project and second-editor evidence | Shown case reproduced | Public checks passed | Revised named test passed | Public checks and all 48 | Also all 96 additional |
| --- | ---: | ---: | ---: | ---: | ---: |
| Click, expected output only | 0/4 | 1/4 | 4/4 | 0/4 | 0/4 |
| Click, expected and actual output | 2/4 | 0/4 | 2/4 | 0/4 | 0/4 |
| SymPy, expected output only | 0/4 | 4/4 | 4/4 | 0/4 | 0/4 |
| SymPy, expected and actual output | 4/4 | 4/4 | 4/4 | 4/4 | 0/4 |

All four SymPy pairs favored disclosing the measured failure on the primary grade. The two-sided paired probability is 0.125. Three of the four passing repairs matched 88/96 additional outputs. The fourth matched 92/96. All four missed the parentheses around an unevaluated rational base in a denominator. For Click, the two measured-output repairs that recovered visible duplicates also printed repeated hidden type names such as `[TEXT|TEXT]` and lost curly braces around required arguments. All four Click pairs tied on the primary outcome. The direct parent restoration described above passed the entire Click comparison. [Submission-level grades and exact returns](repair/grades.json)

All 16 repair sessions returned a scoped method and complete usage, with 67,312 additional tokens and 282.5 summed editor seconds. Input was 53,632 tokens, including 21,376 cached. Output was 13,680 tokens, including 5,295 reasoning. The study reused the first experiment's calibration and neither re-ran nor replaced an admitted editor. Both projects used one previously failed candidate. [Second-round receipts](repair/episodes) · [Paired comparisons](repair/summary.json)

We also replayed the previous study's one-condition, grader-informed SymPy fix after grading the new repairs. Its production-module digest matched the archived adjustment. It retained its 48/48 result and matched 92/96 additional outputs. The four mismatches used the unevaluated rational base 2/3 with exponent -2 or -3, under both short-fraction settings. This qualifies the earlier 48/48 plus 30/30 result with a wider test and adds zero fresh editors. [Earlier fix and original scope](../review_transfer_2026-11-24/unit-power.json) · [Exact new outputs](previous-fix.json)

## Reproduction and scope

Run `python -m experiments.dependency_memory.review_examples.analysis`, `python -m experiments.dependency_memory.review_examples.gate` and `python -m experiments.dependency_memory.review_examples.repair summary` from the repository root to reconstruct both editor rounds and the checking comparison from recorded evidence. The protocol gives the commands for fresh executions against pinned upstream code. The repair module's `grade` command repeats the 16 second-edit grades. The historical methods are distributed under the [Click](../review_transfer_2026-11-24/licenses/Click.txt) and [SymPy](../review_transfer_2026-11-24/licenses/SymPy.txt) licenses.

Each editor received one turn on the native subscription client with the same model setting, `gpt-5.6-luna` at low effort. The client was `codex-cli 0.169.1`, SHA-256 `f76f94d08b0793bfa129ae62c09341ee32ae96d57e69968ae6b8d7c71a20d8c4`. Sessions had zero prior turns, project instructions and enabled MCP servers. Model training exposure, hidden retries, provider weight hashes and generation seeds are unavailable. The 36 editors used 155,654 total tokens across 733.4 summed generation seconds. The separate calibration used 4,907 tokens. Of the 119,022 input tokens, 22,656 were cached. Of the 36,632 output tokens, 17,401 were reasoning. Both example arms used exactly the same number of input tokens within each PR, 3,137 per Click editor and 3,510 per SymPy editor. [Native receipts](episodes) · [Allocation](freeze.json) · [Exact editor packets](packets)

Case and example selection were investigator work. The batched pair of calls took 0.71 seconds on Click and 15.44 seconds on SymPy in the pinned worker, including process startup and imports. Those times exclude finding the input, downloading or unpacking the archive and editor generation. Subscription dollars are unmeasured. [Source-call receipts](observations.json)

Earlier work already generated tests that expose overfitted repairs and studied how LLM patches respond to visible versus hidden tests. The publishable question here is how the review date changes the grading target and what an editor can do with output available on that date. The two deliberately chosen examples cannot estimate how often a blind selector would find an informative input. [Xin and Reiss](https://cs.brown.edu/people/qxin/papers/testgen_issta17.pdf) · [Ahmed et al.](https://arxiv.org/html/2511.16858v3) · [Prior dated-test experiment](../review_transfer_2026-11-24/REPORT.md)

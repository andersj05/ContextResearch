# Does a review or failing test give an editor a better place to start?

**Keep ordinary search as the default on this evidence.** On the three reviews where all methods submitted patches, ordinary search and search from the reviewed function each passed 4 of 6 final patches. Search from the failing example passed 3 of 6. The function and example searches both surfaced an existing regression-test file outside the diff. That discovery produced no gain on the wider behavioral grade. Four reviews give little precision about other repositories. [One-page PDF](../../../../output/pdf/review-search-2026-11-26.pdf) · [Per-editor grades, times and matched differences](restart/summary.json)

## What happened to the 24 assigned editors?

Each of four previously unused Python reviews received two independent editors per method. All saw the same incumbent checkout, review, nearby code and failing example written from the review. Ordinary editors chose their first lookup. The other editors received a repository lookup starting at the reviewed function or the production calls reached by the example. That lookup consumed one of the same ten slots. All could then search, read and submit multi-file changes. One correction was available after the first public failure. The wider inputs and human successor stayed private. [Recruitment](../../review_search/PROTOCOL.md) · [Frozen budgets and measures](../../review_search/LAUNCH.md) · [Pinned cases and examples](cases.json)

| Outcome | Ordinary search | Reviewed function | Failing example |
| --- | ---: | ---: | ---: |
| Assigned / submitted a patch | 8 / 6 | 8 / 8 | 8 / 8 |
| Passed wider checks on first submission, per 8 assigned | 4 | 6 | 4 |
| Passed wider checks on final submission, per 8 assigned | 4 | 6 | 5 |
| Passed the shared public example on final submission | 5 | 7 | 7 |
| Submitted a correction | 2 | 2 | 3 |
| Saw a historical outside target, per 4 assignments with one | 0 | 2 | 2 |
| Explicitly opened such a target / edited such a target | 0 / 0 | 0 / 0 | 1 / 0 |
| Median elapsed seconds, all 8 assignments | 12.6 | 14.2 | 14.8 |
| Total elapsed editor-seconds | 111.7 | 128.1 | 128.9 |
| Known cumulative editor tokens | 92,517* | 110,870 | 80,192 |

Both unavailable ordinary editors were assigned the same packaging review. The transport rejected unexpected external-action events before either submitted. Their differing times and available usage are retained. The entire two-patch advantage for function search comes from that review. With the two missing ordinary patch outcomes treated as unknown, the ordinary arm could have passed between 4 and 6 of 8. The function-minus-ordinary difference on patch quality is consequently bounded between 0 and 2 passes here. This bound pertains to the unobserved patch outcomes. Delivered patches remain 4 versus 6. [Controlled receipts](restart/episodes) · [Independent replays](restart/grades.json)

## Which reviews changed the result?

Each cell counts final patches passing both the public example and the wider withheld grade per two assignments. The inside-only control applies the contributor's next changes only at paths already in the incumbent diff. All four such controls pass the public example and the checks calibrated to the contributor's revision. The human permutation patch itself fails the wider grade.

| Reviewer request | Ordinary | Function | Example | What the human next changed outside the diff |
| --- | ---: | ---: | ---: | --- |
| Handle one-shot iterators of incomparable permutation elements | 0/2 | 0/2 | 0/2 | Existing regression-test file and a new configuration file |
| Reject an invalid primality-test base | 2/2 | 2/2 | 2/2 | Existing module and stub, moving a different prime helper |
| Reject Boolean timestamps while preserving numeric zero | 2/2 | 2/2 | 1/2 | No outside file |
| Use immutable sets for lock-file marker defaults | 0/2 submitted | 2/2 | 2/2 | No outside file |

For permutations, both guided openers surfaced `tests/test_more.py` on both repeats. One editor explicitly read it. Each arm ultimately passed the successor's narrower permutation scope once. None passed the wider grade that includes repeated values and partial permutations. On the prime review, all six patches passed without opening or editing the other existing module or its stub. Reading the whole human next commit as a list of necessary files gives the wrong answer on both cases. Earlier review research also found that contributors make changes during review for reasons beyond an individual reviewer comment. [Permutation review](https://github.com/more-itertools/more-itertools/pull/834#discussion_r1588017421) · [Prime review](https://github.com/more-itertools/more-itertools/pull/922#discussion_r1868376026) · [Historical controls](controls.json) · [Fregnan, Petrulio and Bacchelli, 2022](https://link.springer.com/article/10.1007/s10664-022-10205-7)

## A shared function can be too late to fix the bug

One trace-guided Marshmallow editor put its Boolean check in the outside file `utils.py`. The patch rejected `False` in seconds mode and passed the public example. Milliseconds mode still accepted `False`. Another trace-guided editor initially omitted an error-format argument, then fixed its patch on the second submission. Both ordinary editors and both function-guided editors passed the wider timestamp grade on the first submission. [Timestamp review](https://github.com/marshmallow-code/marshmallow/pull/2264#discussion_r1584707538) · [Fixed-patch grades](restart/grades.json)

The milliseconds wrapper converts its input to a float, divides by 1,000 and calls `from_timestamp`. We observed the exact argument entering that shared helper on the original checkout. Boolean `False` and the valid integer `0` both arrive as the float `0.0`. Boolean `True` and integer `1` both arrive as the same float `0.001`. The human successor rejects each Boolean and accepts each integer. [Value observations and exhaustive check](restart/collision.json) · [Pinned wrapper and helper](https://github.com/marshmallow-code/marshmallow/blob/845f573c0db34c65a7eb9092af20fa7fe7b1404d/src/marshmallow/utils.py#L194-L211)

**Local bound.** Give these four typed inputs equal weight. A rule whose only input is the type and numeric value at entry to the shared helper has two distinguishable observations. Each observation corresponds to one required acceptance and one required rejection. Any such rule gets one of each pair right, hence exactly 2 of 4. Randomizing with the same side information gives the same expected score. This is an elementary consequence of information loss. It applies to this location and this contract. A check earlier in the call chain can still distinguish the original inputs.

Changing the public witness from seconds to milliseconds catches the incomplete patch on replay. Across the six final timestamp patches, five pass both witnesses. The sixth passes only seconds. The added check took a median 0.74 seconds per invocation across seven saved submissions. These replay results use a case selected after inspecting the outcomes. An agent benefit from prescribing a second witness remains open. [Second-format replay](restart/timestamp-audit.json)

As a secondary audit, we transplanted the next contributor revision's relevant test groups onto clean copies of each patch. The successor passed all 4 permutation, 2 primality, 19 timestamp and 20 marker cases. The incumbent also passed all selected tests on the last three reviews. The timestamp patch that lost the Boolean in milliseconds mode passed all 19 upstream cases. The other trace-guided timestamp patch passed our withheld input checks and failed two upstream exception assertions. Test groups exercise different contracts. This audit took 95.1 seconds on the grading machine. [Upstream tests and control outcomes](restart/upstream.json) · [Marker review](https://github.com/pypa/packaging/pull/888#discussion_r2042576628)

## What time and recruitment bought

The 24-editor restart took **159.3 seconds of wall time** with up to four concurrent sessions and **368.7 summed editor-seconds**. Clocks include checkout preparation, the failing example and trace, search, session setup, model calls and public rechecking. Median time to first proposed patch, among editors who submitted, was 9.2, 9.4 and 9.7 seconds in table order. Among the six matched assignments per arm with submissions from every method, median final times were 18.26, 18.95 and 21.68 seconds. The median within-pair differences relative to ordinary were +1.2 and +1.3 seconds. Production latency on other machines or larger repositories may differ. Independent public and hidden grading took a separate 13.9 seconds. [Timing ledger](restart/summary.json)

\* Ordinary usage includes six completed trajectories and a partial receipt for one interrupted trajectory. One other trajectory lacks a usage receipt. The 283,579 known tokens across the restart are a lower bound. Model routing was `gpt-5.6-luna`, low effort, with pinned Codex CLI 0.169.1, fresh ephemeral threads and a text-only exchange to a sandboxed offline checkout. The sampler seed, immutable weight revision and per-call dollar charges were unavailable. Within-review order was counterbalanced using seed 20261126. [Launch manifest](freeze.json) · [Restart manifest](restart/freeze.json)

The original broker launch consumed 191.4 editor-seconds and at least 101,036 tokens across 24 admissions. It produced zero submissions. A duplicated round field interrupted 23 first replies and the transport rejected an unexpected action on the other identity. The second block used entirely fresh threads after the corrected broker completed a scripted repair and a live toy edit. The two live toy calibrations used 5,465 and 3,049 tokens and took 8.4 and 7.0 seconds respectively. The 11 minutes 25 seconds between recruitment and allocation commits include preparing cases and grading controls. We did not instrument API-only intake time. [Original accounting](first-launch-accounting.json) · [Restart decision](../../review_search/RESTART.md)

The main screen covered 519 comments on 105 PRs, with 37 time-eligible comments on 17 PRs. Four reviews qualified on three projects. A second locked search inspected 300 more comments on 57 PRs across Click, attrs and pytest. Twenty comments on eight attrs PRs survived the timing and direct-child restrictions. None of their next commits changed an existing outside production file. No additional challenge editors were admitted. These selected samples give no population rate. [Main dispositions](screen.json.gz) · [Challenge rule](../../review_search/NECESSITY.md) · [Challenge dispositions](necessity-screen.json.gz)

**Research decision.** The editor comparison gives insufficient evidence to spend on a default guided-search tool. The more useful result for an agent benchmark is a check on the proposed edit site. Pick a failing input and a neighboring valid input, inspect what reaches the site, and see whether the distinction required by the review is still observable. The timestamp case proves this check can rule out a plausible fix. A publishable general performance claim would require new reviews where the check makes a prediction before any editor acts.

## Reproduction

From the repository root, `python -m experiments.dependency_memory.review_search.audit` verifies the committed receipts, grades, screening counts and finite bound offline. Add `--regrade` to rerun all actual submissions with the repository's original CPython 3.12.4 test environment. `--restore` retrieves the eight immutable public checkout archives if a machine lacks them and checks the complete source-tree hashes. The separate upstream-test replay uses the pinned simplejson wheel identified in its ledger. These audit commands make zero model calls. [Audit implementation](../../review_search/audit.py) · [Independent grading code](../../review_search/evaluation.py)

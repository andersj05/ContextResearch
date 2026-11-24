# Does tracing a failing example produce a better patch?

**Tracing passed 0 of 9 fresh issues. Ordinary search and reruns also passed 0 of 9.** Both editors had the same budget and independent upstream grader. The submitted patches tied on every issue. Fifteen of the eighteen editor episodes lost a usable model reply or usage record, and every pair had at least one such loss. The comparison measures what this implementation delivered. The effect of tracing with a functioning editor remains unresolved.

**Both actual edits turned their public example green and still failed the upstream test.** Ordinary search found the breadth-first traversal bug and the trace reached the SymPy array bug. In both cases the submitted code changed the right function. The discrepancy concerned the behavior the example checked. [Submitted patches](patches) · [Independent grades](grades) · [Reconstructed grades](regrade)

## What the two patches did

| Issue and submitting arm | What the public example established | What the independent test still caught |
|---|---|---|
| NetworkX breadth-first layers, ordinary | A source supplied by a one-element generator appeared once in the traversal. The patch initialized the visited set from the already materialized first layer. | Two copies of a source in the input produced two copies in the first layer. The accepted behavior coalesces duplicates. The candidate passed 17 of 18 tests in the file. |
| SymPy nested array diagonals, tracing | Flattening a nested diagonal returned an object instead of raising an index error. The patch mapped the reduced axes back to original axes. | The returned symbolic expression kept four diagonal groups. The expected expression merges them into two. The candidate passed 26 of 27 tests in the file. |

These are two concrete ways an example can help locate a defect while being too weak to certify a repair. The first needs another input. The second needs a stronger assertion on the same input. After grading we added one assertion to each saved example and checked the base, submission and accepted source. Both stronger checks failed on the base and the submitted patch, and passed on accepted source. The independent tests informed the expected outcomes. This is a retrospective illustration of the missing behavior. [Additional assertions and six executions](postgrade-examples.json) · [NetworkX issue](https://github.com/networkx/networkx/issues/8009) · [SymPy issue](https://github.com/sympy/sympy/issues/28823)

There is a small exact consequence for handoffs. Fix either issue and give the accepted source and the submitted patch equal prior probability. A receiving agent gets only the original example's pass/fail bit. Both candidates produce “pass”, so any decision based on that bit has error exactly one half when choosing which candidate it received. In information-theoretic terms the bit carries zero information about candidate identity. The additional assertion produces opposite verdicts on the two candidates, supplying one bit and permitting zero error in this two-candidate task. This calculation uses a chosen prior and a check identified after grading. The cost of discovering such a check on a new issue remains open. [Observed verdicts](postgrade-examples.json)

## Prospective comparison

The rule was committed at `a839c9e7` before the fresh GitHub query. The issue population, counterbalanced order, models, inputs, tools, grader and cost limits were committed at `483a1461` before repair dispatch. The 275 merged-PR records yielded 72 metadata candidates and 22 allocated intake attempts. Nine issues qualified against both controls, three each from SymPy, NetworkX and Click. Eight enrolled examples came from the issue-only writer and one came directly from its public report. Five reports supplied a proposed repair, seven examples failed on accepted source, and one did not fail on the base. Two Babel attempts lacked generated locale data in the source archive. The intake reader converted some displayed doctest outputs to assertions, which can encode a reported bug. Five issue-only writer calls were spent on reports removed at proposal review. The original twelve-issue target exceeded the eligible frame under the per-project quotas. [Frozen protocol](../../trace_repair/PROTOCOL.md) · [Screening](screening.json) · [Attempt provenance](attempts.json) · [Qualification controls](intake)

Each editor saw the same issue, failing example, diagnostic and searchable repository. Ordinary lookup ranked identifiers in the public material. Tracing showed the latest exits of up to eight production functions from the same execution. Both could then search, read, edit, rerun the example and run original tests. The initial source ceiling was 8,000 bytes, with four model turns, 40,000 input-plus-output tokens and 360 active seconds per episode. The common client was Codex CLI 0.169.1 using `gpt-5.6-luna` at low effort on the subscription. The model revision, provider seed and debit were unavailable. Freshness concerns prior allocations in this project. Public historical issues may have been in training. [Implementation](../../trace_repair/IMPLEMENTATION.md) · [Inputs and versions](launch.json) · [Exact packets](packets/edit)

| Original issue | Ordinary lookup showed an upstream change line | Trace showed an upstream change line | Submitted production edit |
|---|---:|---:|---|
| [SymPy #28369, Boolean simplification](https://github.com/sympy/sympy/issues/28369) | No | Yes | Neither |
| [SymPy #28823, nested diagonals](https://github.com/sympy/sympy/issues/28823) | No | Yes | Tracing |
| [SymPy #28280, high-precision inequality](https://github.com/sympy/sympy/issues/28280) | No | No | Neither |
| [NetworkX #8188, graph edit distance](https://github.com/networkx/networkx/issues/8188) | No | No | Neither |
| [NetworkX #8009, breadth-first layers](https://github.com/networkx/networkx/issues/8009) | Yes | No | Ordinary |
| [NetworkX #7645, planar embedding](https://github.com/networkx/networkx/issues/7645) | No | No | Neither |
| [Click #3084, optional option value](https://github.com/pallets/click/issues/3084) | No | No | Neither |
| [Click #3071, feature-flag defaults](https://github.com/pallets/click/issues/3071) | No | No | Neither |
| [Click #2705, Windows color output](https://github.com/pallets/click/issues/2705) | No | No | Neither |

The two starters showed the eventual production file on the same seven issues. They showed an actual changed line on different issues, two for tracing and one for ordinary search. Both omitted every changed line on the other six. This comparison uses all eighteen initial packets and is observable before any model reply. A changed-line hit describes the upstream implementation and permits other valid repairs. [Source packets](starters) · [Per-issue results](results.json)

## Costs and missing observations

| Quantity | Ordinary | Tracing |
|---|---:|---:|
| Independent test passes | 0/9 | 0/9 |
| Public example passes on submission | 1/9 | 1/9 |
| Episodes with a missing reply or usage record | 7/9 | 8/9 |
| Reported input plus output tokens, known minimum | 57,819 | 73,399 |
| Measured active seconds, including unsuccessful calls | 260.6 | 247.2 |
| Additional example reruns / original test commands used | 0 / 0 | 1 / 0 |

Fourteen of 29 repair calls returned a structured answer with usage. Fifteen returned the transport's combined incomplete-reply-or-usage error, ten on the first turn. Their token counts are unknown, making the totals above lower bounds. One answered fourth turn took a SymPy trace episode from 38,724 to 44,900 charged tokens. The host discarded its actions and kept the prior patch. The remaining two uninterrupted episodes were ordinary submissions. Sixteen final checkouts retained the original source. The nine full upstream test files contained 15 named base failures that all passed on accepted code. The grader checked every case that passed on accepted code, including all 15 original failures. [Model receipts](episodes/edit) · [Admitted operations](operations)

There were zero tracing-only wins, zero ordinary-only wins and nine ties. The prespecified exact two-sided paired sign test gives (p=1) with no discordant observations. Reapplying each exported patch to a fresh checkout reproduced every named test status in all 18 grades. No repository had a positive net gain. The expansion criterion was unmet. If each interrupted episode could independently have succeeded or failed after a reliable continuation, holding the other three outcomes fixed, the net count could range from **seven fewer to eight more** passing issues for tracing. This is a missing-data bound on these nine issues. [Endpoint and sign test](results.json) · [Offline audit](../../../../scripts/audit_trace_repair.py)

Preparation used 18 separate issue-only model calls, 60,273 reported tokens and 188.6 aggregate call seconds. The recorded local base/accepted example and test controls took 400.4 aggregate seconds. A separate diagnostic frozen at `8126b7a7` used four calls on a toy generator bug and 13,059 reported tokens. All four produced one structured final message and a valid usage record. Those calls did not reproduce the failure on live repair packets. The live validator records the same error for several conditions, including missing usage, an unexpected number of messages and inconsistent counters. The saved evidence cannot distinguish those causes retrospectively. [Preparation receipts](episodes/writer) · [Diagnostic results](transport-calibration) · [Diagnostic script](../../../../scripts/calibrate_trace_transport.py)

The private test executions took 272.2 aggregate seconds for initial grading and 291.1 seconds for the independent regrade. The final public-example checks took 73.9 seconds and the six post-grade illustration runs took another 29.5 seconds. These are sums of per-execution times across workers. Archive transfer and administrative copying were unmetered. Across the 18 intake calls, 29 repair calls and four calibration calls, the 36 available usage records account for at least 204,550 tokens.

## Reproduction and project use

Run `python scripts/audit_trace_repair.py` from the repository root to check the frozen inputs, allocation, token limits, submitted grades and independent replay against the saved evidence. Run `python -m unittest experiments.dependency_memory.trace_repair.test_contract -v` to check trace ordering, byte bounds, patch application and the sign-test interval. Source archives are identified by upstream commit and SHA-256. The three-repository study did not measure general coding-agent throughput or a research-wide benefit from tracing.

To execute the upstream tests again, use CPython 3.12.4 on Windows. The fetch step downloads the pinned public archives. The regrade itself runs offline and writes a new report. On a workspace with the study runtime and archives already present, only the last command is needed. Omit `--issue` to run all eighteen submissions. [Runtime lock](runtime-lock.txt) · [Patch replay command](../../../../scripts/regrade_trace_patches.py)

```powershell
$study = 'experiments/dependency_memory/results/trace_repair_2026-11-24'
py -3.12 -m venv build/trace-repair-20261124/runtime
build/trace-repair-20261124/runtime/Scripts/python.exe -m pip install -r "$study/runtime-lock.txt"
python -m experiments.dependency_memory.trace_repair.sources "$study/tasks.json"
python scripts/regrade_trace_patches.py --issue networkx-8013 --output build/trace-bfs-recheck
```

Keep example execution as a localization tool. For patch acceptance, retain an independent assertion about the returned value or behavior on a neighboring input. The next fair test of tracing requires a transport that records which message or usage check failed on realistic repair packets, plus a prospective stopping rule for technical losses. These nine pairs provide no basis for switching the default lookup.

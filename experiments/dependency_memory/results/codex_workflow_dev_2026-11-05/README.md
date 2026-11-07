# Five-task native Codex development comparison

**The integration runs, but this pilot does not establish a practical benefit from the helper.** Fifteen GPT-5.6 Luna low episodes produced thirteen patches that pass the frozen tests and two infrastructure-blocked attempts. Four tasks provide usable three-way coding comparisons.

## Four usable task comparisons

| Configuration | Correct tasks | Agent time | Reported tokens | Uncached input + output |
|---|---:|---:|---:|---:|
| Normal Codex | 4/4 | 11.23 min | 1,158,099 | 140,499 |
| Codex + context tool | 4/4 | 8.49 min | 935,531 | 115,307 |
| Context tool + grouping advice | 4/4 | 10.63 min | 1,391,805 | 124,605 |

Relative to native, optional context records **19.22% fewer reported tokens**, **24.47% less agent time**, and **17.93% fewer uncached-input-plus-output tokens**. Grouping advice records **20.18% more reported tokens**, **5.41% less agent time**, and **11.31% fewer uncached-input-plus-output tokens**. These are descriptive configuration-level differences, not demonstrated causal benefits of selection or grouping.

Median task-paired time/token ratios are **0.7503 / 0.6477** for context and **0.9595 / 1.0668** for grouping advice, relative to native. All paired correctness outcomes tie at 4/4; this does not establish equivalence.

## What the agents actually used

- Only **4 of 8** working treatment episodes invoked the helper.
- Two invocations returned reduced source views: DEV4/grouping and DEV3/grouping.
- Both DEV2 treatments fell back to the entire **174,587-byte** module because of a conditional definition. Bytes are not tokens.
- The context-only arm never used a reduced view: it ignored the helper on three tasks and received the full module on the fourth. Its aggregate savings therefore cannot be credited to successful source selection.
- **No episode invoked the grouping command**, including the multi-function task. Native Codex already made coordinated multi-function edits.

The next engineering priorities are a useful bounded fallback, reliable tool adoption, and stable episode isolation. A larger efficacy study should follow those fixes; the proposed thirty-task cohort remains unperformed.

## All allocated attempts

| Configuration | Correct / attempted | Agent time | Reported tokens | Uncached input + output |
|---|---:|---:|---:|---:|
| Normal Codex | 5/5 | 13.04 min | 1,341,073 | 183,569 |
| Codex + context tool | 4/5 | 9.39 min | 1,043,312 | 124,016 |
| Context tool + grouping advice | 4/5 | Unknown (one missing) | 1,493,884 | 139,004 |

The evaluated episodes report **3,878,269 tokens**. Three separately retained infrastructure calibration episodes report **85,895**, giving **3,964,164** across all eighteen recorded episodes. These are client-reported input + output counts; cached input and reasoning output are subsets, not additional tokens. Subscription debit and monetary cost are unknown. Native internal service-request/retry counts are not inferred from episode counts.

Both boltons treatments could not read their checkout and produced no patch. They are retained and never retried. The native boltons patch passes 525 tests, but there is no usable boltons coding comparison. A frozen [administrative continuation](CONTINUATION.md) rebuilds only never-admitted checkouts and checks access before each remaining episode. The budget stays fifteen evaluated episodes. One blocked child completed its model turn after the controller was stopped, so usage is known but exact client wall time and exit status remain missing.

Agent time includes its model/tool loop and its own tests. Trusted grading, development/setup work, and offline replay are separate. Failed checks and Git/environment troubleshooting remain in the trajectories and can affect time and tokens.

## Actual patches

| Task | Configuration | Frozen tests | Agent seconds | Reported tokens | Patch |
|---|---|---|---:|---:|---|
| DEV1 | Normal Codex | 763 passed | 232.2 | 557,221 | [Saved diff](episodes/dev1--native/patch.diff) |
| DEV1 | Codex + context tool | 763 passed | 188.0 | 412,361 | [Saved diff](episodes/dev1--context/patch.diff) |
| DEV1 | Context tool + grouping advice | 763 passed | 237.7 | 630,902 | [Saved diff](episodes/dev1--context_group/patch.diff) |
| DEV2 | Normal Codex | 749 passed | 163.5 | 233,001 | [Saved diff](episodes/dev2--native/patch.diff) |
| DEV2 | Codex + context tool | 749 passed | 135.4 | 325,510 | [Saved diff](episodes/dev2--context/patch.diff) |
| DEV2 | Context tool + grouping advice | 749 passed | 164.1 | 447,768 | [Saved diff](episodes/dev2--context_group/patch.diff) |
| DEV3 | Normal Codex | 187 passed, 1 skipped | 121.6 | 187,585 | [Saved diff](episodes/dev3--native/patch.diff) |
| DEV3 | Codex + context tool | 187 passed, 1 skipped | 84.0 | 104,175 | [Saved diff](episodes/dev3--context/patch.diff) |
| DEV3 | Context tool + grouping advice | 187 passed, 1 skipped | 92.3 | 132,580 | [Saved diff](episodes/dev3--context_group/patch.diff) |
| DEV4 | Normal Codex | 180 passed | 156.8 | 180,292 | [Saved diff](episodes/dev4--native/patch.diff) |
| DEV4 | Codex + context tool | 180 passed | 101.8 | 93,485 | [Saved diff](episodes/dev4--context/patch.diff) |
| DEV4 | Context tool + grouping advice | 180 passed | 143.5 | 180,555 | [Saved diff](episodes/dev4--context_group/patch.diff) |
| DEV5 | Normal Codex | 525 passed | 108.3 | 182,974 | [Saved diff](episodes/dev5--native/patch.diff) |
| DEV5 | Codex + context tool | Infrastructure blocked; 6 regressions fail | 54.1 | 107,781 | [Saved diff](episodes/dev5--context/patch.diff) |
| DEV5 | Context tool + grouping advice | Infrastructure blocked; 6 regressions fail | Unknown | 102,079 | [Saved diff](episodes/dev5--context_group/patch.diff) |

See the [source review](PATCH_REVIEW.md) for broader changes and unmeasured behavior/performance costs. Passing the declared tests is not proof that every patch is ready to merge. Each episode also retains its final response, full changes, controlled JSON event stream, and trusted grading output.

## Scope and verification

- Five deliberately selected public historical bug fixes, one realization per configuration; training exposure is possible. The four usable paired tasks are in two Python libraries. The class-based boltons comparison was lost to infrastructure failure.
- Same installed Codex CLI, GPT-5.6 Luna low, single worker and 600-second episode ceiling. Backend revision and sampling seed are unavailable. Native personalized plugins/memory/configuration were suppressed equally; this is not the user's entire deployed setup.
- The frozen grader targets `tests` for more-itertools/boltons and `toolz/tests` for toolz. The protocol's entire-repository-suite wording overstates that command: benchmark tests, toolz sandbox tests, and optional doctests are outside this primary grade.
- A partial DEV5 report was briefly outside denied paths during two DEV4 episodes before relocation into the evaluator boundary. This is a temporary access-contract gap even without an observed read; see [development caveats](development_caveats.json).
- Repeated compaction/irreversible-memory benefit, general superiority, novelty, significance and monetary savings are not established. C75 and the manuscript's practical-benefit boundary are unchanged.

[Independent reconstruction/replay](independent_audit.json) reproduces all fifteen grades and exact patches, recomputes all usage, checks frozen inputs and verifies the shared runtime is unchanged. Recorded actions contain no evaluator/preview access. The [offline test record](verification/offline_tests.json) covers all 1,173 IDs: 1,159 passes and 14 skips after documented environment rechecks. Catalog freshness, the 48-source paper preview and all 259 categories of the [full scientific validator](verification/repository_validation.json) pass. The [verification history](verification_history.json) preserves storage/import-path issues and their resolution without changing model evidence.

## Inspect or reproduce offline

Run from the repository root:

```powershell
python scripts/export_codex_workflow_report.py --serve
python scripts/audit_codex_workflow.py
```

The report opens at localhost port 8768 and includes side-by-side patches, exact prompt text, test output and helper-use details. The generated preview is under `build/codex-workflow/grading/review-report/`, inside the denied evaluator boundary. Export/replay makes no model calls. Original prompt files retain Windows CRLF storage; submitted LF text hashes are checked separately.

Primary records: [protocol](../../codex_workflow/PROTOCOL.md), [original manifest](manifest.json), [continuation manifest](continuation_manifest.json), [comparison](comparison.json), [task validation](task_validation.json), and [task provenance](../../codex_workflow/tasks.json). The original frozen package and evidence paths remain unchanged.

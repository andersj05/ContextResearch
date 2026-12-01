# Completed 64-run MCP policy pilot

This report is generated from the frozen analysis and the post-run accounting audit.

Common validity: **pass**. Joint primary gate: **fail**. Selector-use gate: **fail**. Continue selector replication: **fail**.

The primary gate requires one common quality or efficiency route against both native and reader. The separately frozen selector-use requirement is at least 8/16 bundle identities. These are selected-pilot investment thresholds, not significance or equivalence tests.

## Arms

| Arm | Passing patches /16 | Reported tokens | Native minutes | Helper users /16 | Support-selection users /16 |
|---|---:|---:|---:|---:|---:|
| native | 12 | 4,737,893 | 25.905 | 0 | 0 |
| reader | 12 | 5,278,673 | 28.182 | 1 | 0 |
| cost | 13 | 6,330,306 | 30.801 | 0 | 0 |
| bundle | 14 | 5,046,235 | 27.660 | 0 | 0 |

Tokens are reported input plus output, with cached input counted once. All attempts remain included. Native time includes in-episode startup and tool work. Provider revision, sampling seed and actual subscription debit are unavailable.

## Task outcomes

| Task | Native /2 | Reader /2 | Cost /2 | Bundle /2 |
|---|---:|---:|---:|---:|
| boltons-474 | 2 | 2 | 2 | 2 |
| boltons-475 | 2 | 2 | 2 | 2 |
| cachetools-441 | 2 | 2 | 2 | 2 |
| cachetools-445 | 0 | 1 | 1 | 2 |
| humanize-465 | 2 | 2 | 2 | 2 |
| humanize-471 | 2 | 1 | 2 | 2 |
| markdown-1677 | 2 | 2 | 2 | 2 |
| markdown-1678 | 0 | 0 | 0 | 0 |

## Predeclared task strata (descriptive)

These are the five dependency-bearing and three local tasks identified in the frozen protocol. No subgroup replaces the full-cohort gate.

| Stratum | Arm | Passing / scheduled | Reported tokens | Native minutes |
|---|---|---:|---:|---:|
| Dependency-bearing | native | 6/10 | 2,955,260 | 16.620 |
| Dependency-bearing | reader | 7/10 | 3,819,878 | 20.007 |
| Dependency-bearing | cost | 7/10 | 4,797,470 | 22.808 |
| Dependency-bearing | bundle | 8/10 | 3,378,907 | 18.551 |
| Local | native | 6/6 | 1,782,633 | 9.285 |
| Local | reader | 5/6 | 1,458,795 | 8.175 |
| Local | cost | 6/6 | 1,532,836 | 7.993 |
| Local | bundle | 6/6 | 1,667,328 | 9.109 |

## Observed index coverage

Only returned packets describe model-observed index coverage. These counts are not semantic-completeness guarantees.

| Identity | Command | Python files | Symbols | Source bytes | Limit hit | Skipped count |
|---|---|---:|---:|---:|---|---:|
| humanize-465--r1--reader | map | 13 | 115 | 120390 | False | 0 |
| humanize-465--r1--reader | context | 13 | 115 | 120390 | False | 0 |
| humanize-465--r1--reader | map | 13 | 115 | 120390 | False | 0 |
| humanize-465--r1--reader | context | 13 | 115 | 120390 | False | 0 |

The pre-run checkout inventory is separate. No cost or bundle packet contrast can be inferred from episodes that made no helper calls.

## All directed comparisons

A ratio below one favors the first arm on that resource. Ratios are displayed rounded; the gates use exact integer inequalities.

| Treatment vs comparator | Pass difference | Pooled tokens | Pooled time | Median task token ratio | Median task time ratio | Quality route | Efficiency route |
|---|---:|---:|---:|---:|---:|---|---|
| native_vs_reader | +0 | 0.8976 | 0.9192 | 0.8892 | 0.8233 | fail | fail |
| native_vs_cost | -1 | 0.7484 | 0.8411 | 0.9985 | 0.9303 | fail | fail |
| native_vs_bundle | -2 | 0.9389 | 0.9366 | 0.9532 | 0.9498 | fail | fail |
| reader_vs_native | +0 | 1.1141 | 1.0879 | 1.1336 | 1.2184 | fail | fail |
| reader_vs_cost | -1 | 0.8339 | 0.9150 | 1.0254 | 1.0772 | fail | fail |
| reader_vs_bundle | -2 | 1.0461 | 1.0189 | 0.9897 | 1.0958 | fail | fail |
| cost_vs_native | +1 | 1.3361 | 1.1890 | 1.0015 | 1.0846 | fail | fail |
| cost_vs_reader | +1 | 1.1992 | 1.0929 | 0.9754 | 0.9294 | fail | fail |
| cost_vs_bundle | -1 | 1.2545 | 1.1136 | 1.0060 | 1.0225 | fail | fail |
| bundle_vs_native | +2 | 1.0651 | 1.0677 | 1.0511 | 1.0530 | fail | fail |
| bundle_vs_reader | +2 | 0.9560 | 0.9815 | 1.0112 | 0.9128 | pass | fail |
| bundle_vs_cost | +1 | 0.7972 | 0.8980 | 0.9941 | 0.9782 | fail | pass |

Per-task resource ratios, repository gains, all episode values and missing-outcome bounds are retained in [the frozen analysis](final-analysis.json). No secondary contrast rescues the joint primary gate.

## Accounting and verification

- 64 saved dispositions; 13,499 launch bindings verified.
- 64 distinct reported native session IDs; no reuse across identities.
- 49,200 named trusted case outcomes and 49,200 independently replayed outcomes match.
- Native process time: 112.548 minutes.
- Outside-episode grading: 13.757 minutes trusted, 13.151 minutes replay.
- The 26 qualifying control receipts contain 8.259 measured minutes; 0 lack timing. Complete preparation wall time is not available.
- The approved second smoke is separate: 134,368 reported tokens, 72.750 seconds and two passing 19-case grades. The original failed smoke remains retained with unknown usage.

The Boltons amendment excludes 12 cases from actor public commands only. Full trusted grading remains unchanged. The audit checks raw native usage, prompt identities, grades, replay, session freshness and the saved frozen analysis; it also hashes the retained episode/grading evidence. Concrete access probes and bound profiles are not a universal isolation proof.

## Failed repairs

- `cachetools-445--r1--native`: 1 failing/error case outcomes.
- `cachetools-445--r1--reader`: 1 failing/error case outcomes.
- `markdown-1678--r1--cost`: 4 failing/error case outcomes.
- `markdown-1678--r1--bundle`: 1 failing/error case outcomes.
- `markdown-1678--r1--native`: 2 failing/error case outcomes.
- `markdown-1678--r1--reader`: 2 failing/error case outcomes.
- `markdown-1678--r2--reader`: 2 failing/error case outcomes.
- `markdown-1678--r2--native`: 1 failing/error case outcomes.
- `markdown-1678--r2--bundle`: 1 failing/error case outcomes.
- `markdown-1678--r2--cost`: 1 failing/error case outcomes.
- `humanize-471--r2--reader`: 2 failing/error case outcomes.
- `cachetools-445--r2--cost`: 1 failing/error case outcomes.
- `cachetools-445--r2--native`: 1 failing/error case outcomes.

Exact case identities and descriptive helper/cost totals are in [the closeout audit](closeout-audit.json).

## Scope

Eight selected historical public tasks, four repositories, two repetitions per arm. Training exposure is unknown. The [pre-run size inventory](source-inventory.json) describes these checkouts; it does not identify repository-size scaling. The current heuristic is not draft 0.4's recovery policy, and source remains recoverable. This pilot does not validate that theorem or show a native-compaction gain.

[Frozen protocol](../../mcp_policy_transfer/design_2026-11-16/PROTOCOL.md) · [Approved amendments](../../mcp_policy_transfer/execution_2026_11_16/ADOPTION.md) · [Launch manifest](launch-manifest.json) · [Source audit script](../../../../scripts/audit_mcp_policy_transfer.py)

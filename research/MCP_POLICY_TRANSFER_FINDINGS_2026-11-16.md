# Completed optional-MCP policy pilot

November 16, 2026. All 64 frozen identities complete with known usage, trusted
grades and independent patch replays. The joint primary continuation gate and
the selector-use gate both **fail**. This result does not justify expanding the
current bundle implementation on the strength of this pilot.

The [complete report](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/REPORT.md)
contains every arm, task, predeclared task stratum and directed comparison. The
[frozen analysis](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/final-analysis.json)
retains episode values, repository gains, pooled and median task ratios, and
the original decision rules. No identity was retried or removed.

## Result and decision

| Arm | Passing repairs | Reported input + output tokens | Native minutes | Helper users |
|---|---:|---:|---:|---:|
| Native | 12/16 | 4,737,893 | 25.905 | Not offered |
| Reader | 12/16 | 5,278,673 | 28.182 | 1/16 |
| Cost-only | 13/16 | 6,330,306 | 30.801 | 0/16 |
| Bundle | 14/16 | 5,046,235 | 27.660 | 0/16 |

Bundle has two additional passing patches against native, but both gains are
on `cachetools-445`. The frozen quality rule requires positive net gains in at
least two repositories against each primary comparator. Bundle uses 6.508%
more reported tokens and 6.774% more native time than native; it also fails the
15% token-saving route. The joint primary gate therefore fails.

Bundle passes the quality route against reader alone: two additional repairs
across Humanize and Cachetools, 4.403% fewer tokens and 1.853% less native time.
Its secondary comparison against cost passes the efficiency route: one extra
repair, 20.285% fewer tokens and 10.197% less time. Neither contrast rescues the
failed joint primary gate. The median task token ratio against cost is 0.9941,
so the pooled saving must not be described as a uniform task-level reduction.

Only one of 48 helper-enabled identities calls the helper: the first Turkish
reader run makes two maps and two explicit full reads. Its four packets total
27,566 inner-JSON bytes and 3.224 seconds of recorded helper operation time.
The observed map covers 13 Python files, 115 symbols and 120,390 source bytes,
with no reported index limit or skipped files. These static index counters do
not establish complete semantic coverage. No cost or bundle packets are
observed, so there is no observed packet contrast exposing the evidence penalty.
No bundle identity executes supporting-source selection: **0/16**, below the
frozen **8/16** attribution threshold. The repair-count differences cannot be
attributed to practical use of that selector.

Keep this implementation out of a larger replication on this evidence. Under
the frozen decision table, at most propose one bounded interface/adoption
follow-up before further investment. No follow-up allocation is launched here.

## Task and size limits

Five tasks have 8/8 passing repairs. The Bengali task has 7/8; the descriptor
task has 4/8; the reference/footnote task has 0/8. The predeclared dependency
stratum has 28/40 passing repairs, versus 23/24 on local tasks. These descriptive
subgroups do not replace the full-cohort decision or identify a causal effect.

The [pre-run size inventory](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/source-inventory.json)
contains 43–473 materialized files per task, roughly 250 KB–2.54 MB overall,
and 61,844–615,973 production bytes. The two similarly sized Markdown snapshots
have opposite 8/8 and 0/8 outcomes, illustrating task variation within one
codebase. Eight selected historical tasks across four repositories do not
identify repository-size scaling. Training exposure is unknown; repetitions
remain clustered by task and provider sampling seeds are unavailable.

## Integrity, costs and amendments

The [closeout audit](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/closeout-audit.json)
reproduces the frozen analysis, independently rechecks the primary inequalities,
verifies all 13,499 launch bindings and 64 distinct reported native session IDs,
and matches 49,200 named trusted case outcomes to 49,200 independent replay
outcomes. All 64 native runs complete; there are no timeouts or unknown usage
records. The 13 failing repairs remain in all denominators and resource totals.

The allocation reports 21,393,107 input-plus-output tokens, including cached
input once, and 112.548 native process minutes. Trusted grading takes another
13.757 minutes and independent replay 13.151 minutes. The 26 qualifying control
receipts contain 8.259 measured minutes; full preparation wall time is unknown.
These are episode usage and measured process times, not verified dollar charges
or complete project costs. The requested model is `gpt-5.6-luna`, low effort,
through native Codex subscription; the pinned client is 0.169.0-alpha.11.1.
An immutable provider revision and actual subscription debit are unavailable.

Both [prospective amendments](../experiments/dependency_memory/mcp_policy_transfer/execution_2026_11_16/ADOPTION.md)
were explicitly approved before the efficacy allocation. Exactly 12 Boltons
socket/asyncio cases are excluded from each actor public command; full trusted
663/653-case suites remain unchanged. The separate second smoke passes two
19-case grades with 134,368 reported tokens and 72.750 seconds. The first smoke
failed before a model turn and retains unknown usage. Neither smoke is an
efficacy observation. Original proposals and failed attempts remain intact.

Prelaunch qualification includes 35 focused checks, 112 actor/server boundary
probes, 24 full controls and two amended public controls. The
[prelaunch validation record](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/approved-execution/validation.json)
retains the original full-suite failures and their unchanged scoped rechecks;
do not relabel that original sweep as clean. Concrete boundary probes are not a
universal isolation proof. [Final repository verification](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/POST_RUN_VALIDATION.md)
passes the full scientific validator, catalog/tool checks, closeout audit and
paper build. It remains separate from model observations.

## Relationship to draft 0.4

The existing source selector is a heuristic. This pilot supplies neither a
calibrated missing-evidence check nor measured complete-recovery alternatives,
and source remains recoverable. It does not test Proposition 9's premises,
refute the mathematical result, or demonstrate a native-compaction gain.
The practical bridge still requires a prospective operational test of when
probing beats bypass/recovery, including out-of-sample predictions and a simple
fixed-strategy control. The present results do not supply that bridge.

[Frozen protocol](../experiments/dependency_memory/mcp_policy_transfer/design_2026-11-16/PROTOCOL.md)
· [Preparation and retained failures](../experiments/dependency_memory/results/mcp_policy_transfer_launch_2026-11-16/README.md)
· [Audit/report generator](../scripts/audit_mcp_policy_transfer.py)

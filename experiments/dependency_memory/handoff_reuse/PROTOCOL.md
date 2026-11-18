# Handoff of executable observations, offline protocol v1

Frozen November 18, 2026, before acquiring or executing the six held-out releases.
Development evidence came from the earlier Markdown and Cachetools repair review.
The cutoff is an engineering guess. No timing or answer from any held-out
package was used to choose it. Preserve the Git commit and input hashes.

## Population and question

The receiver must return the exact JSON outcome of named deterministic public
Python invocations on the current local checkout. The unit is a handoff within
an upstream repository. The three held-out upstreams, in fixed order, are
more-itertools (10.5.0, 10.6.0), toolz (0.12.1, 1.0.0), and sortedcontainers
(2.3.0, 2.4.0). Use the official PyPI source distributions, bind each SHA-256
before executing it, and retain licenses. Acquisition is preparation. All
measurement runs use only local inputs. An unavailable or incompatible release
is a recorded integration problem. Retain its place in the cohort.

There are three operations per repository. For more-itertools use chunking
(strict option), stepped windows, and uniqueness with a key. For toolz use
partition with/without remainder, sliding windows, and frequencies with/without
a key transformation. For sortedcontainers use sorted-list range endpoints,
sorted-set slicing direction, and sorted-dictionary item lookup. Reduce long
outputs deterministically to bounded, explicitly defined observations. A
captured application exception is a legitimate observation. An unexpected
exception type, import failure, timeout, crash or protocol failure is an
invalid execution. Freeze the exact commands, protected worker, version and
source bindings in a second manifest before the first held-out execution.

Each sender runs the six combinations of three operations and input sizes
5 and 50,003, with variant zero. Inputs use (37*i+offset) modulo 997, normally
offset 11. Seven workloads have equal weight in each repository.

| Handoff | Sender and receiver | Requested commands |
|---|---|---|
| repeat | older release, same profile | All six original commands |
| partial | older release, same profile | All six, switch variant on odd zero-based positions |
| new arguments | older release, same profile | All six, switch every variant |
| new release | older then newer release | All six original commands |
| new configuration | newer release, offset 11 then 23 | All six original commands |
| short checks | newer release, same profile | The three original small commands |
| long checks | newer release, same profile | The three original large commands |

This is a constructed handoff schedule on real upstream releases. Its mix is
public and supplies no estimate of how often a production log hits. Historical
repair trajectories and hidden evaluator tests are unavailable to the rules.

## Strategies and access

1. Direct execution retains no answers and reruns every requested command.
2. The plain command log retains every prior exact command and result. Use an
   indexed dictionary, read it once per handoff, check arguments and public
   version/configuration first, and validate source identity once if any entry
   can be reused. Execute every miss through the same local worker as direct.
3. The frozen rule uses the exact same log, reader and recovery. Its only
   policy change is to retain a prior result when its measured warm execution
   took at least 2,000,000 ns. It predicts that retaining the slower commands
   and directly rerunning faster ones will reduce overall handoff latency.

The sender's execution time is observed before the receiver's request. No
policy can see future timings, gold outcomes, test grades or future subsets
when choosing what to keep. Bind exact command arguments, implementation,
source bytes, runtime profile and configuration. An old release or changed
configuration must never verify a current result. Validate modified source
under an unchanged nominal release in an independent negative control.
Give the plain log every validation shortcut available to the rule. The
source may remain readable and all checks may be rerun. This is recoverable
information and the handoff carries no provider session or hidden memory.

## Timing and decision

Measure once-only acquisition, materialization and runtime binding separately.
Capture common sender executions in an independent process and report their
time. Each arm pays its own incremental retention, validation, serialization
and log I/O. Each receiver runs in a fresh process with the same interpreter.
Primary cost equals incremental sender logging time plus wall time from
receiver process launch through return of its answers, including startup,
any imports, validation and all miss reruns. Also report within-worker and
common-work-inclusive times, log bytes, hits, reruns and false verified
answers. Gold is a separate direct execution of every requested command.
Every eligible outcome must match gold, including exceptions. Store the
prospective retained identities before running any receiver in its block.

Use six timing blocks per repository/workload. Each arm occupies every serial
position twice via all permutations, in deterministic shuffled order with seed
2026111805. One worker at a time. Sum the six block costs in each workload.
The primary pooled ratio uses equal numbers of blocks per workload and
repository. Report repository and workload-specific ratios. These are local
wall times with repetitions within three selected repository clusters.

Call the frozen rule a practical winner only at zero wrong answers and at
least 10% lower pooled primary time than **each** fixed control, with lower
total time than both in at least two of the three repositories. Also report
raw ordering, even below the 10% margin. A missing block leaves the primary
comparison incomplete. Keep interrupted or invalid executions with reasons.
Any infrastructure correction is dated and cannot change the rule, population,
schedule, primary metric or exclusion criteria. Never refit on this cohort.

The named-command study measures reuse and recovery. Estimating which public
check a developer needs from issue prose is a separate discovery question.
The earlier public prompts derived from upstream accepted behavior cannot
serve as blind discovery inputs. An online study requires its own prospective
protocol and metering and cannot convert local latency into model savings.

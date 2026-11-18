# Selective retention lost to a plain command log

The rule frozen at Git commit `3fe14fa7` retained a result when its previous
warm execution took at least two milliseconds. Commit `d065b84f` bound the
commands, source releases, scoring code and randomized timing schedule before
the first held-out execution. All 126 blocks finished. All three arms returned
the exact independently observed result on all 648 requested commands per arm.

| Strategy | Primary seconds | With prior capture, seconds | Verified hits | Reruns | Serialized log bytes |
|---|---:|---:|---:|---:|---:|
| Rerun directly | 55.811 | 112.013 | 0 | 648 | 0 |
| Plain indexed command log | **52.934** | **109.135** | 270 | 378 | 91,542 |
| Selective rule | 54.715 | 110.917 | 108 | 540 | 72,180 |

Primary time includes each arm's retention and a fresh receiver through its
last answer. The common sender capture adds 56.202 seconds per arm. Incremental
sender costs were 0.000, 3.526 and 3.328 seconds respectively. In-receiver work
was 23.511, 15.450 and 19.096 seconds. The remainder includes receiver process
startup, imports outside the inner timer, transport and teardown. Release
acquisition took 1.728 seconds and the freeze's materialization check took
1.211 seconds. Each independent reference execution has a separate wall-time
receipt. Bytes measure total serialized handoff payload across the study.

| Held-out upstream | Direct seconds | Log seconds | Selective seconds |
|---|---:|---:|---:|
| more-itertools | 18.021 | **15.359** | 16.868 |
| toolz | **20.644** | 22.300 | 21.452 |
| sortedcontainers | 17.146 | **15.275** | 16.396 |

The selective rule was 1.96% faster than direct execution and 3.37% slower
than the plain log. It was fastest in zero of three repositories. Its
prespecified 10%-against-both and repository-spread criteria both failed.
The plain log was 5.16% faster than rerunning overall. These are descriptive
totals for three selected upstreams on this Windows installation.

| Authored handoff | Direct seconds | Log seconds | Selective seconds |
|---|---:|---:|---:|
| Exact repeat | 7.999 | 4.984 | 7.573 |
| Partial overlap | 8.306 | 11.496 | 8.869 |
| All arguments changed | 7.913 | 8.431 | 8.426 |
| Release changed | 8.383 | 8.894 | 8.543 |
| Configuration changed | 8.137 | 8.690 | 8.746 |
| Short repeats | 7.050 | 5.156 | 7.579 |
| Long repeats | 8.023 | 5.282 | 4.980 |

On short repeats, the log answered all 54 requests from records. The rule
reran all 54. On partial overlap, the authored alternation changed the
arguments of the large calls. All 54 hits available to the log were small
calls, and the rule retained none of them. A cheap call can still be worth
keeping when a hit avoids initializing the library and when several requests
share one validation. The timing evidence does not isolate each component
experimentally. The lower workload-specific time on long repeats is a
descriptive subgroup and leaves the registered primary decision intact.

A post-hoc subtotal illustrates how strongly the decision depends on the mix.
Across partial overlap, new arguments, new release and new configuration
combined, direct execution took 32.738 seconds, the plain log 37.511 and the
rule 34.584. This subtotal reuses the frozen receipts with the three
exact-repeat regimes omitted. The registered decision uses all seven regimes.

The gold process used the same invocation and output reduction code as the
receiver. Its exact answers establish reproducibility with fresh execution.
A shared mistake in the command definition is outside that check.

The operation families, input sizes and seven handoff types are authored.
Real library code, observations and machine times were measured. Deployment
frequencies, issue-to-checklist discovery, agent repair and native compaction
require separate evidence. The lookup is valid only for the sealed deterministic
profile. SHA-256 binds the public source and implementation, with a common
installation fingerprint established at setup. The study trusts the local
producer and interpreter installation. Other runtime files, external state
and nondeterministic commands would require additional validation.

The [protocol](../../handoff_reuse/PROTOCOL.md), [release provenance](sources.json),
[machine and schedule freeze](freeze.json), [126 block journals](sessions/),
and [reconstructed analysis](summary.json) contain the underlying evidence. The [verification record](VALIDATION.md) covers both studies and their repository checks.

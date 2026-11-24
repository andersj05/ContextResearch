# When should a coding agent recover evidence or rerun a check?

Codebase model draft 0.5, November 18, 2026.

[Draft 0.6](LATE_REFERENCE_TEST_SCOPE_2026-11-23.md) derives the exact
memory required when the next agent chooses the reference run and the
protected tests after the handoff.

The [two-bit continuation](TWO_BIT_TEST_HANDOFFS_2026-11-24.md) prices
overlapping scopes when two verdicts may change. A [real test replay](../experiments/dependency_memory/results/two_bit_handoff_2026-11-24/REPORT.md)
recovers backend outcomes hidden by a single skipped row.

A coding handoff often says that a behavior was checked. The next engineer
needs to know which invocation ran, against which source and configuration,
and what it returned. We studied a narrow, verifiable version of that decision.
Once those inputs are named, is it cheaper to recover an exact previous
observation, keep only expensive observations, or execute the check again?

**On three held-out repositories, the plain command log was fastest overall.**
All methods produced 648/648 correct answers. The frozen rule that kept
checks taking at least two milliseconds was 3.37% slower than the plain log
and 1.96% faster than rerunning. The rule missed its prospective superiority
criteria. In a separate 72-decision model pilot with smaller handoffs, the
plain log allowed twice as many verified reuses as the selective rule.
An exact-key matcher reproduced every model decision. [C84, C85]

The [mathematical follow-up](PAIRED_RECEIPT_LIMITS_2026-11-18.md) asks how
many failing test identities must survive a bounded handoff when the target
test is still unknown. Its [transfer study](../experiments/dependency_memory/results/paired_receipts_2026-11-18/TRANSFER.md)
includes a sharp two-ID guarantee and an ordinary prefix control across
three archived patch cohorts.

## 1. What information changes a repair decision?

We compared each of 64 saved November 16 candidate patches with the production
paths changed by the corresponding upstream fix. All 64 touched an upstream
path. All 51 passing patches and 10 of the 13 failing ones touched every
upstream-changed production path. Seven of the eight upstream fixes changed
one production file. Path overlap at submission has a ceiling on this cohort.
Time to localize the file, useful supporting context and comprehension can
still vary. This is a retrospective check across eight issues. [C86]

One Cachetools episode supplies a concrete distinction. A proposed descriptor
repair passed an autospec check on an existing instance. The next command
constructed the mock from the class with the instance option enabled and
raised a TypeError. The class-based check passed after further edits. The same
file contained both behaviors. A record of the exact invocation preserves
which claim the run supports. A status message saying “autospec passed”
leaves that question open. An executable counterexample to a required
behavior can justify continuing a repair. A successful invocation supplies
positive evidence for that invocation and environment.

Two requirements already stated in the authored Markdown prompt accounted
for at least one trusted failure on seven of eight attempts. Reading that
prompt as a natural report would give a discovery method information derived
from the accepted behavior. The grading budget is concentrated too. A free
perfect filter of all 13 failing submissions could have avoided at most
509.103 of 825.435 recorded trusted-grading seconds. Eight attempts on the
same Markdown issue account for 494.026 of those seconds. The remaining
56 submissions leave 15.076 seconds of such opportunity combined. Earlier
feedback might change subsequent edits, a different outcome. The
[derived per-patch evidence](../experiments/dependency_memory/results/handoff_reuse_2026-11-18/prior-repairs.json)
and [extraction program](../experiments/dependency_memory/handoff_reuse/prior_audit.py)
preserve the scope of this calculation. [C86]

## 2. An exact reference price, and the effect of ordinary reads

Suppose the task gives the investigator an all-required list of binary
payloads. To force every item to matter, the answer can be their complete tuple
or their parity with every assignment admissible. The public identifiers give
no payload information. Opening a cheap channel costs \(b\). Probing item \(i\)
costs \(c_i>0\) and returns its exact value or an explicit erasure. Its
availability is drawn once, independently across items and independently of
payloads, with probability \(p_i\). A reliable alternative returns every
payload at incremental price \(F>0\) after any history. These are prices in
one synthetic unit. An ideal investigator retains the transcript and must be
correct on every admissible input.

**Proposition 9 from draft 0.4.** For \(P=\prod_i p_i\) and
\(G(\pi)=\sum_j c_{\pi_j}\prod_{\ell<j}p_{\pi_\ell}\), the minimum
worst-payload expected cost is
\[
\min\{F,\ b+G(\pi_*)+(1-P)F\}.
\]
The order \(\pi_*\) sorts \(c_i/(1-p_i)\) in ascending order, placing
always-available items last. Probing wins exactly when \(b+G(\pi_*)<PF\).
This order and its adjacent-exchange proof come from classical series-system
testing [@catay2008sequential]. The flat recovery price gives the bypass
comparison. An unobserved bit leaves two possible answers, and an erasure makes
recovery inevitable. The [preserved proof and finite checks](CODEBASE_MODEL_DRAFT_0_4_2026-11-14.md)
cover randomized and history-dependent policies under this contract. [C83]

The operation menu has a larger effect than the apparent saving in the
worked example. With success probabilities \(0.9,0.5,0.8\), probe prices
\(1,2,1\) and setup \(0.5\), the cheapest whole-certificate order is B, C, A.

| Available action or strategy | Expected synthetic cost |
|---|---:|
| Direct bulk recovery | 12.00 |
| Ordered probing with bulk recovery on the first miss | 11.08 |
| Three individual exact reads at price 3 each | 9.00 |
| Best mixture of cheap probes and individual reads | 6.40 |

For individual reads, decide for each item between \(r_i\) and
\(c_i+(1-p_i)r_i\), charging setup if the interface is opened. In this
example the three direct reads also dominate bulk recovery priced at 12
at every remaining subset. A practical comparator must include a targeted
rerun when the team can actually make one. [C83]

## 3. Predict the value of a check before obtaining its answer

For a **fixed** order under correlated availability, define \(q_0=1\) and
\(q_j=\Pr(E_{\pi_1}=\cdots=E_{\pi_j}=1)\). With the same exact erasures and
flat recovery price, expected cost is
\[
 b+\sum_{j=1}^n c_{\pi_j}q_{j-1}+(1-q_n)F .
\]
The investigator pays for probe \(j\) precisely on the successful prefix of
length \(j-1\). This counting argument uses no product assumption. Every
\(q_j\) for the executed order can be estimated from complete attempts,
including attempts stopped at the first miss. A different order needs its
own data or an observation design that reveals the necessary joint events.
The classical sorted order has its original independence assumptions. [C84]

For task \(t\), let \(D_t\) be the cost of direct execution, \(A_t\) the
cost of attempting and validating reuse, and \(R_t\) the incremental cost
of completing the answer after an abstention. At equal verified outcomes,
the paired saving from trying reuse is
\[
D_t-A_t-\mathbf{1}_{\mathrm{abstain}}R_t .
\]
Successful partial work can reduce \(R_t\), and a failed lookup can add work.
Hits on tasks already cheap to execute have little value. Record an incorrect
claim of verification as an error. A silent wrong answer violates the
exact-reuse promise regardless of its latency. Charge the recording cost at
the sender even on a receipt never requested. These accounting identities
price a specified policy. Fixing its input before observing held-out answers
makes its performance a falsifiable prediction.

## 4. Held-out local handoffs

The unit was a handoff within an upstream repository. We bound two public
source releases each of more-itertools, toolz and sortedcontainers. The
receiver had to return a bounded observation for a named deterministic public
API invocation, including expected application exceptions. The cheap channel
held prior command-and-result records bound to arguments, source, runtime and
configuration. Missing or stale evidence triggered an actual local rerun.
A separate process executed every gold request with the same command
implementation. This measures agreement with a fresh execution. A shared
error in the command definition could pass both sides. A changed-source control
retained the displayed version while altering the source bytes. [C84]

We froze the rule, seven workloads, six order-balanced timing blocks per
repository/workload, metric and decision at commit **3fe14fa7**. We bound the
implementations, input hashes and schedule at **d065b84f**, before executing
the held-out workload. Each receiver ran in a fresh interpreter. At the sender
the candidate used its observed warm execution time to retain only checks
taking at least two milliseconds. The plain log retained every result, indexed
by exact command, and used the same validation and bypass shortcuts. All
strategies could run the requested command directly. [C84]

| Primary elapsed seconds | Direct | Plain log | Frozen rule |
|---|---:|---:|---:|
| more-itertools | 18.021 | **15.359** | 16.868 |
| toolz | **20.644** | 22.300 | 21.452 |
| sortedcontainers | 17.146 | **15.275** | 16.396 |
| All three | 55.811 | **52.934** | 54.715 |
| Verified reuses out of 648 requests | 0 | 270 | 108 |

The rule wrote 72,180 serialized bytes against the log's 91,542, then made
162 additional reruns. On exact repeats of short commands the plain log
served all 54 requests from memory in 5.156 seconds. The selective rule
reran every one and took 7.579 seconds. Warm execution time at capture
does not include a future receiver's import cost. Several hits can also share
one source validation. On toolz, rerunning directly won overall. For this
interface the plain keyed log is the measured reuse baseline. Direct
execution remains worth measuring on each new workload. The rule beat both comparators in zero
repositories. Its target was at least 10% against each overall and faster
than both in at least two. [C84]

The [protocol](../experiments/dependency_memory/handoff_reuse/PROTOCOL.md)
and [results](../experiments/dependency_memory/results/handoff_reuse_2026-11-18/REPORT.md)
document cold receiver startup, warm sender timings, storage bytes, common
capture, separate evaluation costs and all misses. Adding the shared 56.202
sender seconds per arm gives 109.135 seconds for the log, 110.917 for the rule
and 112.013 for direct execution. As a descriptive check on workload mix,
restrict the same receipts to partial overlap or a change of arguments,
release or configuration. Direct execution then took 32.738 seconds, the
rule 34.584 and the plain log 37.511. A team whose handoffs seldom request
exact repeats could reach a different choice. The seven handoff regimes
and their frequencies were authored. The experiment measures executed library
behavior, scoped exactness and latency on one installation. Issue frequency,
task-level semantic completeness, native compaction and a production saving
remain open.

## 5. Model decisions after a bounded handoff

A separate [online protocol](../experiments/dependency_memory/handoff_reuse/ONLINE_PROTOCOL.md)
froze 72 one-turn identities before generation at **9629c4bb**. The harness
coded prior observations as equal-length rows of snapshot, configuration,
command and result token. It reduced a notebook to four rows, then two.
The encoder received the requested key either before the first cut or after the second.
Both arms could pin a known exact target among their eligible rows. Each
model received the final notebook and key in a fresh ephemeral native
gpt-5.6-luna thread. It could copy a supported token or request a real rerun.
The comparison has 18 matched scenarios across the three repositories. [C85]

| Verified reuses out of 18 | Early cue | Late cue |
|---|---:|---:|
| Plain log | 12 | 6 |
| Two-millisecond rule | 6 | 3 |

All 72 final answers were correct. Every one of the 45 requested reruns
executed, and the model's 27 reuses matched exact records. An exact-key
matcher using the same notebook would have taken the same action 72 times.
The policy determined which evidence survived. The model added no observed
decision advantage over that matcher. The plain log also used fewer total
reported tokens (93,564 against 93,658) and slightly less summed episode time
(144.486 against 146.323 seconds). These timings include setup and actual
recoveries. Up to two episodes overlapped. [C85]

There was no new observation between the two cuts, and both used the same
priority order. In every case one direct cut to two rows gives the same final
notebook. The observed timing effect concerns when the encoder learned the
requested key. This design cannot isolate an additional loss from successive
compression. The [report, usage and receipts](../experiments/dependency_memory/results/handoff_model_2026-11-18/REPORT.md)
also distinguish model decisions, deterministic retention and execution costs.

## 6. From named commands to an ordinary issue

The supplied checklist is an experimental input. Here its discovery cost
was zero by design. A team receiving a symptom must identify the relevant
invocation, its expected behavior and the conditions under which an apparent
counterexample is valid. SWT-Bench already evaluates issue-derived regression
tests and their use in filtering proposed fixes [@mundler2024swtbench]. Earlier
local [witness checks](../experiments/dependency_memory/results/repair_witness_development_2026-11-07/README.md)
also found an incomplete repair with a valid before/after witness.

The next comparison should start from an original pre-fix issue and checkout.
Keep the accepted patch and its later tests with the evaluator. Freeze issue
selection before seeing which attempts yield a runnable reproducer. Within
each issue, give one repair agent the ordinary issue, a plain command log and
targeted reruns. Give a matched agent the same facilities plus a concrete
candidate check derived by a separate reader from that same public information.
Charge that reader's discovery time and calls, including failures to find a
check. Keep a third, supplied-checklist condition as a diagnostic for how
much the discovery step costs.

The primary outcome should be whether the final patch passes an independent
behavioral grade within the same total work allowance. Record false rejections
of working patches, missed failures and time to the first counterexample that
changes the next edit. Compare differences within issues and report how much
any one issue contributes. A result that disappears when a single slow issue
is removed would change the practical conclusion.

A separate compression experiment needs an intermediate event that can change
what is worth retaining. For example, disclose the relevant module only after
the four-row cut, add a fresh check, then reveal the required invocation at the
two-row cut. Match final capacity, observations, cue timing and decoder access
against an encoder that retained the full prefix until the last cut. Verify
before launch that the two histories can produce different final records on
some feasible inputs. That comparison would put successive forgetting itself
at risk of falsification.

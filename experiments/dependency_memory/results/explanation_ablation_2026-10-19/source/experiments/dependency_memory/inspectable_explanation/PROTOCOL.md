# Failed-answer versus failed-explanation retention — October 19, 2026

The user requests continued testing and explicitly selects GPT-5.6 Luna low
through the existing subscription. This new allocation follows the October 16
multiset-error observation. It does not reopen any closed allocation. The
family choice is informed by prior outcomes and is disclosed development work.

## Fixed tasks, phases and treatment

Freeze 240 fresh nonconsecutive-subset modular-counting tasks with seed
2026101901, 80 per authored level. For levels 1/2/3, k is 4/5/6, n is uniform
on 10..16 / 15..21 / 20..26, modulus on 5..9 / 7..11 / 9..13, and residue
uniform on 0..modulus-1. Reject prior inspectable model prompts and new exact
parameter duplicates without examining any model outcome. All exclusion
manifest hashes are frozen. Independently verify every answer before dispatch.
The ranges extend the earlier authored ranges; levels are not an ability scale.

Reserve 60 discovery tasks (20 per level) and 180 confirmation tasks (60 per
level) before any model call. All task bytes and phase membership freeze at
once. Discovery finishes before confirmation; confirmation runs automatically
without changing tasks, prompts, hypotheses, allocation or analysis. There is
no outcome-dependent stopping, replacement, extra sampling or recursive resume.
The confirmation sample is prospectively reserved within an authored template;
it is not an external benchmark or evidence of broad task generalization.

Generate one initial answer per task. Only a schema-valid wrong initial is
eligible. Every eligible initial gets four fresh one-shot corrections:

- keep: original answer and original explanation;
- answer_only: original answer, null explanation;
- explanation_only: null answer, original explanation;
- remove: both fields null.

All four requests have the same JSON structure, complete task, instructions
and identical binary rejection feedback. Only the two failed-attempt fields
change. String contents are preserved exactly; field objects are serialized
canonically. Explanation-only can retain a numeric answer mentioned inside
the explanation, so it does not guarantee the absence of the answer's value.
The treatment isolates visible field inclusion, not internal semantic channels.
Initial successes and invalids remain in the fixed cohort without corrections.

Within each phase/level, randomize cyclic Latin-square orders in blocks of four.
Every arm occupies every ordinal position equally often before eligibility.
Shuffle task order within each phase. Eligibility can unbalance realized order.
Repairs on a task occur sequentially; no correction or other-task response is
ever supplied to another request. Phase labels and indices are not actor input.

## Provider, access and accounting

Use exactly gpt-5.6-luna, low effort, existing ChatGPT subscription, no fallback
or API billing. Fresh matching preflight and all six unauthenticated loopback
probes must pass. Reuse the pinned existing client. Each call uses a fresh
ephemeral process/thread and empty scratch directory. Tools, memories, project
instructions, plugins, apps, MCP providers and environment injection are
disabled and inspected. Preserve executable, configuration, global instruction
and transitive local source hashes; audit serialized instructions and input.
The inherited inert helper declarations and inaccessible server internals are
disclosed. No prior opaque reasoning or session history is supplied.

Allow at most 1,200 durable admissions (240 initial + 960 conditional repairs),
eight simultaneous isolated requests, and 180 seconds collection timeout per
request. No request/stream retry. A single completed answer is the budget;
the inherited guard is not a verified hard output-token cap. Record input,
cached-input, output and reasoning counters, latency and all dispositions.
Cached input and reasoning are subsets. Provider weight revision, sampling
seed, actual subscription debit, unknown-call usage and dollars are unavailable.

The single coordinator durably records admission before dispatch and saves a
receipt before its completion event. Never repeat an admitted identity. A
started allocation cannot restart. Account/read -32603 with empty observation
is preserved as unknown and stops only that identity; corrections of a missing
initial are unsent. An unknown repair does not prevent other unsent arms.
The tenth such error stops new admissions. Every other protocol, quota/auth,
source-integrity or isolation failure immediately stops new admissions. Drain
already admitted calls. No continuation is authorized by this protocol.

## Prespecified analysis and meaningful-result rule

Report discovery and confirmation separately; do not pool their p-values or
use discovery outcomes to redefine confirmation. Each original task contributes
at most one response to each condition. Primary contrast is confirmation
**answer_only minus keep**, testing removal of the explanation conditional on
retaining the wrong answer. Secondary contrasts are remove minus keep,
explanation_only minus remove, and answer_only minus remove. Report all four.

For each contrast report paired cells, per-arm received denominators, complete
pairs, discordance, effect in percentage points, and exact two-sided conditional
binomial discordance p. Use Holm correction over all four confirmation contrasts.
For missing repair outcomes, compute the maximum exact p across all assignments
of missing binary scores and apply Holm to these conservative p-values; report
fixed-cohort effect completion bounds, not confidence intervals. Unknown initial
outcomes have unknown eligibility and are reported separately. No response is
not a wrong response. Invalid received responses count as unsuccessful.

A candidate confirmed effect requires at least 40 complete eligible confirmation
pairs, an absolute complete-pair difference of at least 15 percentage points,
Holm-adjusted conservative p <= .05, completion bounds excluding zero, and the
same nonzero direction in discovery. Without all these conditions report that
the prospective criterion failed, including any suggestive contrasts. Related
parameter variants share one authored template; exact-test independence and
provider sampling assumptions limit inference. Neither passing nor failing
establishes native-compaction gains, a private-reasoning mechanism, equivalence,
or novelty. A null finding closes this allocation rather than extending it.

Also report per-level and assigned-order diagnostics, repeated wrong numeric
answers, observed item types, all exclusions, usage and wall/summed call time.
Visible justifications are model outputs, not private reasoning. Any inspection
of particular explanations after outcomes is explicitly post hoc. Independently
regrade every response using a prompt-derived compressed-coordinate enumeration
and parser, check every actual input against the frozen treatment, reconcile
receipts/admissions and verify order/concurrency. Export every task and response,
including errors, alongside the separate prior results.

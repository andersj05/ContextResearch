# Larger paired mathematics batch — October 16, 2026

This user-requested expansion follows inspection of the 24-task math pilot.
It is a new exploratory development cohort, not a held-out confirmation.
Prior results are not pooled. Freeze all 120 problems and this protocol before
any live request: four families, three authored levels, ten per cell; generator
seed 2026101603. Parameter ranges are in tasks.py. Reject exact pilot prompts,
new prompt duplicates and necklace color-relabel duplicates. No model outcome
selects a problem. Randomize task order; assign exactly five keep-first and five
remove-first tasks per cell before observing eligibility. Conditional arm-order
balance among eventual failures is not guaranteed. No adaptive expansion,
replacement, repeated sampling, outcome-dependent stop or difficulty tuning.

## Treatment and information access

Keep gpt-5.6-luna, low reasoning, through the existing ChatGPT subscription.
Fresh client preflight must confirm this exact catalog model and effort and
pass all six loopback probes. No fallback or API billing. The provider's
immutable weight revision and sampling seed are unavailable.

Use the pilot's five-line task language, strict answer/explanation JSON,
exact graders, binary rejection feedback, and short explanations. Only a
schema-valid wrong initial answer is eligible. Each eligible initial produces
one keep correction and one remove correction in the frozen order. Both have
the entire identical task and feedback; keep receives the exact failed answer
AND explanation, remove receives null in that field. Other arm outputs,
checker answers and intermediate grader calculations are withheld. Thus the
treatment includes retaining/removing the explanation, not just a number.
Correct and invalid initials get no corrections. Grade final answers only.

Each request uses a fresh ephemeral process/thread and empty workspace. The
unchanged subscription adapter pins executable/global instructions/configuration,
disables environment injection, project instructions, memories, plugins, apps
and MCP servers, checks instruction sources and empty MCP inventory, audits
the serialized body and rejects observable tool items. Inert helper declarations
remain in the pinned client; server internals are unobserved. No prior hidden
reasoning or history is supplied. Explanations are visible self-reports, not
private reasoning. The one-response guard is not a hard output-token cap.

## Allocation and interruption policy

At most 360 durable admissions: 120 initials and two corrections per eligible
failure. Four simultaneous isolated requests, at most one outstanding request
per task; 180-second collection timeout. Coordinator alone writes admissions,
receipts and completion hashes; save receipt atomically before its completion.
Never retry an admitted identity, even if a request failed before generation.
The allocation cannot be restarted. No resume is implemented or authorized by
this protocol. An interrupted process leaves unsent work visibly missing.

Prospective exception: an account/read JSON-RPC -32603 with empty observation
is an unknown outcome for that identity, not an automatic global halt. Preserve
it; do not retry it. Unknown initial: skip that task's corrections. Unknown
correction: attempt the other correction if still unsent. Independent tasks may
continue. Every new request still performs the adapter's fresh account, quota,
configuration and instruction checks. On the tenth such error, stop new
admissions. All other transport, quota/auth, integrity or isolation errors stop
new admissions immediately. Already admitted requests are drained and saved.
Use completed-with-gaps for an exhausted allocation containing unknowns.
This policy is frozen before outcomes and differs from the pilot's global stop.

## Prespecified analysis

Primary descriptive contrast: remove minus keep correction accuracy among
complete eligible pairs. Report the complete denominator and all four paired
cells (keep only, remove only, both correct, both wrong). Report per-arm
received denominators, invalids and missingness; give worst/best completion
bounds over ALL eligible failures. Unknown initial outcomes cannot be used
to determine eligibility and stay explicitly outside this conditional contrast.

Report the exact two-sided conditional binomial discordance test:
min(1, 2 * sum(C(d,j), j=0..min(keep-only,remove-only)) / 2^d), where d is
the number of discordant complete pairs. With no discordance p=1; with no
complete pairs the contrast and p are unavailable. This is exploratory: the
test assumes independent pairs and these authored tasks share templates.
No confirmatory significance claim, population effect or equivalence claim
follows. Do not interpret a large p-value as proving that deletion has no effect.
Missing-outcome bounds are not confidence intervals. No retrospective power
claim; 120 initial tasks need not yield enough discordant repairs to resolve
small differences. Preserve saturation if observed.

Secondary diagnostics: initial accuracy by family/level, repair paired cells
by family/level and assigned arm order, and repetition of the original wrong
answer among received corrections. Family and level breakdowns are descriptive;
do not select a favorable subgroup or combine this batch with the pilot.

Record known input/cached/output/reasoning tokens and summed call time; cached
input and reasoning are subsets, not additional totals. Subscription debit and
unknown-call usage are unavailable. Audit all 120 oracle answers independently
from actor-visible prompts before dispatch and all received grades afterward.
Store frozen source and manifest hashes, exact inputs, outputs, safe metadata
and analysis. Dashboard is read-only saved replay and distinguishes pending,
unknown and unsent work. Synthetic tests never count as model evidence.

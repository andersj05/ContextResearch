# Inspectable GPT-5.6 Luna low pilot — October 16, 2026

The fixed pilot completed **24 tasks and 30 received, metered calls**, with
no missing replies, invalid responses or retries. Initial accuracy was
**21/24 (87.5%)**. Three valid wrong answers qualified for one correction in
each condition: **keep 3/3, remove 2/3**. There was one keep-only success and
two pairs where both succeeded. This is a small development observation,
not evidence of a general retention advantage.

| Family | Initial correct | Eligible mistakes | Keep correct | Remove correct |
|---|---:|---:|---:|---:|
| Ledger | 6/8 | 2 | 2/2 | 2/2 |
| Five-job scheduling | 7/8 | 1 | 1/1 | 0/1 |
| Three-package versions | 8/8 | 0 | Unassessable | Unassessable |
| Total | 21/24 | 3 | 3/3 | 2/3 |

## A compact example to replay

On `schedule-01`, the initial answer chose `A,E` for value 24. Job B fits
between them at touching endpoints, so `A,B,E` is worth 26. Keeping the
failed answer produced `A,B,E`; removing it repeated `A,E`. Both conditions
received the same full task and identical binary failure feedback. Only the
initial answer and its short explanation were present or absent.

The two ledger errors were also easy to inspect: `ledger-01` returned 96
instead of 171; `ledger-04` returned 169 instead of 231. Their explanations
mentioned the void rules but their final numbers did not apply the canceled
debit's reversal. That is a description of the visible answer and explanation,
not a claim about private reasoning. Both correction conditions fixed them.
Repeated wrong answers were keep 0/3 and remove 1/3.

## Allocation and scope

The user explicitly selected **GPT-5.6 Luna, low reasoning**, through the
existing subscription. The [manifest](manifest.json) freezes the same 24
short tasks as the earlier GPT-5.5 attempt, with Python seed 20261016 and a
72-admission ceiling. The [frozen protocol](source/experiments/dependency_memory/inspectable_repair/PROTOCOL_LUNA56.md)
and transitive source snapshot were saved before any live answer.

All 30 calls requested and reported session model `gpt-5.6-luna` with low
effort. Every call used a fresh ephemeral process/thread, empty scratch
workspace and disabled/empty MCP inventory. Tools and hidden evaluator answers
were not provided as usable channels. The declared client helpers and
inaccessible server internals remain limitations. Complete answers and usage
were received before the inherited one-response guard's expected
`sessionBudgetExceeded` termination; this is not an unknown model reply.

The earlier [GPT-5.5 allocation](../inspectable_gpt55_2026-10-16/README.md)
remains one unknown admission, with no usable model answer. It was not retried
or pooled with this run. No API credential or separate API billing was used.
Relative to previous Luna 6 medium studies, both the tasks and model/effort
condition differ; this pilot cannot isolate a model-family effect.

With only three related authored failures, the observed repair difference
is descriptive. The fixed-cohort remove-minus-keep difference is -33.33
percentage points; no missingness makes its completion bounds coincide, but
that does not remove sampling or generalization uncertainty. Initial accuracy
is still high. Do not expand the cohort after inspecting its outcomes to
manufacture failures or claim a benchmark advantage.

## Accounting and verification

Recorded usage: **80,270 input tokens**, including **17,920 cached**, and
**3,565 output tokens**, including **1,851 reasoning tokens**. Subsets are
not added again. Summed call time was 132.15 seconds; allocation wall time
was 134.90 seconds. Actual subscription debit and provider weight revision
are unavailable. No conversion to API dollars is made.

[Receipt verification](verification.json) checks all 30 admissions, source
hashes, exact requests and stored grades. A separate [prompt-derived audit](independent_audit.json)
uses its [retained source](independent_audit_source.py), parses the actual task text,
and uses canceled transaction sets, interval
dynamic programming and forbidden version assignments. All 24 expected
answers and all 30 received grades agree; paired requests differ only in the
failed-attempt field. The audit makes zero model calls and binds its source hash.

[All 22 focused tests](offline_validation.json) passed after the model change.
Before that change, the [full repository suite](../inspectable_fixture_2026-10-16/offline_validation.json)
covered 1,073 test IDs: 1,059 passes and fourteen optional skips, with unloaded
legacy imports rechecked under the correct import path. The new model-binding
test adds one ID. The [full scientific validator](../inspectable_fixture_2026-10-16/scientific_validation.json)
passed all 259 check categories. Six unauthenticated actual-client transport
probes passed before this pilot. [Browser checks](browser_validation.json) cover
search, replay, comparisons, exact input inspection, export, historical reports
and the narrow layout, with no observed console errors.

Open the [local dashboard instructions](../../inspectable_repair/README.md)
to replay these saved answers. Replay makes no model calls. Historical studies
have searchable report views; full step replay supports the inspectable format.

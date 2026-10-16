# Inspectable repair pilot — October 16, 2026

Development experiment requested by the user on October 16. Freeze a new bundle
before its first model call. This does not reopen or change v5–v11 evidence.

## Question and fixed cohort

Does retaining a wrong visible answer help or hurt a single correction on a
small problem whose complete specification remains available? The aim is human
inspection and calibration, not a confirmatory advantage claim.

Generate 24 authored tasks using Python Random seed 20261016: eight ledgers
with repeated voids, eight five-job schedules and eight three-package version
selections. Every task fits in a short text panel. Expected answers come from
exact arithmetic or exhaustive finite enumeration. Independent test formulations
check the graders. No model-written code is executed. These are related authored
tasks, not independent real workflows.

Ask for one answer and a brief explanation. The explanation is a model-produced
justification, not access to private reasoning. A schema-valid wrong initial
answer qualifies for two fresh, isolated continuations: keep that complete
answer, or remove it. Both receive the identical complete task and binary
failure feedback. No correct answer, oracle receipt, hidden grade or other arm
is supplied. Allow exactly one correction per arm. Alternate arm order by task
index. No lesson writer, extra retries, task replacement or outcome-driven
extension. Initial successes and invalid responses stay in the cohort.

## Model and allocation

Request exactly `gpt-5.5`, medium reasoning, through the existing signed-in
Codex subscription; disable fallback. Its absence from the October 16 model
catalog is recorded. An explicit session start accepts the requested name;
only a received live response can establish actual availability. If rejected,
stop and preserve the attempt. Never substitute another model silently.
Provider weight revision and sampling seed are unavailable, not pinned.

At most 72 admitted generation requests (24 initial plus 48 conditional
corrections), one worker, no automatic request or stream retry. Client timeout
is 180 seconds per generation. Admission is durable before a generating RPC.
Unknown responses remain unknown and are never retried. A transport failure
stops this small development allocation, leaves unsent work marked not run,
and requires a separately documented continuation before more work.

Record input, cached-input, output and reasoning token counters, elapsed time,
requested model, returned model metadata, client/version hashes and all call
dispositions. Cached input and reasoning are subsets, not extra tokens.
No API key, purchase or API-dollar conversion. Actual subscription debit is
unavailable. The inherited one-response client guard is audited on loopback;
its weighted budget is not a verified per-response output-token limit.

## Information access and provenance

Every request uses a fresh ephemeral app-server thread and process in an empty
scratch directory. Disable tools, apps, memories, plugins, MCP providers,
project instructions and environment injection through the inherited explicit
configuration. Check the runtime MCP inventory, instruction-source list and
model/provider before generation. Pin the client, global instructions and
transitive local Python source dependencies. Audit actual serialization and
no-retry behavior against unauthenticated loopback before any live request.

The GPT-5.5 client serializes a separately pinned legacy tool list (`exec`,
`wait`, `request_user_input`), rather than Luna's embedded namespace registry.
Empty disabled MCP inventory and rejection of observable tool items constrain
tool access. Inherited client helpers may not all be observable in the event
stream; the one-response guard prevents a tool result from entering another generation.
Server internals are inaccessible. No claim of private-reasoning rollback,
native compaction, or absolute absence of client-internal activity is made.

Freeze exact task bytes, protocol, source hashes, model settings and cap in a
manifest. Save sanitized actor requests, model replies, grader receipts and
an append-only admission/completion journal. These controlled records are the
evidence, not uncontrolled session logs. Replaying means reading and independently
regrading existing records; it never dispatches a model call.

## Outcomes and missingness

Primary diagnostic: correct on the single correction among eligible initial
failures, separately for keep and remove. Report paired wins/losses/ties,
unknowns, not-run arms and exact fixed-cohort missing-outcome bounds. Also
report initial correctness, invalid answers, repeated wrong answers, token
usage and latency. Zero eligible failures means unassessable, not a tie or
equivalence. This small pilot cannot establish population effects.

Fixtures that deliberately answer incorrectly are explicitly labeled synthetic
and never pooled with model observations. Dashboard replay renders visible
outputs and exact requests; the separate evaluator tab contains answers withheld
from the model. Historic studies retain their own endpoints and limitations.

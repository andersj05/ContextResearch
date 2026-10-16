# Math and abstract reasoning ladder — October 16, 2026

This is a new, user-requested development benchmark following the simple
pilot's observed 21/24 initial accuracy. The user asks for harder math and
abstract reasoning with text outputs and no model tool use. Earlier evidence
is preserved. Tasks changed after inspecting that earlier pilot; this is
disclosed development calibration, not a held-out or causal difficulty study.

## Fixed allocation and purpose

Freeze math-v1: 24 tasks, four families, three authored difficulty levels
(Core, Stretch, Challenge), two variants per family and level. Python Random
seed 2026101602 controls only task construction. Ordering is level, variant,
then paths, subsets, probability, necklaces. Levels increase sizes or
constraints; monotonic model difficulty is a hypothesis, not a guarantee.
No tasks or levels are dropped or replaced after viewing a model answer.
Do not expand this allocation in response to accuracy. Preserve saturation
if it occurs; any subsequent version needs a new disclosed protocol.

Families and exact checks:

- Lattice paths: count monotone paths with forbidden vertices and an exact
  number of direction changes. Dynamic programming is checked independently
  by enumerating step-position combinations from the actual task text.
- Modular counting: count fixed-size subsets with no consecutive elements
  and a specified sum residue. A remainder dynamic program is checked by
  direct subset enumeration.
- Conditional probability: sample distinct physical balls without replacement,
  condition on a value threshold and blue-count parity, then ask for an exact
  red count. Hypergeometric weights are checked by labeled-ball enumeration.
- Rotational colorings: fixed color counts, circular adjacency restrictions,
  rotation equivalence, and distinct reflections unless rotationally equal.
  Canonical rotation representatives are checked using Burnside fixed counts.

Problems have five lines and require no tools, browsing, filesystem access,
code writing, or environment actions. Return a JSON answer string and a short
explanation of at most three sentences. Counts are nonnegative integers;
probabilities use p/q, with equivalent fractions accepted and canonicalized.
The final answer alone determines correctness; explanations are visible model
justifications, not private reasoning. Formatting errors remain separate.

## Model, access, and budget

Keep the user's selected gpt-5.6-luna at low reasoning through the existing
Codex subscription, without fallback, API credentials, or separate billing.
Fresh preflight must confirm catalog support and pass six unauthenticated
actual-client loopback probes. Pin executable, global instructions, settings,
protocol and all imported local experiment sources before live generation.
Provider weight revision and sampling seed are unavailable.

At most 72 admissions: 24 initial requests plus at most two corrections for
each schema-valid wrong answer. One worker; 180-second transport timeout;
durable admission before generating RPC; no automatic retries. Unknown replies
stop this allocation and remain unknown. Unsent tasks stay visible. There is
no hard provider output-token guarantee: the inherited weighted one-response
guard is audited but is not a verified output-token limit.

Each request uses a fresh ephemeral process/thread and empty scratch workspace.
Disable environment injection, project instructions, memories, plugins, apps
and MCP servers. Verify instruction sources and empty MCP inventory. The pinned
client still declares inert functions helpers, documented in the prior Luna
protocol; observable tool items are rejected and the one-response guard
prevents another generation with tool output. The actual serialized input is
audited: no earlier messages, opaque reasoning, hidden answers, evaluator
receipts, source files, or other arm are supplied. Server internals remain
inaccessible; no claim of absolute absence of client-internal activity is made.

For eligible wrong answers, send the identical full task and binary rejection
feedback to two isolated continuations. Keep includes the exact failed answer
and explanation; remove replaces only that field with null. Alternate arm
order by task index. One correction per arm; no lesson writer or further tries.
Initial correct and invalid answers remain in the cohort without corrections.

## Outcomes and reporting

The primary calibration diagnostic is initial accuracy overall and by family
and level. The design target is 40–80% overall; this is a development target,
not a stopping rule or a promised outcome. Report every one of the 24 tasks.
No difficulty cell is selected for an inference on these same data.

Secondary descriptive outcomes are conditional correction accuracy, paired
wins/losses/ties, repeated wrong answers, invalids, unknowns, unsent work and
fixed-cohort missing-outcome bounds. The eligible failure sample is selected
by initial outcomes and is too small for general advantage claims. No native
compaction or hidden-reasoning rollback is measured.

Save exact requests, replies, grader checks, usage, elapsed time, safe model
metadata and admission/completion hashes. Cached input is a subset of input;
reasoning is a subset of output. Actual subscription debit is unavailable;
do not convert usage to API dollars. Source snapshots and manifest are frozen
before dispatch. Regrade saved evidence and audit prompt-derived answers
independently without model calls. Synthetic test transports are separate
software checks, never model observations. Dashboard replay reads saved text.

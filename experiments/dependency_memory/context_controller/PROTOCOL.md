# Fresh coding task comparison of source reading policies

November 6, 2026. Prospective development protocol. The user authorizes building
a practical batch-versus-narrow controller and testing it with Codex on fresh
coding tasks. Earlier completed allocations remain closed.

## Frozen intervention

Freeze controller.py and the unchanged code_navigation/nav.py before selecting
the fresh tasks. Develop the controller only on authored fixtures. Its candidate
pool contains at most eight static dependencies within two edges, excluding
definitions already inside a requested source range. Need scores use static
branching, graph distance, shared roots and lexical question overlap. They are
uncalibrated heuristics, not learned probabilities or exact semantic values.
The byte-equivalent overhead is 1000. Exhaustively compare feasible subsets
using immediate packet size plus weighted later individual reads. All indexing,
selection and response costs are measured. No auxiliary model calls are used.

Compare three arms: reader (unchanged depth-1, limit-12 context request), batch
(largest fitting subset of the same candidate pool in fixed order), and adaptive
(minimum heuristic cost). All use the same source index and 12000-byte default
response bound. Explicit targets and continuation requests remain available.
Ordinary file reads, search, editing and tests are available to all arms.
No persistent source cache is added; every invocation indexes the current source.

Every arm receives the same tool instructions and is asked to make at least one
reader call after localization and before its first production edit. Further
calls and ordinary fallback reads are discretionary. This is a prescribed-use
mechanism study, not an optional-adoption study. Retain and report noncompliance;
never replace or silently exclude an episode for failing to use the tool.

## Fresh task intake

Target eight historical merged Python bug fixes across at least three repositories
not used in the five-task November 5 pilot. Search cachetools, sqlparse, pathspec
and click first; record candidates and reasons for exclusion. Prefer changes
with executable upstream regressions, modest dependency requirements and some
cross-function behavior. Require a passing public base suite, an augmented
regression failure on the base, and a passing upstream repair on the same
augmented suite before admitting the task. No model trial is used for intake.

Freeze exact base/head commits, archive hashes, reference changes, test selection
and symptom-only task prompts before evaluation. No answer patch, upstream link,
hidden regression or preselected edit location is shown to the coding agent.
Fresh means new to this project's development cohort, not proven absent from
model pretraining. Describe repository overlap and any selected test-root limits.
If eight qualifying tasks cannot be prepared, retain the intake record and
amend this protocol before any evaluation rather than silently shrinking it.

## Model and episode allocation

Use installed native Codex CLI with GPT-5.6 Luna low, matching the prior pilot's
requested model family if it is available. Record the actual executable hash,
client version, catalog entry and documented missing server revision. Account
access is through existing subscription authentication; no new key is created.
Stop for inspection if that model is unavailable. No model substitution after
observing task outcomes.

Eight tasks times three arms yields 24 evaluation admissions, each at most 600
seconds. Use one worker and fresh ephemeral sessions. Shuffle tasks with seed
2026110601 and rotate arm order. No provider sampling seed or verified hard token
cap is assumed. Record all reported usage, cache subsets and wall time; do not
claim actual subscription dollars from those counters. At most two infrastructure
smokes of 180 seconds each are separate from the 24 coding episodes.

Never rerun an admitted episode. Preserve timeouts and missing outcomes. A
transport, isolation, source-hash or accounting failure stops new admissions
for inspection; ordinary unsuccessful repairs do not. A documented fix may
continue only never-admitted identities under the same allocation. No selection
or extension of the cohort based on model performance is allowed.

## Information access and grading

Each actor gets a fresh base-only repository and helper files, with no remote
or upstream history. Disable web, apps, plugins, memories and multi-agent tools;
suppress inherited project instructions. Permit normal within-episode provider
state. Deny reads of the study, evaluator, reference, old results, other actor
workspaces and saved Codex session files. Probe workspace writing and concrete
read-denial canaries before every admission. This verifies specific client
boundaries; it does not establish universal OS isolation or hidden server behavior.

Collect the complete text patch, tool receipts, execution events and usage.
Independently apply production changes only to a pristine base; grade against
trusted original tests plus the frozen upstream regressions. Agent changes to
tests/configuration cannot weaken the grader. Preserve individual JUnit outcomes.
Record any helper/config/telemetry mutation and actual calls. A command mention
without a valid response receipt is not successful tool use.

## Analysis and stopping

Primary quality: passed trusted suites per task and arm, retaining every admission.
Primary efficiency: reported input-plus-output tokens per complete episode, with
cached tokens as a subset, alongside wall seconds. Report raw task-paired values,
totals, medians and correctness disagreements. No efficiency claim that suppresses
failures or unknowns. Uncached-input-plus-output is a secondary usage measure,
not a billing formula. No confirmatory significance claim from eight selected tasks.

Mechanism measures: actual read calls, adaptive narrow/batch choices, returned
bytes, indexing/selection seconds, truncation and subsequent ordinary reads.
Distinguish availability, compliance, tool output savings and whole-episode gains.
The fixed-batch arm tests whether adaptive selection adds value beyond bundling.
Unchanged reader semantics are checked directly. Any comparison of the practical
controller with the known-model finite optimum is illustrative, not a shared
population result. Retain ties, regressions and all unsuccessful cases.

After completion, independently replay saved patches and recompute summaries,
register evidence and limitations, update the research status, and run repository
checks appropriate to scientific code and evidence. Publish a readable findings
document with the actual result, including a null or negative result.

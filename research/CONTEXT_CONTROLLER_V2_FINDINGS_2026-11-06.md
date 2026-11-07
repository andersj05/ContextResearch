# Finer source views with a repair-evidence objective

November 6, 2026 allocation, closed November 7 at 00:12 UTC (November 6 locally).
**Each arm has 13/16 passing saved patches; all 32 patches independently replay
and no practical gain is established.** One original episode
timed out without terminal usage, prompting a locally verified test-runner
correction for never-admitted identities only. This note preserves that
limitation. All 16 quality-arm reads request the shared full-source operation,
bypassing the new selector. The complete-accounting gain gate cannot pass.

## What changed

The [new controller](../experiments/dependency_memory/context_controller_v2/controller.py)
returns exact source at four levels: signature, control/outcome outline, focused
statements and full body. It can include directly used imports and module
bindings, enclosing class headers, callers, callees and existing public tests.
Unreturned gaps are explicit omissions. It never invents a source summary.

The previous controller selected whole definitions. A definition that did not
fit could leave little useful choice. This version represents each view as a
union of line intervals, merges nearby intervals using original source, and
deduplicates overlaps in the serialized response. Up to eight support definitions
are considered, initially allocating four callee, two caller and two public-test
slots. Static resolution and task-word matching remain incomplete.

The minimized objective is:

`actual serialized bytes + estimated later-read bytes + 1800 * omitted evidence`.

The evidence score weights interfaces, branch conditions, exceptions, state
updates, returns, raises and assertions. Task-word overlap increases weights.
An additional term penalizes missing evidence at either endpoint of a related
interface. Partial multiline statements do not satisfy a witness. An 80-state
beam searches the view combinations; it is an approximate bounded search.

This is an engineering proxy for repair quality, not measured repair loss,
calibrated success probabilities, or an information-theoretic optimum. It may
miss crucial semantics or overvalue syntactically prominent but irrelevant
statements. The coefficient 1800 and 350-byte round-trip equivalent were fixed
before task intake. Bytes, model tokens, elapsed time and money remain distinct.
The [model note](../experiments/dependency_memory/context_controller_v2/MODEL.md)
specifies every weight and the complementary-evidence term.

The helper also records file hashes and ranges it returned. Unchanged earlier
ranges may satisfy evidence obligations on a later call; editing a file
invalidates its records. The metadata contains no source bodies. Ordinary file
reads are not tracked, and the record does not prove that the model retained or
used prior output. This is a declared information channel, not irreversible
memory.

The baseline's default is the unchanged depth-one, limit-twelve reader. Both
arms share robust argument placement, a 12,000-byte default, map operations,
full-body overrides and continuations. An explicit `--detail full` request
uses the same depth-zero operation in both arms and bypasses the optimizer.
The full-body request still obeys the byte cap and can be truncated; its name
does not guarantee that an entire definition was returned.
Both retain ordinary search, file reads, editing and tests. The comparison
therefore tests the combined implementation and interface, not the isolated
causal effect of the quality weight.

```mermaid
flowchart LR
    A[Agent source request] --> B{Requested view}
    B -->|Full or continuation| C[Shared bounded read]
    B -->|Automatic, reader arm| D[Current depth-one reader]
    B -->|Automatic, quality arm| E[Choose views using cost and omitted evidence]
    C --> F[Exact source packet]
    D --> F
    E --> F
```

All 32 initial requests took the full-source branch. The automatic quality
branch was exercised only by the separately labeled offline diagnostic.

## Fresh cohort and frozen allocation

The controller, its 16 authored checks and its model/protocol were hashed at
19:44:31 UTC before task search. A separate allocation freeze at 20:44:42 UTC
binds 105 inputs after intake and infrastructure corrections. The final local
controller/harness suite has 28 checks. These are implementation tests, not
independent coding episodes.

Eight historical Python fixes come from four repositories unused in both prior
native coding cohorts. Each original public suite passes, the augmented suite
fails on the base, and the upstream production repair passes the same augmented
suite. All reference repairs change one production file, although some touch
multiple functions or public APIs. Fresh means unused by this project; these
public tasks may occur in pretraining.

| Task | Repository / upstream fix | Behavior |
|---|---|---|
| new1 | [packaging #1436](https://github.com/pypa/packaging/pull/1436) | Mixed Windows separators in lockfile paths |
| new2 | [packaging #1360](https://github.com/pypa/packaging/pull/1360) | Explicit empty platform iterables versus `None` |
| new3 | [packaging #1430](https://github.com/pypa/packaging/pull/1430) | Empty arbitrary-version specifiers |
| new4 | [dateutil #1600](https://github.com/dateutil/dateutil/pull/1600) | Cached recurrence pickle and deepcopy behavior |
| new5 | [dateutil #1583](https://github.com/dateutil/dateutil/pull/1583) | Leap-year day 366 |
| new6 | [loguru #1510](https://github.com/Delgan/loguru/pull/1510) | Exceptions thrown into async generators |
| new7 | [loguru #1484](https://github.com/Delgan/loguru/pull/1484) | Initial weekday file rotation |
| new8 | [itsdangerous #296](https://github.com/pallets/itsdangerous/pull/296) | Out-of-range malformed timestamps |

Exact commits, source archives, test files, symptom-only prompts and candidate
exclusions are retained in the [study directory](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/README.md).
No model screened the tasks. Candidates with private-helper-only regressions or
ambiguous requested behavior were excluded before coding admissions.

The [protocol](../experiments/dependency_memory/context_controller_v2/PROTOCOL.md)
allocates eight tasks, two policies and two fresh repetitions: 32 native coding
episodes, one worker and 600 seconds per episode. Task order is shuffled with
seed 2026110602 for the first repetition and reversed for the second; the
first policy switches within each task. There are eight task clusters, not
sixteen independent tasks per arm. Two infrastructure smokes are accounted
separately. No admitted identity may be rerun or replaced.

Prompts are identical across policies and require an initial helper read after
localization and before production editing. They demonstrate an automatic read,
offer full source explicitly, and leave later helper use discretionary. This
tests prescribed initial use, not voluntary adoption. Workspaces and metadata
can reveal the arm, so the comparison is not blinded. Identical task prompts do
not imply identical complete system contexts or model trajectories.

Primary quality is passing the trusted augmented suite. Primary resource
measures are total reported input plus output and coding wall time, retaining
unsuccessful episodes. Cached input is included once, and reasoning output is
not added again. Uncached input plus output is secondary, not a billing formula.

The preregistered development gate requires complete accounting and integrity,
plus either at least 15% fewer tokens without any task losing a passing repair
and at most 10% extra time, or two additional passing episodes with at most 10%
extra tokens/time and no task dropping from baseline 2/2 to controller 0/2.
Independent audit and patch replay are also required. A numerical threshold
crossing would be a scoped candidate result; effective use of the revised
selector must be examined before attributing it to that selector.

## Access, environment and grading

The requested model is native `gpt-5.6-luna`, low effort, through the installed
Codex 0.167.0-alpha.3.2 executable. Its hash and available model catalog are
saved. Exact server revision, provider sampling seed and subscription debit
are unavailable. No auxiliary model or API key is used. Official noninteractive
documentation was checked on November 6 for JSON events, ephemeral sessions
and existing authentication; it does not establish inaccessible provider state
or billing. See [OpenAI's documentation](https://learn.chatgpt.com/docs/non-interactive-mode).

Actors run fresh ephemeral sessions in base-only source checkouts on Windows
with Python 3.12.4. Network, web, apps, plugins, memory and agent delegation are
disabled; inherited project instructions are suppressed. Evaluator files,
reference repairs, other actor workspaces and saved native sessions are denied.
Each admission has concrete denial, source-origin and actual test-wrapper
checks. These test particular boundaries, not universal OS isolation or hidden
server behavior. Normal within-episode provider state remains available.

Persistent Windows deny ACLs required fresh dependency-only copies inside each
helper folder, excluding any alternate copy of the target project. The older
dateutil snapshot needs pinned timezone data; another snapshot needs generated
version metadata. These are installed identically in actor and evaluator before
patching. Initial setup failures, corrected probes, dependency provenance and
the second smoke's offline reconciliation remain saved in the
[environment note](../experiments/dependency_memory/context_controller_v2/ENVIRONMENT.md).
There was no third model smoke. Git ownership failures cause the unchanged
source index to use its declared filesystem fallback.

The evaluator applies production changes alone to a pristine base, overlays
trusted public and frozen upstream regression tests, and runs the declared
complete tests directory. Actor test/configuration edits cannot weaken this
grade. Stress tests and packaging's opt-in property tests are excluded;
platform/optional skips and expected failures remain recorded. Deterministic
Hypothesis seeds and per-run scratch directories are used. Parametrized case
renumbering in loguru is reconciled only when test bodies and retained parameter
expressions match exactly. No public test is silently dropped.

Coding wall time includes the actor's own tests and tool overhead. Checkout
preparation, access probes and independent grading/replay are outside that
measure. Reader-internal timing includes indexing and selection, not shell,
interpreter or sandbox startup. Runtime overhead and later reasoning are not
fully represented by the controller's byte-equivalent objective.

## Outcomes and verification

All 32 scheduled identities have terminal records. There are 31 known native
completions and one retained timeout. Each arm has **13/16 passing saved
production patches**, with the same task-level pattern:

| Task | Current reader | Revised controller |
|---|---:|---:|
| new1: mixed Windows separators | 2/2 | 2/2 |
| new2: empty platform iterables | 2/2 | 2/2 |
| new3: empty arbitrary versions | 2/2 | 2/2 |
| new4: cached recurrence copying | 1/2 | 1/2 |
| new5: leap-year day 366 | 2/2 | 2/2 |
| new6: async-generator exceptions | 2/2 | 2/2 |
| new7: weekday file rotation | 2/2 | 2/2 |
| new8: malformed future timestamps | 0/2 | 0/2 |

The passing patch retained from the interrupted rotation-reader episode is
included in the frozen patch-quality metric. Counting only native runs that
both completed and produced a passing patch gives reader **12/16** and revised
controller **13/16**. This distinction does not change the primary definition.

| Resource observation | Current reader | Revised controller |
|---|---:|---:|
| Usage records available | 15/16 | 16/16 |
| Observed input-plus-output subtotal | 9,483,157 | 9,340,248 |
| Observed uncached-input-plus-output subtotal | 626,325 | 638,680 |
| Coding wall seconds, including the timeout | 4,593.57 | 4,327.08 |
| Successful helper reads | 17 | 16 |
| Read packet bytes | 197,700 | 211,527 |
| Source text bytes in reads | 90,239 | 111,128 |

**The token figures are observed subtotals, not comparable complete costs.**
The frozen analysis suppresses the full-allocation contrasts and the interrupted
task's ratios when accounting is incomplete, including its known wall time.
Nothing is imputed as zero. The nine-original/23-corrected infrastructure phases
also prevent a clean controller attribution for pooled timing differences. The
[primary report](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/report.json)
retains every outcome and seven complete task-level descriptive contrasts. The
gain gate is ineligible, and the patch scores show no additional passing repair.

### The revised selector was not exercised

Every initial read in both arms requests `--detail full`. All 16 quality-arm
reads therefore use the shared depth-zero operation: zero optimizer states,
zero automatically selected public-test views and zero fine-view selections.
Four reader reads and six quality reads are byte-truncated despite the full
request. The initial questions are nonempty on 28/32 requests, but full mode
bypasses their use by the quality objective.

One reader episode makes a second default-depth-one read. It has 56 earlier
source lines recorded, but the baseline path does not use them for selection.
No file-state invalidation occurs. The new mechanism for using earlier ranges
therefore also lacks live exposure. The source ledger remains a declared access
channel, not evidence of model retention or an irreversible-memory condition.

All 32 initial reads precede the observed production edits. There are no
ordinary `Get-Content`/`Select-String` commands before those reads under the
declared command-string heuristic. Ordinary search and later file reading remain
available. One failed reader command uses an incomplete symbol ID; no argument
position error is observed. Twenty-one actor Git commands fail across 21
episodes. These are observed usability/environment facts, not causal estimates
of a controller effect.

The [literal-request replay](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/choice_replay.json)
reproduces all 32 initial packets exactly, with literal source fidelity. Reader,
quality and cost-only modes return identical source for every one of these
actual requests. A separate
[additional-read check](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/additional_read_check.json)
verifies all 20 source items in the sole later read. Sixty-eight of 69 helper
packet hashes match complete captured output; the exception is one 7,110-byte
map packet with zero source text, whose full packet is absent from the captured
output. The read-source checks cover all 33 successful reads.

### Automatic selection changes the tool output, with no coding outcome

The separately planned
[forced-auto diagnostic](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/AUTO_VIEW_DIAGNOSTIC_PLAN.md)
changes only the requested detail to `auto` on the 32 reconstructed initial
requests. It preserves source, roots, questions, byte budgets, prior helper
state and index metadata. All 32 quality selections use fine views, differ from
both the cost-only and current-reader source, match literal source and stay
within the requested budgets.

| Forced-auto policy | Summed packet bytes | Summed source text bytes |
|---|---:|---:|
| Current reader | 450,489 | 251,662 |
| Quality objective | 354,758 | 199,116 |
| Cost-only objective | 125,023 | 24,651 |

The quality selector makes 182 full, 12 focus, 30 outline and five signature
view selections, with 43 candidates deferred. Selected roles comprise 67
requested definitions, 99 callees, 13 callers and 50 public-test selections.
These counts reuse tasks and source across requests; they are not independent
trials or distinct tests. The 21.25% packet-byte reduction versus the default
reader belongs only to this source-output diagnostic. No actor saw these
outputs, and it establishes no repair, model-token, latency or monetary gain.
The smaller cost-only output is likewise not evidence of equally good repairs.
See the [saved diagnostic](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/auto_view_diagnostic.json).

### Verification state

The independent accounting audit covers all 32 identities and passes its
source/data-integrity checks, including 105 original bindings and the separately
bound runtime correction. Its overall accounting result remains false for the
one disclosed missing usage record and unknown native completion. No helper
mutation, boundary-probe failure, unsupported event item or suspicious shell
write is observed under the declared checks. These concrete observations do
not establish universal isolation or inaccessible provider behavior.

All 32 production patches independently reproduce **794,304 case outcomes**,
including every failure and skip. The [replay audit](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/replay_audit.json)
passes its patch-replay and data-integrity checks while retaining the overall
accounting failure. The two-worker replay takes about 1,521 local seconds and
does not overlap coding. This verification time is outside coding cost. The
[verification record](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/VALIDATION.md)
also records 1,244 passing offline tests and 14 skips across 1,258 IDs, all
259 full scientific validation categories passing, and visual review of
all seven PDF pages. Initial import-path errors and one Windows file-access
error remain alongside the unchanged continuation; no coding episode is rerun.

### Trusted-suite failures and the requested contract

All four timestamp-task patches raise the expected exception but
fail the upstream regression's literal `Malformed` message requirement. The
prompt specifies the exception, payload and date behavior without requiring
that word; existing public tests provide a precedent for it. The separately
planned sensitivity check addresses this narrow discrepancy and cannot replace
the strict primary scores. Its isolated test copy changes only the message
assertion to the requested payload assertion, preserving every other test byte.
The original base still fails and the reference repair passes. All four saved
patches pass all 297 cases under that secondary contract. The
[sensitivity report](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/message_sensitivity/report.json)
preserves hashes and both sets of outcomes. This is a post hoc contract check,
not a new primary score or a proof of correctness beyond those tests.

Both second-repetition recurrence-copy patches have 28 failures each, all at
the upstream smoke test's assertion that the restored private cache is empty.
Their implementations retain cached values. The prompt requires correct
copying, recurrence behavior and independence, but does not explicitly require
discarding cached values. The smoke test also checks related private reset
state. Its remaining assertions are not executed in those failing cases;
2,165 other passing cases per patch do not prove complete functional correctness.
Both strict results remain failures, with no alternative regrade planned for
this task. These observations cannot be attributed to the unexercised quality
weight.

These are limits of interpreting upstream-suite agreement as the user's repair
quality. A future task contract should make required internal-state policies and
message requirements explicit, or grade the intended public behavior directly,
before candidate repairs are observed. The present allocation is not rescored.

### Disclosed correction after nine admissions

The original test wrapper invoked pytest at module import. Windows spawned
workers reentered that wrapper, recursively starting pytest. Earlier full-suite
commands in both `new6` episodes failed at the multiprocessing module;
`new7--r1--reader` reached the 600-second coding limit without a completed turn
or token-usage counter. Its saved production patch passes the trusted suite,
but that is distinct from a completed coding run.

An independent spawned-worker fixture fails with the original wrapper and
passes when only the pytest entry point receives a main guard. The corrected
wrapper also runs the original loguru multiprocessing module with 7 passes and
21 platform skips. All boundary checks pass. These are local sandbox commands
with zero model calls; the original preflight's version check did not exercise
this behavior. The safe-entry-point requirement is established Python behavior,
not a controller contribution [@python312-multiprocessing].

The [hash-bound amendment](../experiments/dependency_memory/results/context_controller_v2_2026-11-06/runtime_correction/AMENDMENT.md)
preserves all nine original records and applies the correction only to the 23
unstarted identities. No prompt, controller, budget, model, task, grader, skip
rule or seed changes. No admitted identity is repeated. These are different
infrastructure phases, and the first rotation pair straddles the change.

The frozen complete-accounting gate cannot pass because one counter is missing.
Observed token subtotals must not be mistaken for full costs; pooled timing
differences cannot be cleanly attributed to the controller across this runtime
change. The independent audit keeps its accounting failure visible while
reporting source integrity and exact patch replay separately.

## What a follow-up would need to establish

The first requirement is an exposure check. A coding comparison cannot identify
the value of the new source-selection objective when agents bypass it. Before
another allocation, inspect actual task commands and verify that the intended
selector runs and sometimes returns different evidence from the control. A
successful helper installation or a synthetic automatic read is insufficient.

One candidate interface would let `full` specify the requested root's detail
while the controller still chooses supporting callers, callees and tests.
Another would evaluate a prescribed automatic first read, followed by unrestricted
full reads. These answer different questions: the first tests an integrated
interface, the second tests the effect of a particular initial observation.
Neither change has been implemented or tested in this allocation. Simply
removing the full-source escape would change the information-access contract
and would need a new comparison, including the cost of later recovery reads.

The quality proxy also needs calibration against repair outcomes. A separate
development set could estimate which omitted evidence predicts wrong patches
or expensive rereads, then freeze those estimates before evaluation on unseen
tasks. The useful target is lower expected end-to-end repair loss at a declared
resource budget, not lower source bytes alone. A cost-only arm and a quality-aware
arm should share the same view menu and serialization to isolate the quality
term. These are proposed experiments, not conclusions supported by offline
source-output differences.

Finally, the next environment preflight should execute a spawned-worker test
and the relevant public multiprocessing module before model admissions. The
present local correction verifies that concrete failure, but cannot restore
missing accounting or remove the two-phase confound from this allocation.

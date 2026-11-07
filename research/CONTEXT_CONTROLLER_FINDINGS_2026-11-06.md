# Practical source-reading controller on fresh coding tasks

November 6, 2026. **The hoped-for gains did not hold in this development cohort.**
The current reader passed trusted tests on 6/8 tasks; fixed batching and the
adaptive controller each passed 5/8. Adaptive used **18.73% more reported tokens
and 13.17% more agent time** than the current reader. All 24 admitted episodes
completed, and every saved production patch independently reproduced its test
outcomes. No episode was rerun or replaced.

This is useful negative development evidence about the frozen heuristic, not a
general finding that adaptive reading is ineffective. Eight selected tasks with
one episode per policy do not establish statistical confirmation. I would keep
the current reader as the default while improving and retesting the controller.

## Complete comparison

| Policy | Trusted suites passed | Reported input + output | Uncached input + output | Agent minutes |
|---|---:|---:|---:|---:|
| Current reader | 6/8 | 3,627,557 | 373,413 | 29.24 |
| Fixed batch | 5/8 | 3,759,112 | 319,240 | 30.01 |
| Adaptive | 5/8 | 4,307,054 | 319,982 | 33.09 |

All totals retain unsuccessful repairs. Fixed batching used 3.63% more reported
tokens and 2.63% more time than the current reader. Adaptive used 14.58% more
reported tokens than fixed batching, with the same number of passing tasks.
The median task-paired adaptive ratios were 1.391 for tokens and 1.093 for time;
the corresponding fixed-batch ratios were 1.185 and 1.215. These are descriptive
ratios, not confidence intervals or estimates of a broad task population.

The secondary usage measure points in a different direction: adaptive used
14.31% less uncached-input-plus-output than the current reader, and fixed batching
used 14.51% less. Cached input is included in the primary total and is not added
twice. Neither measure establishes subscription-dollar savings. Quality, total
usage, cache behavior and elapsed time need to be read together.

Each task cell below gives **trusted outcome / reported tokens / agent seconds**.
The [machine-readable report](../experiments/dependency_memory/results/context_controller_2026-11-06/report.json)
retains exact paired values and the complete accounting.

| Task | Current reader | Fixed batch | Adaptive |
|---|---|---|---|
| Cache replacement eviction | PASS / 277,427 / 131.5 | PASS / 442,479 / 195.4 | PASS / 579,400 / 308.2 |
| Cached-method class access | FAIL / 921,493 / 399.6 | FAIL / 420,209 / 216.5 | FAIL / 452,787 / 236.5 |
| Qualified SQL names | PASS / 242,582 / 138.1 | PASS / 260,018 / 177.0 | PASS / 242,090 / 147.3 |
| SQL window functions | PASS / 739,447 / 397.4 | FAIL / 744,914 / 357.0 | FAIL / 855,201 / 422.3 |
| Directory-entry matching | PASS / 477,434 / 178.6 | PASS / 373,222 / 153.3 | PASS / 598,955 / 200.0 |
| Failed backend rebuild | PASS / 381,529 / 177.1 | PASS / 700,293 / 297.8 | PASS / 603,705 / 176.4 |
| Environment-variable hints | FAIL / 297,894 / 152.9 | FAIL / 442,024 / 198.0 | FAIL / 532,435 / 220.6 |
| Sentinel copy and pickle | PASS / 289,751 / 179.0 | PASS / 375,953 / 205.5 | PASS / 442,481 / 274.1 |

The sole correctness disagreement was SQL window grouping: the current reader
passed, while both newer policies failed an alias/token-structure regression.
All three policies missed the same unbound-method `self=` case and the same two
empty-environment-variable cases involving an automatic prefix. Adaptive did
not rescue a task that the current reader failed. These are observed outcomes;
one trajectory per arm cannot identify why a particular source view caused a
particular coding decision.

## What the traces reveal

**Smaller source packets did not make the whole workflow cheaper.** Adaptive's
successful read packets totalled 60,001 bytes versus 67,895 for the current
reader. Including maps, their helper responses were almost identical: 115,644
versus 115,703 bytes. Adaptive still used 18.73% more reported tokens. On the SQL
window task, its read packet was 9,641 bytes versus 12,808 for the current reader,
but it needed an additional map, used more full-episode tokens, and failed the
trusted regression. This is a concrete example of the gap between a local packet
objective and end-to-end repair quality and resource use.

**The narrow views were forced, not chosen by a favorable cost tradeoff.** Both
newer policies returned five batch views and three narrow views. Of the three
adaptive narrow views, one had no candidate dependencies and two had no fitting
support bundle. There were zero observed cases in which it chose a fully narrow
view while another subset was feasible. It did optimize which dependencies to
include in some batch views. Whole-symbol granularity and the response envelope
therefore restricted the decisions that this experiment could test.

**Adaptive selection often agreed with the simpler batch rule.** An explicitly
post hoc replay holds each initial request's source snapshot, roots, question,
allowance and index metadata fixed. All 24 actual response packets reproduce
byte for byte. Fixed batching and adaptive selection return identical source
on 19/24 requests; on the eight requests actually made in the adaptive arm, the
source differs on three. This establishes differences in the tool output, not
counterfactual changes in a model's repair, time or token usage.

**The tool was used once successfully per episode.** All 24 initial reads preceded
production edits. There were no successful follow-up reads or continuations.
Saved command groups containing ordinary `rg`, `Get-Content` or `Select-String`
after the initial read number 23 for the current reader, 22 for fixed batching
and 31 for adaptive. These are transparent, incomplete command heuristics, not
counts of every source access. This study mainly measures an initial source
view; it supplies little evidence about a repeated adaptive-reading workflow
or optional adoption.

**Interface friction was substantial and fixable.** Seventeen episodes had at
least one failed reader command: 17 errors came from placing `--max-bytes` after
`read`, one from an incorrect symbol ID and one from an invalid continuation
line. All 19 failures remain charged to their episodes. A separate convenience
adapter now accepts either option order and passes four offline checks. It was
not used in the evaluation and has no measured live-agent performance gain.

The [mechanism report](../experiments/dependency_memory/results/context_controller_2026-11-06/mechanisms.json),
[fixed-request replay](../experiments/dependency_memory/results/context_controller_2026-11-06/choice_replay.json)
and [audit notes](../experiments/dependency_memory/results/context_controller_2026-11-06/AUDIT_NOTES.md)
retain these counts, provenance and limits. Raw source bytes, serialized helper
bytes, model tokens, internal helper time and episode wall time are distinct.

## What was implemented

The [controller](../experiments/dependency_memory/context_controller/controller.py)
chooses which static dependencies to include with explicitly requested source.
It leaves the coding agent responsible for localization, repairs and testing.
Three policies share the same source index:

1. **Current reader:** the original depth-one, limit-twelve context operation.
2. **Fixed batch:** the largest fitting subset from the same bounded candidate
   pool, with a fixed tie-breaking rule. The shared pool order already uses
   distance and need scores; this control tests the extra subset optimization.
3. **Adaptive:** the subset minimizing a declared estimate of current and future
   reading cost.

The adaptive controller evaluates at most 256 subsets of eight candidates within
two static dependency edges. For requested roots and support set S, its objective
is approximately

`current packet bytes(S) + h + sum over omitted j [p_j * (h + individual packet bytes(j))]`.

Here h is fixed at 1,000 byte-equivalent units. The p values are uncalibrated need
scores derived from branching, distance, shared roots and task-word overlap.
They are not measured probabilities. The objective is minimized exactly over
the small feasible menu, but it is only a heuristic for the actual coding task.
It does not price regression risk, model reasoning, downstream test failures,
or dependencies missing from the static graph.

The default response allowance is 12,000 bytes; all arms may explicitly request
more or use continuation reads. Added dependencies must fit without intentional
truncation. Requested roots can still be truncated by the original reader's
per-definition limits. No persistent source cache or auxiliary model is used.

This is a practical application of the decision-theory direction in the
[tool-design note](DECISION_THEORY_FOR_CODEBASE_TOOLS_2026-11-06.md), with a much
weaker model of future need than the known finite law used by the
[exact codebase policy calculation](CODEBASE_POLICY_FINDINGS_2026-11-06.md).
It is not an unrestricted optimal tool or a demonstrated information-theoretic
minimum for a real repository.

## Frozen comparison and evidence

The controller was frozen before selecting tasks. Eight historical Python bugs
from cachetools, sqlparse, pathspec and Click are new to this project's coding
cohort. All eight original suites passed; adding the frozen upstream regression
caused failures; the upstream repair then passed the augmented suite. This does
not establish absence of these public tasks from model pretraining.

The [protocol](../experiments/dependency_memory/context_controller/PROTOCOL.md)
allocates one native Codex episode per task and policy: 24 episodes, a single
worker, and a 600-second limit per episode. Task order is shuffled with seed
2026110601 and arm order rotates. Every arm gets the same prompt and a prescribed
read before its first production edit. Further helper use is discretionary;
ordinary reads, search, editing and tests remain available. This tests instructed
use, not whether an agent would voluntarily adopt the tool.

The experiment is not blinded: workspace identities and reader metadata can
reveal the arm. Identical task prompts do not imply identical complete native
system contexts or model trajectories.

The requested model is GPT-5.6 Luna with low reasoning effort, using native
Codex 0.167.0-alpha.3.2 and existing subscription authentication. The executable
hash and observed model catalog are preserved. Server revision, sampling seed
and actual subscription debit are unavailable. Reported input plus output is
the primary token measure; cached input and reasoning-output counters are
subsets, not extra tokens. Uncached input plus output is secondary and is not a
billing formula. The separate infrastructure smoke is not a coding episode.

Episode wall time includes native Codex work through process completion; trusted
evaluation runs afterward. Reader-internal timing starts inside the Python
helper and covers indexing and selection, excluding interpreter, shell and
sandbox startup. These timing quantities cannot be substituted for each other.

Each agent gets a fresh base-only checkout, no reference repair or hidden
regression, and disabled network, apps, plugins, memory and multi-agent tools.
Concrete read-denial canaries cover evaluator material, old results, saved
session state and prior actor workspaces. Normal within-episode provider state
is permitted. The probes establish those tested boundaries, not universal
operating-system isolation or knowledge of hidden server internals.

The evaluator applies production changes only to a pristine base and runs
trusted tests. Agent edits to tests or configuration cannot weaken that grade.
Complete patches, raw execution events, source-reader receipts, usage, timing
and individual test outcomes are retained in the
[study directory](../experiments/dependency_memory/results/context_controller_2026-11-06/README.md).
No admitted episode is rerun or replaced based on its outcome.

Packet hashes check the helper response against captured CLI command output.
They do not independently establish the exact content retained by model-side
tool-output processing. Helper truncation is logged separately; source remains
available through ordinary reads. This is not an irreversible-memory experiment.

## Verification and environment limits

Independent grading applies only production changes to pristine source with the
trusted test overlay. Every one of the 24 patches reproduced its original case
outcomes: **18,678 case outcomes**, comprising 17,566 passes, 11 failures and
1,101 skips. These are test cases, not independent model trials. All 70 frozen
source/evidence bindings, 24 prompt identities and usage ledgers, 24 concrete
boundary probes and 49 captured helper packets verify. All controller overhead
settings remained 1,000; no helper mutation or unknown completion was recorded.
The separate [replay audit](../experiments/dependency_memory/results/context_controller_2026-11-06/replay_audit.json)
and [accounting audit](../experiments/dependency_memory/results/context_controller_2026-11-06/accounting_audit.json)
provide the checks.

The coding cohort reports 11,693,723 input-plus-output tokens and 1,012,635
uncached-input-plus-output tokens. The one infrastructure smoke adds 39,860 and
11,700 respectively, and 47.49 seconds. Thus 25 native admissions occurred:
24 coding episodes plus that smoke. Native episodes can contain multiple internal
model requests; these admission counts are not API-request counts. No auxiliary
model is used by the controller. Actual subscription charges remain unknown.

The native actor and evaluator used Python 3.12.4 with pytest 8.4.2. Standard
Click stress-test exclusions were retained; optional pathspec backends and
platform-dependent skips remain in the ledger. Initial environment failures and
their pre-admission corrections are preserved in the
[intake record](../experiments/dependency_memory/results/context_controller_2026-11-06/intake/ENVIRONMENT.md).
Fourteen episodes logged failed actor Git-inspection commands. The reader used
its filesystem enumeration fallback, and patch collection/grading did not depend
on those Git commands. Results are conditional on this Windows study environment;
they are not a benchmark of every ordinary Codex configuration.

Sixteen controller/harness checks were available before the allocation froze;
four additional checks cover the later command adapter. Complete repository
verification covers 1,216 passes and 14 skips across 1,230 IDs after eight
unchanged localhost tests pass outside the host network restriction. All
259 scientific validation categories pass. The
[verification record](../experiments/dependency_memory/results/context_controller_2026-11-06/VALIDATION.md)
preserves the original socket errors and rechecks. No earlier closed study
was reopened, and this allocation is closed at its prescribed 24 episodes.

## What to build next

Decision theory remains useful, but the objective must include the consequences
we care about. The current formula prices predicted future reading; it does not
estimate the chance of a correct repair or the cost of a regression. Its need
scores are uncalibrated, it has no record of prior ordinary reads, and it models
later dependencies as individual reads rather than the agent's actual menu of
batched shell reads and tests. Exact minimization of that formula is insufficient.

The next development priority is a better menu of observations: smaller source
ranges, signatures and branch structure, relevant public tests and API contracts,
and explicit records of already-seen source. Information-theoretic compression
should preserve distinctions needed for the repair; a short view by itself is
not a task-sufficiency guarantee. A quality constraint or a declared failure
penalty belongs in the practical decision objective.

Use the current reader as the comparison default, calibrate a revised cost/value
model on development traces, then freeze it before a fresh, repeated task
comparison. Measure correctness and whole-episode resources, include the simpler
batch control, and evaluate optional adoption separately. These are proposed
next steps, not additional experiments performed here.

The prototype remains runnable, including the interface improvement:

```powershell
python scripts/context_reader.py read SYMBOL --root path/to/repo --mode reader --max-bytes 12000 --question "behavior to inspect"
python scripts/context_reader.py read SYMBOL --root path/to/repo --mode adaptive --max-bytes 12000 --question "behavior to inspect"
```

See the [tool guide](../experiments/dependency_memory/context_controller/README.md)
for its scope. The original evaluation continues to use the unchanged frozen
controller, not the later adapter. This result does not establish a deployed
compaction benefit, unrestricted optimality or a new information-theory theorem.

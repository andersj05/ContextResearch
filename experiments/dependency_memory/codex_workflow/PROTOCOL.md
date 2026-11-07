# Five-task native Codex development pilot — November 5, 2026

The user requests integration into Codex and five development tasks, with actual
patches, independently checked correctness, elapsed time and token usage. This is
an engineering pilot. It cannot establish general practical superiority or
noninferiority, and does not reopen historical allocations.

## Cohort and provenance

Use exactly the five historical merged upstream changes in [tasks.json](tasks.json):
more-itertools PRs 1260/1270, toolz PRs 635/603, and boltons PR 513. They span
multi-function window validation, input validation, empty iteration, inaccurate
length reporting, and class-based stream interoperability. These are small,
deliberately selected development cases, not random issues, new production
incidents, or private unseen problems. Some upstream authors disclose AI assistance.
Model pretraining exposure cannot be ruled out. Selection is based on inspectable
source and executable regressions, before any evaluated model reply.

Actor requests paraphrase observable symptoms and behavior requirements. They
omit implementation fixes, repository-relative target filenames and PR links.
Public API names in the bug report remain. Agents must locate relevant code.
Snapshots are pinned pre-fix upstream source archives, with archive hashes,
source URLs, head/base/merge commit identities and original change metadata.
Toolz source-only checkouts receive explicitly synthetic local distribution
metadata `1.0+snapshot.<base prefix>` because its package-version test expects a
1.x distribution. No installed toolz implementation is supplied. This environment
overlay is identical for every method and evaluator; it is not an upstream
release-version claim. The test runtime is Python 3.12.4 with pytest 8.4.2.
The boltons newline fixture is materialized with Windows CRLF line endings to
match its existing `os.linesep` assertion. This checkout-only data normalization
is identical in every arm/evaluator; original archive bytes remain unchanged.
Each actor has a fresh local Git repository with only its starting snapshot.
No later upstream commits or remote are present.

Before launch, every original repository test suite must pass on the base,
the augmented upstream regression suite must fail on the base, and that suite
must pass on the upstream reference production code. Freeze all tests before
evaluated model outputs. Preserve preflight failures and corrections separately.

## Methods

1. `native`: installed Codex CLI with its normal built-in coding loop.
2. `context`: same CLI plus an optional local source-view helper and instructions.
3. `context_group`: the same helper plus advisory local grouping instructions.

All arms may search, read full files, edit any number of functions/files, create
tests and execute local commands. No serial-one-function restriction. The
treatment is tool availability plus its short usage instructions; it does not
isolate the tool from its instructional effect. Helper views now support classes,
decorators and async definitions, so this is a new integration of the approach,
not an unchanged replication of the earlier selector. Selection is syntactic,
not a semantic guarantee. Imported implementations require ordinary retrieval.
The helper itself makes no model call. Every helper command/output remains in
the recorded agent trajectory and its tokens/time count toward that run.

Same public tests, Python environment, model, reasoning effort, permissions,
network policy and wall-time ceiling within each paired task. All changes are
advisory context management; native reasoning continuity/compaction is retained.
Do not intervene to make the helper get used. Report usage/nonuse and fallbacks.

## Model, allocation and timing

Use the installed Codex 0.166.0-alpha.6 executable, hash-bound at freeze, through
the existing ChatGPT subscription. Explicitly select `gpt-5.6-luna`, low effort,
matching the previous controlled repair series. Its backend revision and sampling
seed are unavailable; record this instead of inventing an immutable revision.
No API key, billing-route switch, model fallback or high-speed tier request.

Exactly five tasks by three methods = 15 fresh evaluated episodes; one worker
to avoid between-arm CPU contention. Scheduling seed 2026110501 shuffles tasks
and rotates/reverses arm order. Each episode is capped at 600 seconds of client
wall time. A separate infrastructure smoke allocation permits at most three
180-second episodes on a non-study file-writing fixture; all are recorded and
charged separately. No model outcomes are used to change the main cohort.

There is no verified hard token ceiling in this CLI interface. The enforceable
budget is the episode count and wall time, at most 150 minutes for evaluated
episodes plus nine minutes of calibration. Actual subscription debit is unknown.
Do not label raw token reductions as monetary savings. The runner never restarts
an admitted identity. Native internal service retries, if any, are not claimed
fully observable. A timeout preserves the partial artifact and missing usage.
Unexpected auth/transport/accounting/isolation failures stop further admissions
for inspection; no task replacement or selective extra sampling is permitted.

## Information and environment access

Fresh ephemeral client session per episode, normal built-in shell/edit tools,
web/apps/plugins/memory/multi-agent tools disabled, inherited host/project agent
instructions suppressed equally across arms. These choices give a reproducible
native CLI baseline, not the user's entire personalized deployed configuration.
The client retains supported provider conversation state within its episode.
No claim about inaccessible provider internals or irreversible forgetting.

The Windows elevated sandbox requires broad OS read access. Therefore use
explicit read-deny rules for this study's source/protocol/evaluator directory,
result/reference directory, grading workspaces, other episode workspaces, main
repository Git history, and local saved Codex sessions. The current workspace
alone is writable (plus native temporary allowances). Command network is off;
model-service traffic is handled separately by the authenticated client. A
preflight proves a workspace write and denial of an evaluator canary. This is
tested evaluator separation, not a universal proof of OS or provider isolation.
The parent controller can read evaluator data; that data does not enter actor
prompts, directories, Git history or outputs. Record the complete invocation.

## Independent correctness and artifacts

After the agent exits, collect all text changes and a unified patch, including
new tests. Apply production-library changes to a separate pristine snapshot.
Use the trusted upstream original test tree with the pinned regression additions,
not agent-edited tests or pytest configuration. Run the entire repository test
suite with plugin autoload disabled and capture individual JUnit test outcomes.
The evaluator tests cannot select agent actions. Report test-suite correctness,
not proof of all intended behavior. Inspect patches for omitted requirements,
test changes and scope independently of the success flag.

Preserve admissions, safe JSON event traces, errors, final answers, complete
patches, changed file content, test outcomes and hashes. No credentials or
uncontrolled host/session logs belong in evidence. Review events for credential
material and unsupported external tools before publishing the readout.

## Comparison and reporting

For each task/method show correctness, client wall time, model input tokens,
cached-input subset, output tokens, reasoning-output subset, command count,
helper usage, patch and independently replayed tests. Total reported tokens are
input + output; reasoning/cached counters must not be added twice. Also report
uncached-input + output without pretending it is a billing formula. Missing
usage remains missing, never zero.

Aggregate all 15 episodes, including failures, alongside paired per-task rows.
Show sums and median task-paired ratios, separate grading/setup overhead, and
retain all three controls. Five selected tasks and one realization per method
are descriptive development evidence; do not claim significance, population
equivalence, novelty or a general deployment gain. The later 30-task evaluation
remains unperformed and is outside this allocation.

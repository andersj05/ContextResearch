# Does tracing a failing example help an editor repair fresh issues?

Prospective protocol, November 24, 2026. Freeze this file in Git before
querying the new issue frame. The two Arrow locale cases motivated the
study and are excluded. Freeze the complete task manifest, actor code,
runtime, prompts and assignment before the first repair admission.

## Intake

Target twelve previously unused historical issues, at most three per
repository. In order use SymPy, NetworkX, Click and Babel, then
more-itertools, packaging, python-dateutil and Lark for remaining slots.
Use their upstream GitHub projects. Within each project take the newest
100 merged PRs returned for `fix in:title`, merged during 2024–2025,
ordered by creation date descending, breaking ties by PR number. Keep
the frame, screening order, failures and reasons. Stop each repository
at its quota, exhaustion, or twelve distinct eligible reproduction
attempts. Stop the entire intake at twelve qualified issues or exhaustion.
Check issue, PR and source pins against this project's previous repair
allocations. Fresh means unused here. Prior provider training is unknown.

Require one earlier, same-repository issue linked natively or by an explicit
closing reference in visible PR text. Use its original title and body.
Exclude bodies edited after PR creation, proposed patches, duplicate
issues, ambiguous links, and changes other than ordinary in-memory
functional behavior. In particular exclude security, abuse, unsafe-input,
network, process, shell, installation and filesystem tasks. Require one
existing production Python module changed by at most 100 added plus
deleted lines, a changed upstream Python test and no new required runtime
dependency. The modified filename is available only to intake and grading.

Use a literal executable assertion from the public issue when available,
otherwise allow one shared subscription call using the public issue alone
to propose a bounded, in-memory Python assertion. Never show the writer
the solution, grader, patch location or trace. Require the same example
to fail on the original and pass an executed assertion on accepted source.
Check an upstream changed test scope separately on both pins, requiring
a named failure on base and a pass on accepted code. Use the changed
test file(s), then their changed test nodes if the larger scope cannot
qualify. Omit unavailable tasks with the reason recorded. Keep both
controls, versions and source hashes. Human review may reject a reproducer
for unsupported issue semantics or unsafe operations before execution.
No rewriting failed examples or replacing tasks after model outcomes.

## Two equal-budget editors

Both start at the buggy base and get identical issue text, the same failing
example and ordinary diagnostic, an inventory of searchable public files,
and bounded tools for literal case-insensitive search, numbered reads,
production edits, rerunning the example, and running public tests. Search
and read cover all package modules and original Python tests. Neither
editor gets the modified filename, upstream tests added by the fix, an
accepted checkout, an archive of other runs, or the other editor's work.
The host mediates operations on a private copy. The model has no ambient
shell, web, MCP, provider history from other calls, or grading feedback.

Each arm spends one initial source lookup and runs the public example
once. Ordinary lookup uses identifiers in the example and issue, preferring
matching definitions and filenames, with a literal source search fallback.
Tracing runs the same example with Python call/return instrumentation.
Take the last exits of up to eight distinct production functions, most
recent first; show numbered source near each function and its last
executed line. Ignore module bodies and test/third-party frames. If the
trace yields no project function, use the ordinary lookup. Each starter
packet has the same 8,000 UTF-8 source-byte ceiling. Charge both lookup
and execution times. Subsequent operations and editor instructions are
identical. The trace is delivered by the host on the first turn.

Use the pinned Codex CLI 0.169.1, executable SHA-256
`f76f94d08b0793bfa129ae62c09341ee32ae96d57e69968ae6b8d7c71a20d8c4`,
the existing ChatGPT subscription, `gpt-5.6-luna` at low effort, no
fallback. The backend revision, sampling seed and actual debit are
unavailable. Each arm receives four model turns, up to four sequential
operations per turn, two additional example runs, one public pytest
invocation, 10,000 returned tool bytes per turn, a 36,000-byte prompt
ceiling per turn, 40,000 total reported input-plus-output tokens and
360 seconds per episode. A turn has a 120-second maximum. Enforce
the same cumulative token/time ceiling on patch acceptance. If the
provider finishes an over-budget turn, charge its full measured cost
and discard the late actions. Report any overrun. Keep the last admitted
patch or base. An ordinary early finish can save calls. Preparation,
including unsuccessful reproducer discovery, and private grading are
reported separately from repair. Neither receives extra turns on failure.

Before generation, save assignment/order using seed 2026112405 and
the input hashes. Use one independent episode per issue per arm and
counterbalance which arm starts first. A model identity is dispatched
at most once. Resume only never-admitted work. Preserve unavailable
usage and invalid outputs. Technical pre-dispatch failures may be fixed
and the unchanged pending identity admitted. A common authorization or
isolation failure pauses admissions while it is investigated.

## Endpoint

Score the final submitted production changes with the same independent
upstream tests on each issue. The primary measure is the paired difference
in passing issues, tracing minus ordinary, out of every qualified pair.
Report both discordant directions, ties, individual issues, repository
spread, matched budgets, actual token/time costs and missing results.
Distinguish fresh tests of saved patches from fresh model generations.
Use an exact two-sided paired sign test on discordant issues; report the
small-sample uncertainty. Evidence for expanding tracing requires an
overall positive difference, positive net gains on at least two repositories,
and p ≤ 0.05. Ties or an underfilled frame remain informative about this
sample. Do not add trials in response to their grades.

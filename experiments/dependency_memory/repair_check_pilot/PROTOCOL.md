# Can a public check change the next submitted repair?

Frozen November 23, 2026 before retrieving the issue pool or grading any
candidate. The TOMLKit development example is excluded. This is a feasibility
pilot. Its unit is one original issue, with one shared first editor.

## Intake and independent evaluation

Take three consecutive eligible issues per repository from arrow-py/arrow,
lepture/mistune, pyparsing/pyparsing and Textualize/rich. These four are
absent from the project's previous repair task manifests. For each, inspect
up to the newest 200 PRs merged in 2018–2024, in descending creation order
(number breaks ties). Scan metadata in sequence. An eligible repair links
one earlier issue in the same repository, through a closing reference or an
explicit fixes/closes/resolves reference. Keep the original title and body.
Exclude edited bodies whose last edit followed PR creation, empty bodies,
duplicates, security or abuse work, dependency, documentation, release and
infrastructure changes. Require a single modified existing production
Python file in the package, at most 80 added plus deleted lines in it, and
at least one changed Python test file. Supplementary docs, fixtures and
tests may change. Exclude new runtime dependencies and public reports that
include a proposed implementation diff. Record all metadata exclusions
through the last admission. Exhausted or ungradable slots stay visible.

Bind the accepted merge commit and its first parent. In isolated local
checkouts grade the changed upstream Python test files with any associated
upstream test data. Before model exposure, require at least one ordinary
assertion failure on base and a clean pass on accepted source on a common
runnable scope. Exclude collection, environment and infrastructure errors.
Where a test file also contains unrelated environment-dependent cases, the
smallest upstream changed test function/class nodes may be used for the
common grade. Report the precise scope, counts and timeouts. Keep original
issue text, production source and ordinary checks separate from PRs, later
comments, graders and accepted source. Actor sessions receive no grade.

## Actors and access

Use the existing text-only native subscription adapter, client 0.169.1
SHA-256 f76f94d08b0793bfa129ae62c09341ee32ae96d57e69968ae6b8d7c71a20d8c4,
gpt-5.6-luna, low effort, no fallback, fresh ephemeral thread per generation,
no shell, web, inherited MCP, project instructions or previous session. The
zero-generation preflight succeeded before intake. Backend weights, sampling
seed, training exposure and subscription debit are unavailable. Scheduling
seed 2026112305. Bind the implementation and packet digests before dispatch.
Retain every admitted identity, invalid output, missing call and reported
usage. A dispatched identity is never repeated. A local pre-dispatch failure
can be repaired. If the service fails, finish independent offline work.

Give all editors the issue, the *same known production filename* and public
base source. File localization is supplied to isolate editing. When long,
retrieve numbered source windows from the public file by issue-token match
and definition headers, independent of hidden patch lines. Allow literal
source edits to that file. A shared first editor proposes a repair. Run a
normal compile/import smoke and public-base test commands on the result.
Keep the command, scope, status and bounded diagnostic in the plain log.
The ordinary test command uses original tests, never the newly added
upstream tests. An empty or malformed edit leaves the starting file intact.

Each arm has two bounded model work slots after that shared first edit.
A uses its first slot for ordinary review, an optional edit proposal or a
public check. B and C charge the same separately generated reader slot to
discover one standalone behavioral assertion from the issue and public
candidate. The reader receives no upstream fix, grader, or later discussion.
Execute the proposed check on the candidate and append the actual outcome
to the log, including exceptions, invalid checks and timeouts. A fresh final
editor receives exactly that arm's material. B receives the raw log. C gets
the identical check, bytes and observations with that log entry moved to
the top under a handoff heading. A gets its ordinary review/log. Each final
editor may keep the candidate or submit a literal edit. The actor interface
is bounded patch editing, with one public diagnostic execution available in
the first slot of every arm. Each model slot has a 120-second deadline,
each public check 20 seconds, and each ordinary suite 120 seconds. Charge
shared work to all relevant arms. Include failures and actual times, input,
cached input, output and total tokens. Token consumption is measured, while
the opportunity and deadlines are matched. Offline gold grading is separate.

## Outcomes and interpretation

Primary comparison is independent passing next submissions per arm out of
all admitted issues. Report the first edit as a baseline, A/B and B/C
discordances, individual issues, each repository and leave-one-repository-out
differences, costs and regressions on already passing repairs. Count an
unavailable final submission as no successful submission and show it.
Secondary feasibility measures are discovered checks executing on both
source pins, failure on base with pass on accepted, false alarms on accepted,
and detection of failing first candidates. Assess against the issue's
literal executable example, where available, and the ordinary public
checks. Report absent examples and failed discovery in the denominators.

For an additional offline sensitivity check, omit each separate textual
production diff hunk in turn when the gold fix has at least two hunks.
Grade reconstructed variants independently, retain apply errors and count
these explicitly as constructed variants nested within issues. They do not
add independent issues or genuine editor repairs. Count check improvements
over smoke and public-base tests only where both were run on the same state.
The all-issue pilot is descriptive. A quality or compression advantage
would need fresh confirmation. No repeated-compaction treatment is assigned.

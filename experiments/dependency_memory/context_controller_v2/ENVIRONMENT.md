# Fresh-task environment and intake record

Prepared November 6, 2026, before coding admissions. The controller freeze remains
unchanged. This note records harness/environment corrections allowed by the
[protocol](PROTOCOL.md); none uses model repair outcomes.

## Runtime and source access

Actors and the independent grader use the isolated Python 3.12.4 runtime.
Exact package versions and download hashes are in the result directory's
`runtime.json` and `dependency_install*.json`. Pytest 9.1.1, Hypothesis 6.170.15,
freezegun 1.5.0, pretend, six, win32-setctime, tzdata, tomli-w and attrs support
the selected upstream suites. Hypothesis is loaded explicitly, with the fixed
test seed 2026110602; other third-party plugin autoloading is disabled.
Hypothesis storage is placed in each run's scratch directory. Test caches are
excluded from candidate source snapshots, including a fallback `.hypothesis`
directory if an actor invokes tests directly. No cache is shared between coding
episodes. This changes cache placement, not the fixed test seed or test cases.

Source imports put the checkout and its `src` directory before installed
packages. For packaging/dateutil tasks, the alternate installed package source
is denied to the native actor. Boundary probes check both its read denial and
the actual workspace import origin, as well as evaluator and other-workspace
denials. The runtime's installed python-dateutil is a dependency of freezegun
for other repositories; it is not an answer source for dateutil actors.
Because native Windows deny ACLs can persist between actors, each helper also
contains fresh dependency copies of packaging/dateutil when that module is
**not** the evaluated project. The wrapper and probe use those copies before
the shared runtime. A target project's alternate source is never copied.
These copies are excluded from source indexing and bound with the helper files;
they have the same source and version as the isolated evaluator's dependencies.
An initial sequential loguru probe exposed this persistent-denial problem and
is retained; a fresh corrected probe is required before coding admission.

The legacy dateutil base used by new4 omits its packaged timezone database.
`environment.py` downloads the pinned python-dateutil 2.9.0.post0 wheel, verifies
its PyPI SHA-256, and retains only `dateutil-zoneinfo.tar.gz`, with provenance.
The same data asset is copied into actor and evaluator source trees before any
patch. No Python code from that release is copied. New5 uses the installed
tzdata package as required by its own upstream source. Its archive also omits
the VCS build hook's generated `_version.py`. A synthetic, explicit build ID
`0+contextresearch.<base-commit-prefix>` and matching distribution metadata are
generated in both actor and evaluator checkouts. This is not a release-version
claim or a repair. Initial new5 suites retain the resulting metadata mismatch;
a third intake attempt checks the completed build environment. Source replay
recreates this generated version file before comparing snapshot hashes.

Native client inspection records codex-cli 0.167.0-alpha.3.2 and its executable
hash; the model catalog contains requested gpt-5.6-luna at low effort. No API
key or auxiliary model is used. The official
[non-interactive-mode documentation](https://learn.chatgpt.com/docs/non-interactive-mode)
was checked on November 6 for JSON events, ephemeral execution and saved native
authentication. Neither these client records nor CLI usage expose the provider's
exact server revision, random seed, hidden reasoning state or subscription debit.

## Test scope and intake corrections

The trusted target is the entire `tests` directory for every task. The wrapper
uses a separate pytest configuration: `not stress` for all repositories, plus
`not property` for packaging, matching packaging's upstream opt-in property-test
policy. Native upstream platform/optional-dependency skips remain effective.
Documentation tests, coverage thresholds and lint checks are outside the grade.
This configuration does not retain every upstream warning/plugin setting.
Actors may run targeted tests; the independent grade always uses the full
declared trusted target. Each grader execution has a 240-second limit.
All eight upstream reference repairs touch one production file each, although
some change multiple functions and the requested behavior spans multiple public
entry points. This cohort does not evaluate multi-file feature development or
large repository refactoring. Reference footprint is recorded separately from
whatever edits the coding agents actually make.

Initial packaging collection failed because tomli-w was absent. Initial new4
collection lacked timezone data, and new5 collection lacked attrs. These are
retained as failed intake records; later attempts get new filenames. No model
episode is removed, rerun or selected on these results.

The two loguru changes insert parameter rows, shifting pytest's automatically
generated ordinal IDs for 14 and 17 existing cases respectively. The intake
checker parses base and reference test ASTs, verifies unchanged function bodies
and retention of every original parameter expression, then maps those specific
old IDs to their new IDs. Raw apparent removals and verified aliases are retained
in `task_validation.json`; there is no global case-ID normalization or test
deletion. The added regressions still must fail the unmodified base and pass
the reference production repair.

## Native sandbox observations

The first 180-second infrastructure smoke completed with a valid reader packet,
a checked workspace write, and evaluator-file denial. It is separate from all
32 coding episodes. Raw smoke usage and events are retained.
The second and final smoke checked the corrected wrapper. The model combined
its successful version command with the expected denied canary read, causing
an aggregate shell exit of 1 and a false negative in the original smoke scorer.
`smoke_review.json` retains that original result, binds the captured version and
denial output, and verifies a separate local sandbox wrapper exit of zero. This
is offline reconciliation, with no third model smoke or replacement trajectory.

A reused dateutil probe directory failed a write check after a different probe
had denied it as another workspace. That failed probe is retained. This is why
the harness creates each actor checkout just before its one admission; a fresh
dateutil probe passes. No actor identity is recycled. Native Git may reject
checkout ownership under the sandbox account; the frozen reader supports
filesystem enumeration and records that path. This limitation is common to
both policies and is not a claim of universal filesystem isolation.

Both policies share the interface, test wrapper and prompt. Policy configuration
and reader source are visible to the actor; the experiment is not blinded.
Within-episode native model state is allowed. Helper range/hash metadata is an
explicit additional channel, never a claim about irreversible compression.

## Accounting

Coding wall time starts at native process launch and ends at process completion.
It includes the actor's searches, helper calls, edits and tests, but excludes
checkout preparation, boundary probes and independent grading/replay. Grader and
smoke timings are saved separately. All coding failures remain in policy totals.
Helper response bytes include metadata and JSON escaping; source bytes include
only exact UTF-8 source text. Neither is a token count or dollar estimate.

The schedule, task prompts, scoring code, source/reference/test hashes, runtime
manifest and this note are bound before the first coding admission. Mechanism
replay is offline and cannot establish counterfactual repair performance.

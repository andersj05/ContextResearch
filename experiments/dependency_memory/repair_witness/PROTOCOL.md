# Regression-witness development protocol

November 7, 2026. This is a new tool under the continuing user goal. It does
not change the frozen decision-tools fresh comparison or give that comparison's
actors additional evidence. Development is motivated by the first TOML pair:
passing agent-authored tests did not imply passing trusted regressions. This
post-outcome motivation is explicit; those tasks are development material now.
The saved traces include failed intermediate test runs after production edits;
they do not establish that the final authored tests pass on the pristine base.
The missed sibling-update pattern is also a coverage problem. A before/after
witness may expose an irrelevant test, but cannot by itself ensure coverage of
all contract variants. Do not present this proposed tool as a demonstrated fix
for either observed TOML failure.

## Proposed observation

Run identical current tests and support files against two isolated source
copies. One contains the production roots from a named Git commit; the other
contains the current production roots. Record that commit, exact source/test
hashes, command, runtime, environment contract, outputs, individual case
outcomes and total local wall time. Never reset or edit the user's source.

Classify the observation as a witnessed repair only when both executions
finish, collect the same nonempty multiset of cases, verify declared imports
against the copied production roots, leave their source snapshots unchanged,
have no collection errors, and convert at least one baseline test failure to
a pass while all current cases pass. Both
passing means the proposed test supplies no evidence of detecting the old bug.
Both failing means the repair has not passed this check. A current failure
after a baseline pass is an observed regression. Missing, skipped-only,
different-case, malformed, errored or timed-out comparisons are inconclusive.
Do not treat missing outcomes as success or as zero cost.

This observes discrimination between two declared source states. It does not
prove that the test covers the user's actual bug, that the patch is generally
correct, or that the test is deterministic. Preserve the assertion output for
inspection. Production roots are supplied explicitly; all other files and
runtime dependencies are held common, not inferred to be production or tests.
The tool's process limits are resource controls, not a security sandbox.
Pytest can report an exception inside a test as a failure, and the exception
may be the intended regression. A passing pair alone does not establish why
the baseline failed. Retained diagnostics must be reviewed.

## Offline checks before native use

Check both mathematical classification cases and real paired execution on
small authored Python/pytest fixtures: an actual correction, an irrelevant
test, an unfixed bug, a regression, collection failure, missing or changed case
identities, source mutation and timeout. Check archive traversal, symlinks,
source-root boundaries, exact line endings, untracked tests, deleted production
files and output-directory exclusion. A case-count or exit-code mismatch must
not manufacture a witness. Retain failures and fixes in dated development
records. Costs are local execution seconds and bytes, not model tokens.

After the current native allocation ends, optionally replay this check over
its saved actor-written tests and patches. All such checks are retrospective
development diagnostics; never label them fresh tasks, independent model
trials, or evidence that an agent would have repaired differently. Keep all
selected rows, including useless tests, and state selection explicitly.

Any subsequent model comparison requires its own frozen task population,
allocation, access contract, model/runtime versions, complete accounting and
quality/cost criteria before admission. A test-only witness must not be
substituted for a trusted repair evaluator. No additional native episode is
allocated by this offline protocol.

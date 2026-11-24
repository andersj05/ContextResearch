# Can a public check protect a working patch during review?

November 24, 2026. This is a retrospective replay of the November 23
repair study at `98a751e781bb1b23d5cc1950f2202c54c4c53007`. The private
grades, the Rich conflict and the first-patch check statuses were known
when this rule was written. The rule is fixed before tabulating its
choices from the archived checks on the ordinary editor's final patches.

Use the [corrected ten issues](../results/repair_check_pilot_2026-11-23/REPORT.md)
as the main set. Repeat the same calculation on the original frozen ten,
which include one mislinked issue. The sets share nine rows. Exclude the
subsequent repetitions on the two selected conflicts.

## Selection and controls

Each issue has a first submitted file and an ordinary review submission
(arm A). Default to the ordinary submission. Keep the first file if the
same reader-generated check passed on it and failed on the proposed
revision. A check failure is a recorded assertion failure or exception.
A missing or unavailable observation cannot trigger this rule. Identical
source needs no repeat check. Use the actor-visible evidence on the first
file and the archived public execution on the revision. Neither selection
nor discovery may consult the accepted repair or private grade.

Compare keeping the first file, always taking ordinary review, and stopping
immediately if the reader check passes on the first file (otherwise taking
ordinary review). Repeat both check-based policies with the check written
by the ordinary reviewer and with the existing public smoke and test suite.
For the suite, green requires a successful smoke and suite with at least one
passing case. A subsequent pytest return code of 1 with an ordinary test
failure is an observed regression. Treat collection failures, skips without
an executed pass, and missing suites as inconclusive for a veto.

## Outcomes and costs

Select the source before scoring it. Use the original independently
graded pass/fail endpoint. Count issues rescued and harmed versus ordinary
review and retain every selection. Calculate the best possible selection
in hindsight among the first and ordinary files, then also among those two
and both original reader-arm submissions. The bounds apply only to those
recorded candidates. Report the two original reader arms as context.

Charge the saved input-plus-output tokens for every model stage the policy
would require, once per issue. The ordinary path uses first, review and A.
Reader discovery adds its own call, including unsuccessful discoveries.
Stopping after a pass omits downstream calls. A reviewer check requires
the ordinary review call even when the final editor can be skipped. The
suite costs zero discovery tokens. Report model calls and extra public
rechecks separately. These are replayed policy costs. There is no new
model invocation or measured end-to-end deployment time.

A one-issue rescue on the motivating Rich example qualifies as an example.
A gain on additional independent issues would warrant a fresh test. Retain
either outcome and compare with the cheapest policy achieving the same
score before recommending an additional check or editor.

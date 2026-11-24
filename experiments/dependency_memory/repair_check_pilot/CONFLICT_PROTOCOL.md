# Does explicitly resolving contradictory evidence change the next edit?

Exploratory follow-up after the ten-issue pilot. An editor on Rich changed
a patch that passed upstream grading after observing a failing old test and a
passing new public assertion. This case motivated the prompt. It cannot serve
as independent validation. Before any further model generation, screen all ten
original issues using only their actor-visible first-candidate logs. Include
every one with a passing smoke, an executed public suite with at least one
assertion failure, and a passing reader check. Exclude the documented wrong
issue link. Report the full intake and number of independent issues.

For each eligible case make eight fresh low-effort gpt-5.6-luna submissions
per arm from the already frozen C packet, with the same source, log, check,
role, schema, 120-second deadline and known production filename. Use the
same pinned native transport and information boundary. No new tool calls,
grader information, patch examples or issue-specific advice. Order the
sixteen slots per issue using scheduling seed 2026112306. No provider seed
or immutable backend revision is available. Preserve every admitted identity,
usage and unknown, without retries. Charge token and elapsed time by arm.

Append exactly one of the following instructions.

**Ordinary review**

Review the issue, current implementation and command results together.
Check the proposed behavior against the relevant examples and consider
possible regressions. Keep the current implementation when it already
meets the issue. Briefly explain the decision and submit the final source edit.

**Reconcile the expectations**

State what behavior the failing test expects and what behavior the passing
check expects. Decide which expectation the original issue supports.
An old assertion may encode the behavior being changed. Keep the current
implementation when it already meets the issue. Briefly explain the decision
and submit the final source edit.

Independently grade each distinct submitted source with the same upstream
scope. Score a missing final as unsuccessful. Compare passing submissions,
source changes, costs and the zero-edit baseline for each issue. Treat
repeated generations on one issue as conditional observations, never as
independent bugs. A result useful across repositories requires a future
prospectively recruited conflict cohort. No positive result is required.

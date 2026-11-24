# What did a green repair run actually verify?

November 24. The comparison at commit 24bc70c2 exposed a change from
failed to skipped on pathspec PR 147. All three candidate grades and
the upstream reference exited successfully. This issue is a discovery
case. The whole-suite alignment totals on the two controller cohorts
and the earlier repair-success aggregates were already known.

Use every initially failing named case on each of the same sixteen issues.
Take only the accepted unmodified-base record. Select names present
exactly once as failure or error, and retain the initial status. Use the
same case-name normalization as the frozen comparison. For every primary
candidate and the accepted upstream reference, record the matched current
status for each such case, including skipped, absent, duplicated and error.
The question is whether the previously failing checks actually executed
and passed. This is narrower than a correct patch or the intended meaning
of a platform-specific skip.

Count successful exits with all, some, or none of those cases passing.
Show the pathspec discovery separately from all other issues. Compare to
the suite exit flag. Inspect the retained upstream test and production
source for its reason on pathspec. If a dependency-free example can
independently exercise the same intended behavior on the recorded patches,
preserve the inputs, expected results, source/patch identities and outcomes.
Distinguish any constructed example from the original test. Do not infer
that a patch failed from a non-executed check.

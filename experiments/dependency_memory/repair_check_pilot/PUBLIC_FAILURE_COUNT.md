# Compare the failure counts already in the public log

November 24, 2026. This control follows the replay fixed at `2fdae5a6`.
Inspecting the Rich ordinary revision revealed one public failure before
the edit and nine after it. The earlier rule saw a failing suite both
times. This comparison was chosen with that example and the published
repair grades known.

Keep the first file if the proposed file differs and running the same
ordinary public suite produces more test failures. Compare only successful
smokes, pytest exit codes zero or one, at least one executed pass or
failure, the same command, the same number of executed passes plus
failures, and the same skip count. Errors or other case dispositions
make the comparison inconclusive. Default to the proposed file on a tie,
an inconclusive comparison or a decrease. Skip a rerun on identical
source. There is no use of the accepted fix, issue-specific threshold
or private test to select a file.

Use the original actor log on the first patch and the archived public
suite on the proposed patch. Evaluate the ordinary editor as the main
comparison and repeat unchanged for the other two editor arms. Use all
ten corrected issues and the overlapping original ten. Report every
change in selection, paired independent grades, model calls and tokens,
and the cost of rechecking changed files at the recorded smoke and suite
times. Checking two aggregate counts can miss an exchange of one
failure for another. These archives support a review signal and a
comparison with reader discovery on the same sources. They do not
estimate how often reverting such a change is appropriate elsewhere.

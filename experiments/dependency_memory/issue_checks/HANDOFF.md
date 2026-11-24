# Which historical revisions look identical to accepted code?

Secondary analysis fixed after retrieving the commit frame and checking
the SymPy diagonal calibration run. At this point the seven primary issues'
new outcomes have not been inspected. The primary recommendation rule is
already frozen in the [protocol](PROTOCOL.md).

For each primary historical module compare its public observations with
those on the accepted module of the same issue. Compare the original
example and second check by process exit, verdict and number of reached
assertions. Compare the entire old-suite vector of named statuses and
its process exit. Require both example checks to pass on both modules
and the old-suite verdicts to be interpretable. Ignore elapsed time,
source text, hashes and diagnostic strings. Count differing source
versions that give exactly those same observations yet fail the
independent upstream grade. Count issues as well as revisions.

A matching pair would identify a concrete limit on these public
observations as a handoff. A receiver could still read the source,
ask for another check or run a different suite. Tabulate the failing
upstream case names for any matching pair. Keep them on the evaluator
side. Do not use that evidence to revise the frozen checks.

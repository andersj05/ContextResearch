# Source-tool evidence journal qualification

November 8, 2026. Separate instrumented-server development, written before its
first check. Zero model calls. No changes to the frozen native CLI experiment,
source policies, adapter selection or successful text-packet format. Original
server/deployment sources are retained beside their earlier qualification.

An optional journal records requests, produced packets, selector receipts,
state changes, operation errors and timing. It opens a new file exclusively,
flushes each record and stops serving through the instrumented wrapper if
recording fails. Hash links detect accidental changes; they do not authenticate
who produced the records. A missing close record can follow process termination.
Unmatched requests remain explicitly incomplete.

The journal is outside the source root. This path rule is not an OS access
boundary: the future native runner must separately deny actor access and grant
the trusted server only its required recording access. SDK schema-validation
errors occur before this wrapper and need native-client records. A produced
packet does not prove model receipt; match its exact bytes to client responses.
Inner byte counts are not MCP framing, model tokens or dollars. Native elapsed
time must include recording overhead as well as indexing and selection.

Check literal packet/receipt binding and ledger invalidation through real source
calls, ordinary backend errors followed by a valid call, exclusive files,
refusal after a recording failure, and detection of modified or unfinished
records. Use actual SDK stdio discovery and calls through a portable deployment
with recording enabled. Repeat the existing adapter/transport/deployment checks
because the server entry point and copied module list changed. Retain each
attempt and bind source files; do not overwrite earlier results.

This qualifies local evidence collection only. It establishes no native-agent
adoption, OS-sandbox compatibility, model delivery or repair gain.

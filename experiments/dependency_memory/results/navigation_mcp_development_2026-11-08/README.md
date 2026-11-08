# MCP delivery development qualification

November 8, 2026. **25 distinct local checks pass**, including
actual SDK stdio calls, portable deployment and evidence recording,
under Python 3.12.4 and MCP SDK 1.26.0. Zero model calls. This is local transport
and source-contract verification. A separate zero-inference native-client
preflight passes discovery and direct calls; model adoption and repair utility
remain untested.
The [implementation](../../navigation_mcp/README.md) and
[qualification plan](../../navigation_mcp/QUALIFICATION.md) describe the scope.

## Retained attempts and correction

1. [Setup and initial interruption](setup-and-interruption.json): sandboxed
   environment creation failed during ensurepip; unconfined bootstrap/install
   completed in a separate environment. The first sandboxed verification stalled
   without a result and was stopped by matching its exact processes. Its completed
   test count and precise stuck location are unknown.
2. [Bounded unconfined attempt](unconfined-launch.json): the unchanged checks
   reached discovery and the first map request, then hit the 90-second parent
   timeout. No verification result was written. Initial source files remain in
   [the retained source snapshot](initial-source/adapter.py.txt).
3. [Traced map attempt](traced-map-attempt.json): stack traces locate the map
   stall in the original index's Git subprocess. The client times out after
   15 seconds. [Giving subprocesses a closed stdin](isolated-stdin-map-attempt.json)
   makes that authored-fixture map complete; the observed successful parent
   process takes 4.36 seconds. This single diagnostic does not identify every
   Windows/Git internal cause or establish a performance benchmark.
4. [Corrected qualification](isolated-stdin-checks.json), with
   [parent stdout/stderr and timing](isolated-stdin-launch.json): all 13 checks
   pass, without skips or changing source during the run. The adapter's separate
   index subclass isolates Git stdin and suppresses Windows console creation.
   The original index, selector and ongoing study remain unchanged. Enumeration
   parity is checked for Git-listing and filesystem-fallback paths. Client
   request timeout is now 20 seconds. SDK settings warnings remain in stderr.

The [observed dependency versions](requirements-observed.txt) record the tested
environment. Only MCP itself was pinned before installation; the other versions
were resolved during setup. Source hashes and SDK file hashes appear in the
successful receipt. The saved debug client/server are diagnostic instruments,
not the deployed server or additional model episodes.

## What the checks establish

The adapter preserves the existing three policies on the authored fixture,
returns literal source and hashes, honors its inner UTF-8 byte budget, makes
continuation explicit and invalidates delivered-range state after edits. A
stale expected snapshot is refused. Source is parsed without execution, root
and policy are fixed, and the state tool appears only when explicitly enabled.

Actual SDK calls return one text block with no duplicated structured content.
The receipt separately records the JSON text length and serialized
CallToolResult length. The latter excludes JSON-RPC framing. Neither is a
model-token or dollar measurement. The checks do not prove complete static
relationships, arbitrary concurrency safety, all-platform compatibility or
universal process isolation. Full repository checks are deferred until the
ongoing timed native collection has ended.

## Portable deployment follow-up

The [separate deployment plan](../../navigation_mcp/DEPLOYMENT_CHECKS.md) adds four
passing checks without changing the original seven source-tool modules or
13-check receipt. The [saved result](deployment-checks.json) and
[bounded process record](deployment-launch.json) retain the tested bindings and
runtime output. The packager refuses existing destinations, copies only its
declared modules and returns an isolated startup command. An actual SDK read
succeeds with conflicting `nav`, `source_views`, `experiments` and
`sitecustomize` modules in the target repository and an inherited Python path;
their execution marker remains absent.

These are **17 distinct passing checks** across the original and deployment
qualifications, with zero model calls. A portable import context does not
establish operating-system isolation, native MCP exposure or practical gain.
The current native comparison remains unchanged.

## Instrumented-server follow-up

The [journal plan](../../navigation_mcp/TELEMETRY_CHECKS.md) adds six checks and
repeats the existing 17 because the server entry point and portable module list
changed. The [initial run](telemetry-checks.json) has 22 passes and one failed
assertion: the test compared JSON-decoded ranges (lists) to Python ranges
(tuples). The implementation produced the expected packet; the comparison
needed JSON normalization. The [original test source](telemetry-initial-test.py.txt)
and [process output](telemetry-launch.json) are retained.

Only that test changes. Its [bounded recheck](telemetry-test-correction.json)
passes, with [parent output](telemetry-test-correction-launch.json) retained.
The 22 earlier passes plus this corrected check reconcile all 23 unique IDs;
there are no skips. Earlier server/deployment bytes remain in
[the pre-journal snapshot](pre-telemetry-source/serve.py.txt). No native model
calls occur, and full scientific checks remain deferred during collection.

The journal binds each produced text packet to the selector receipt and detects
modified records, unmatched requests and recording failure. The actual SDK
response matches the external recorded packet. Backend errors are retained;
SDK schema errors happen before this wrapper and require client accounting.
Operation timing excludes journal I/O; complete native time must include it.
A produced packet is not proof of model delivery, and the external path rule
is not an OS sandbox. Those boundaries require separate qualification.

## Native discovery and multiple server instances

The [native preflight](../../navigation_mcp/NATIVE_PREFLIGHT.md) uses an authored
fixture, pinned executable and private ephemeral connection, with no model
turn or global configuration write. Every attempt is retained:

1. [Connection 01](native-probe/connection-01/result.json) stops at initialization.
   The [startup diagnostic](native-config-error.json) identifies incorrectly
   quoted CLI override keys, which created an invalid extra server entry.
2. [Connection 02](native-probe/connection-02/result.json) reaches discovery but
   the probe rejects an additional catalog entry. Later inspection establishes
   that it is explicitly disabled with zero tools; the qualifier is corrected.
3. [Connection 03](native-probe/connection-03/result.json) records an MCP
   handshake failure and no source-tool catalog.
4. [Connection 04](native-probe/connection-04/result.json) retains per-instance
   stderr. One server initializes; another raises `FileExistsError` on the same
   journal. Native inventory and thread setup use distinct server instances in
   this observed flow. The original single-instance SDK checks did not cover it.
5. After the [separate lifecycle correction](../../navigation_mcp/MULTI_INSTANCE_CHECKS.md),
   [all 25 SDK/source checks pass](multi-instance-checks.json), without skips,
   including two concurrent servers with independent journals and ledgers.
   [Connection 05](native-probe/connection-05/result.json) then passes native
   discovery and four direct calls. Three successful packets match the journal;
   one stale-source request fails as expected. All four requests belong to one
   server instance. A second discovery instance records zero source requests.

The successful native probe makes seven whitelisted RPC calls and no
`turn/start` request. It uses client 0.167.0-alpha.3.2, with the executable hash
and local generated schema bound in its result. Both journals lack a graceful
close marker because the probe terminates its owned process tree; every source
request is reconciled before termination. Server stderr and prior source
versions are retained. SDK warnings remain visible. None of these runs is a
coding-model trial or part of the frozen 64 repairs.

The native client received the exact packets; whether a model receives them
without further transformation remains untested. The server was unconfined,
with fixed root and Python import isolation. Server filesystem/network limits,
actor denial of the external journal, adoption and complete repair cost need
their own qualification. No efficacy conclusion follows from compatibility.

## Canary controls for the planned sandbox preflight

Three additional checks ensure that missing, readable and writable files do
not falsely count as access denials. The
[qualification receipt](boundary-probe-qualification.json) binds the probe and
test source. The focused unittest discovery also invokes six packages' custom
discovery hooks, adding 101 existing checks. All
[104 discovered IDs pass](boundary-probe-checks/summary.json), with no skips or
retries; the three target controls are identified separately in that receipt.
This brings the component's distinct checked IDs to 28 across the recorded
environments. It is not an SDK requalification or an OS isolation result.

The [concurrent Windows preflight](../../navigation_mcp/SANDBOX_PREFLIGHT.md)
now passes in [attempt ten](sandbox-probe/concurrent-10/result.json). It records
five simultaneous actor/server inspections and seven native RPCs, including
four source calls, with no model turn. Only the two unconfined positive controls
reach the owned listener. Three successful packets match the active journal;
the fourth request receives the expected stale-source error. The second
inventory server has no requests, and every started request is reconciled.
Journals have no graceful-close marker because cleanup terminates the owned
process tree. All pre-attempt input hashes are unchanged.

The [attempt record](SANDBOX_ATTEMPTS.md) preserves nine failures, including
legacy loopback access, path/Git and platform-environment problems, and the
default SDK event loop's socket-pair stall under network-disabled MXC. A
separate blocking stdio entry point resolves the observed startup stall while
retaining the same source selector, SDK argument models and permissions.
The [36-check qualification](blocking-module-qualification-01/record.json)
includes seven new protocol/independent-client tests. The fixture remains
authored and no model has invoked the tools in these preflights.

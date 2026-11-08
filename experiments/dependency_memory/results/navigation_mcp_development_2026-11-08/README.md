# MCP delivery development qualification

November 8, 2026. **13 checks pass**, including three actual SDK stdio tests,
under Python 3.12.4 and MCP SDK 1.26.0. Zero model calls. This is local transport
and source-contract verification, not native-agent adoption or a practical gain.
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

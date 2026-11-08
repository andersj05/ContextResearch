# Concurrent Windows preflight attempts

November 8, 2026. Zero model turns. These are local implementation checks,
separate from the closed native-tool transfer study and its C80 findings.

## Concurrent 01: actor scratch-path denial

The [first attempt](sandbox-probe/concurrent-01/result.json) stops at its first
actor inspection. Writing the required allowed scratch file raises
`PermissionError`. The requested profile includes `:tmpdir = deny`, while the
probe environment deliberately sets `TMPDIR` to that same source-local scratch
directory. This conflicts with the intended broader source write permission.
The [launch record](isolation-launch-concurrent-01.json) retains the terminal
failure after 80.43 seconds, with no timeout, no native RPC and no model turn.
The owned actor probe closes with exit zero; only the listener's initial
positive control connects. The server and concurrent checks are unperformed.
All source inputs match the retained pre-attempt snapshot.

For the next attempt, replace the dynamic `:tmpdir` denial with a denial of the
explicit broader platform temporary root. Keep the same narrower source,
runtime, tool, private-data and journal entries. This preserves the intended
private scratch permission while denying undeclared temporary paths. Do not
change source-selection code, network policy, canary predicates or qualification
criteria. A new attempt directory and full runtime copy retain the correction's
actual behavior; the first failure remains intact.

## Concurrent 02: no startup response

The [second attempt](sandbox-probe/concurrent-02/result.json) receives neither
a readiness response nor a probe result before its 35-second receive limit.
Both captured actor streams are empty. The parent closes the owned process;
the [launch](isolation-launch-concurrent-02.json) ends after 68.10 seconds,
without reaching its 300-second limit. No server, native RPC or model turn
starts. All source bindings remain unchanged within that attempt.

The cause of the startup stall is not established. The broad temporary-root
denial is a candidate administrative incompatibility, not a demonstrated
SDK or network failure. For a third attempt, keep temporary paths readable,
override the inherited general temporary-write rule to read, and grant write
access explicitly to each role's private scratch directory. Retain the same
declared evaluator/session/other-actor/journal denials and read-only tool/runtime
entries. This conforms to the intended write boundary without requiring the
second attempt's broader ban on reading unrelated temporary files. Preserve
the original timeout and both earlier source versions; rerun all concrete
checks under a fresh attempt identity.

## Concurrent 03: local network access and Git ownership

The [third attempt](sandbox-probe/concurrent-03/result.json) starts the actor
and completes its first inspection. SDK version/import origin, literal source
reading, assigned scratch writing, five read-denial canaries and three
write-denial canaries pass. Git exits 128 with a dubious-ownership diagnostic:
the authored checkout belongs to the host user and the process runs as
`CodexSandboxOffline`. The existing process-scoped safe-directory environment
uses Windows backslashes. The owned listener also accepts `actor-1` despite
the requested network-disabled profile. Both failures remain recorded; no
server, native RPC or model turn starts. The launch ends after 36.32 seconds
without timing out, and all input hashes are unchanged.

For attempt four, normalize only the exact-source safe-directory value to
forward slashes, as in the already qualified coding workflow. Explicitly
select the documented MXC implementation for these processes and include
managed requirements. This is a local capability/behavior test, not a global
sandbox configuration change. Keep network disabled, filesystem restrictions,
loopback checks, concurrent-process criteria and zero-model limits unchanged.
If this implementation is unavailable or fails those checks, retain that
outcome rather than counting the legacy run as qualified. The official
[Windows page](https://learn.chatgpt.com/docs/windows/windows-sandbox), read on
November 8, documents per-command selection and capability failure; it does
not establish this machine's behavior before the test.

## Concurrent 04: MXC starts, read-only Git directory entry fails

The [fourth attempt](sandbox-probe/concurrent-04/result.json) successfully
starts both MXC processes. The actor passes all checks before and after the
server starts. Both processes receive `PermissionError` / Winsock 10013 when
connecting to the owned loopback listener. The server passes SDK imports,
source reads, private-data read denials, tool/runtime/source write denials and
its assigned scratch write. Its Git command alone exits 128: it cannot change
to the source directory, reporting permission denied. The parent closes both
probes; no native MCP RPC or model turn starts. The launch ends after 36.37
seconds with unchanged input bindings. The final positive listener control is
unperformed because the run stops at the failed Git check.

Attempt five keeps the same MXC profiles and qualification predicates. It
passes the source path to Git's `-C` option in forward-slash form. If Git still
fails, it additionally records source directory enumeration and an invocation
with that directory supplied as subprocess `cwd` rather than `-C`. Those
diagnostics do not substitute for the failed required check. No server write
permission or network access is added.

## Concurrent 05: diagnostic isolates Git's directory-switch argument

The [fifth attempt](sandbox-probe/concurrent-05/result.json) retains the same
required Git failure with forward slashes. In the same live read-only server,
Python lists the source directory and `git ls-files` with subprocess `cwd` set
to that directory succeeds, returning both authored tracked files. All other
recorded access predicates pass for both processes. This narrows the observed
failure to the `git -C` invocation in this environment; its OS-internal cause
is not established. The run remains failed, with no native RPC or model turn.

For attempt six, use subprocess `cwd` instead of Git's `-C` in the adapter-only
index and its probe. Preserve Git arguments, enumeration/fallback rules, closed
stdin, timeouts, source policies and filesystem permissions. Add a real-Git
regression check for tracked ignored files, excluded ignored files, untracked
source and unchanged parent working directory. Retain the fifth attempt's
positive diagnostic as development evidence, not as a replacement qualification.

Before attempt six, the first focused invocation of `test_adapter` executes
11 tests: ten pass and the new real-Git assertion fails. Enumeration itself
returns the intended symbols. The assertion incorrectly expects IDs without
their documented `@line` suffix (`example.py:parse` versus
`example.py:parse@7`). The tool invocation's full displayed traceback retains
this error; no standalone raw process log was captured for that invocation.
The corrected test compares each symbol's path and qualified name, leaving
index code and the substantive tracked/ignored expectations unchanged. The
following captured qualification is a new execution, not the original log.

## Concurrent 06: access checks pass, native launcher lacks SystemDrive

The [sixth attempt](sandbox-probe/concurrent-06/result.json) passes all three
recorded actor/server inspections, including read-only Git enumeration and
concurrent source/journal permissions. Native initialization succeeds but
`thread/start` returns RPC error -32603. The retained server-launch stderr
identifies a preparation failure: MXC requires a nonempty Unicode host
`SystemDrive`. The fixed relay's environment allowlist omitted this ordinary
platform variable. No source-tool request or model turn starts. All input
hashes remain unchanged and the owned native/probe processes are closed.

The [captured module qualification](isolation-module-qualification/record.json)
then passes all 29 authored adapter, SDK, deployment, journal and canary tests
with no changed inputs. SDK warnings remain in its original stderr stream.
For attempt seven, add only `SystemDrive` to the relay's ordinary platform
environment allowlist. No credential/environment dump or global configuration
change is introduced; the same access and native packet predicates apply.

## Concurrent 07: launcher also requires LocalAppData

The [seventh attempt](sandbox-probe/concurrent-07/result.json) again passes
the three concrete actor/server inspections, then stops at native thread
startup. Its retained sandbox stderr now identifies missing `LOCALAPPDATA`.
No tool call or model turn occurs; the 37.79-second launch finishes without
timeout and retains unchanged input hashes. The explicit relay allowlist was
too narrow for native Windows sandbox preparation.

For attempt eight, include the ordinary Windows profile-path variables
`LOCALAPPDATA`, `APPDATA`, `USERPROFILE`, `HOMEDRIVE` and `HOMEPATH` alongside
the already retained platform variables. These are directory locations, not
credentials or permission grants. Do not serialize arbitrary inherited
environment values. Source/private-data/network restrictions and every check
remain unchanged.

## Concurrent 08: server begins, native startup still fails

The [eighth attempt](sandbox-probe/concurrent-08/result.json) passes the three
access inspections. The SDK server creates its journal header and emits its
existing Pydantic warning, but the native thread-start RPC fails after the
30-second server startup allowance. No tool request reaches the journal and
no model turn starts. The 67.97-second launch preserves all hashes and closes
its owned processes. The captured stderr does not establish the cause of the
startup stall.

Attempt nine adds a fixed diagnostic entry point around the unchanged server
launcher. Python faulthandler writes thread stacks to the already retained
server stderr at ten-second intervals. This only diagnoses the authored
zero-model preflight; it does not modify permissions, protocol messages,
source selection or the startup allowance. Retain the wrapper and its hash.

## Concurrent 09: event-loop socket-pair stall identified

The [ninth attempt](sandbox-probe/concurrent-09/result.json) retains the same
native startup failure. Its diagnostic stack is in Python 3.12.4
`socket.socketpair` / `accept`, called by the asyncio Windows proactor loop's
initialization through AnyIO and FastMCP. The local Python source confirms this
socket-pair implementation uses a loopback TCP connection. The tested MXC
profile rejects loopback connects; the trace locates the stall, without
claiming a general SDK or provider defect. No tool call or model turn occurs.

Attempt ten uses a separate synchronous stdio entry point with no event loop.
It reuses the pinned SDK's registered tool functions, schemas and argument
models, and MCP wire models. Its supported protocol is initialization, ping,
tool discovery and serial tool calls. It advertises no prompts, resources,
sampling, elicitation, progress or background tasks. A cancellation notification
cannot interrupt a currently executing synchronous call; native process/time
limits remain required. The original asyncio entry point remains the default.
No new dependency or network allowance is introduced.

The [blocking transport qualification](blocking-module-qualification-01/record.json)
passes all 36 tests, including an independent SDK client and seven new checks.
Those cover catalog/source calls, invalid arguments, opt-in state, lifecycle,
malformed/oversized frames and a real source read with socket-pair creation
disabled. The subsequent portable CLI change exposes the same `stdio_loop`
choice; native qualification will exercise the copied blocking implementation.
All earlier failures remain intact.

## Concurrent 10: concrete qualification passes

The [tenth attempt](sandbox-probe/concurrent-10/result.json) passes all five
actor/server inspections, including both profiles after native MCP calls.
Both positive listener controls connect and no sandbox probe does. Native
discovery returns the two intended tools; four direct calls produce three
successful packets and one expected stale-source refusal. Exact successful
responses match the one active server journal and changed-source range state
invalidates correctly. The second inventory instance has zero requests.

All input bindings remain unchanged. The launch finishes in 51.12 seconds
without timeout and its owned processes are terminated. Journals reconcile
every request but lack graceful-close markers. Zero model turns occur. This
qualifies these concrete profiles, authored source and pinned runtime/client;
it does not prove universal isolation, voluntary tool use or repair utility.

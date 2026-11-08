# Source-navigation MCP adapter

Separate development prototype, November 8, 2026. It exposes the existing
source policies directly in an MCP tool catalog. This may reduce the friction
of finding and invoking a command-line helper; practical adoption and repair
benefit remain untested. It is excluded from the frozen
[64-identity transfer study](../native_tool_transfer/PROTOCOL.md).

The server supplies `code_map` and `code_read`. An explicit startup flag adds
the independently developed [shared-state view](../shared_state/README.md) as
`code_state`. Root and policy (`reader`, `cost`, `bundle`) are fixed at startup.
No tool accepts a root or policy override. All source-selection code remains
unchanged. An adapter-only index override gives Git a closed stdin and suppresses
Windows console creation; it preserves the original enumeration/fallback rules.
The frozen index source is not modified.

```powershell
py -3.12 -m venv build/navigation-mcp-runtime
build/navigation-mcp-runtime/Scripts/python.exe -m pip install -r experiments/dependency_memory/navigation_mcp/requirements.txt
build/navigation-mcp-runtime/Scripts/python.exe -m experiments.dependency_memory.navigation_mcp.serve --root PATH --mode bundle
```

This launches a stdio server; a compatible MCP client supplies requests over
stdin and reads responses from stdout. It does not register a server with an
agent, modify global configuration, call a model or start a network listener.
The SDK is optional and pinned to 1.26.0 for this prototype. Runtime dependencies
belong in the separate environment, not any frozen experiment runtime.

For a portable workspace installation, use the separately checked packager:

```powershell
python -m experiments.dependency_memory.navigation_mcp.deployment --destination PATH/.context-tool/source-mcp --repository PATH --python SDK_PYTHON
```

The destination must be new. The current packager copies nine implementation
modules, empty package initializers and a launcher, with a file-hash manifest.
It prints a command/arguments/working-directory object for an MCP client; it
does not register it. The selected Python interpreter must already contain the
SDK. Python `-I` and trusted module aliases prevent the repository or inherited
PYTHONPATH from supplying the standalone import names used by the frozen source
policies. Four [deployment checks](DEPLOYMENT_CHECKS.md), including an actual SDK
read with conflicting repository modules, pass. This is import-path isolation;
native process permissions require separate qualification. The later
journal qualification repeats these deployment checks after adding recording.

For network-disabled Windows MXC use, the server and packager accept
`--stdio-loop blocking`. This serial entry point uses the same registered tools,
SDK argument schemas and wire models without creating an asyncio event loop.
The normal asyncio entry point remains the default. Blocking mode is pinned to
SDK 1.26.0 and supports initialization, ping, discovery and serial tool calls;
it does not advertise resources, prompts, progress or background tasks. A
cancellation notification cannot interrupt a running synchronous call, so the
supervising client must retain process/time limits. See the
[retained startup diagnosis](../results/navigation_mcp_development_2026-11-08/SANDBOX_ATTEMPTS.md).

The [concurrent native check](../results/navigation_mcp_development_2026-11-08/sandbox-probe/concurrent-10/result.json)
passes five actor/server access inspections and four direct source calls with
MXC network disabled. File and network predicates still hold after native
startup; packets match their journal. Thirty-six focused SDK/source/protocol
checks pass. Nine failed preflight attempts and one corrected test assertion
remain retained. These are concrete local checks, not universal isolation or
model adoption. The separate [authored model smoke](../navigation_mcp_smoke/README.md)
is prepared but has no model admission yet.

For an instrumented run, add `--journal ABSOLUTE_PATH_OUTSIDE_SOURCE_ROOT` to
the packager or server startup. The file must be new and its parent must exist.
It retains requests, exact produced packets, selector receipts, state changes
and backend errors. A write failure refuses further recorded operations.
Hash links detect accidental changes; they are not authentication. The caller
must separately enforce OS access to this external evidence path. SDK validation
errors and actual model receipt still require native-client records.

When a client may start multiple server processes, use
`--journal-directory EXISTING_DIRECTORY_OUTSIDE_SOURCE_ROOT` instead. Each
instance receives a unique exclusive journal and keeps its own ledger. The
native client preflight observed separate inventory and thread instances;
sharing one exclusive journal file caused a retained startup failure.

## Source and state contract

Python files are parsed rather than imported. The existing index honors its
documented file limits, ignore rules and symlink exclusions. Static relationships
are incomplete. Each call rebuilds the index. File hashes bind returned content;
reading multiple files is not an atomic filesystem snapshot. An optional
`expected_snapshot` refuses an obsolete index revision.

A process-local ledger records ranges returned by `code_read`, invalidated
when their file hash changes or the file disappears. Calls serialize index,
selection and ledger updates. Ordinary reads are untracked; the ledger is not
proof of what the model remembers. Map signatures and state access lines are
not treated as complete read ranges. A new server process starts an empty ledger.
Source remains recoverable, so this is not an irreversible-memory experiment.

`max_bytes` limits the UTF-8 JSON **text packet**, including its own size field.
MCP and JSON-RPC framing add bytes. The server returns one text content block
without a duplicated `structuredContent` representation. These byte counts are
not model token counts, session cost or dollars. SDK validation/error responses
are outside the successful source-packet byte contract.

## Verification and future comparison

```powershell
python -m unittest experiments.dependency_memory.navigation_mcp.test_adapter -v
build/navigation-mcp-runtime/Scripts/python.exe -m unittest experiments.dependency_memory.navigation_mcp.test_transport -v
```

Core checks exercise source fidelity, unchanged policy outputs, byte limits,
continuations and invalidation. SDK checks use a real subprocess and stdio
client for initialization, discovery, calls, strict input validation and stale
revision refusal. They are skipped when the optional SDK is unavailable;
skips do not establish transport compatibility. No native-agent trial is included.

The [saved qualification](../results/navigation_mcp_development_2026-11-08/README.md)
passes 25 distinct checks across source, SDK, deployment and journal behavior.
It retains a corrected JSON-representation assertion as well as earlier setup failures and stalled
transport attempts. Verification under a restricted Windows sandbox did not
complete. The successful bounded verification used the unconfined environment;
it does not establish compatibility with every sandbox or native client.

The separate [native protocol preflight](NATIVE_PREFLIGHT.md) now verifies
catalog discovery and four direct source calls through the pinned native
client, with no model turn. Three successful packets match their journals and
one stale-source request correctly fails. Multiple server instances are
retained separately. This establishes the tested native connection, while
model adoption, model receipt and OS-sandbox behavior remain untested.

The [next isolation preflight](SANDBOX_PREFLIGHT.md) is implemented but its
Windows execution remains unperformed. Three additional canary controls pass;
the focused discovery command also included 101 existing checks through package
hooks, and all 104 passed. These controls establish neither OS enforcement nor
concurrent profile compatibility. The probe keeps actor/server processes alive
together and repeats their checks after native MCP calls. It waits for the
closed allocation's replays and repository verification before changing native
Windows access profiles. It adds no coding-model allocation.

A future delivery comparison should hold source policies, tool descriptions,
source budgets, ordinary tools and tasks fixed as closely as the interfaces
allow, declaring the remaining prompt/schema differences. Compare optional
CLI availability, optional MCP availability and ordinary tools. Keep nonusers
in primary outcomes, charge startup/schema/context/tool overhead, and record
actual calls. Add `code_state` only in a separately named treatment. Do not
attribute a repair gain to the source selector when only delivery changed.

Also align or disclose returned-range state access: the existing CLI keeps a
workspace file, while this prototype uses process memory. A source-view
randomization after the first eligible read is a separate proposed calibration
design, described in the [research note](../../../research/NATIVE_TOOL_TRANSFER_DESIGN_2026-11-08.md).
It would study readers, while the availability comparison retains all tasks.

## Primary references

On November 8, 2026, the official
[Codex MCP documentation](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)
documents local stdio servers and startup command/arguments/working directory.
The pinned [SDK README](https://github.com/modelcontextprotocol/python-sdk/blob/v1.26.0/README.md)
documents FastMCP, direct `CallToolResult` responses and client sessions. The
[decorator implementation](https://github.com/modelcontextprotocol/python-sdk/blob/v1.26.0/src/mcp/server/fastmcp/server.py)
confirms tool annotations and `structured_output=False`. Documentation review
and an SDK client test do not establish behavior of a native agent session.

The blocking transport follows the bounded stdio, initialization and tool-call
sections of the MCP specification, read November 8
[@mcp-stdio-spec2025; @mcp-lifecycle-spec2025; @mcp-tools-spec2025]. Its independent
client tests cover the supported subset; they are not universal conformance.

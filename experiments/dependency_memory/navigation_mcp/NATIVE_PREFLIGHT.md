# Native MCP protocol preflight without inference

November 8, 2026. Written before attempting the native client connection.
This is a local compatibility check, not a repair episode or model allocation.
Zero `turn/start` requests and zero model generations are allowed. Use an
authored fixture, fresh exclusive attempt directory and retained output for
every attempt. Do not change the active 64-identity comparison or global config.

The [official MCP guide](https://learn.chatgpt.com/docs/extend/mcp?surface=cli),
read November 8, documents stdio startup configuration and required-server
readiness. The [app-server guide](https://learn.chatgpt.com/docs/app-server)
documents native MCP discovery and direct tool calls. Use the installed
client's generated schema to check the actual parameters; current web docs
alone do not establish compatibility with the pinned installed executable.

Pin the native executable, generated local schema, Python/SDK runtime and
source-tool files. Start a private stdio app-server with per-process overrides:
disable apps, plugins, memories, delegation, browsing, inherited instructions
and other configured MCP servers. The source server is required and exposes
only the two existing source tools. An ephemeral empty thread may be created
to obtain the native MCP connection; do not start a model turn. No personal
configuration, credentials, API key or persistent user chat is changed.

Through the native client, list the catalog and invoke `code_map` and `code_read`.
Check exact source, one response representation and packet/journal equality.
After editing the authored fixture, the stale snapshot must fail; a current
read must succeed and report invalidation. Retain backend errors and failed
attempts. Deny unexpected server requests; do not supply credentials or approvals.
Close only the owned process tree. Save source bindings and the exact RPC method
list so absence of a model-turn request is auditable.

Bound each attempt to 120 seconds and no more than 12 RPC requests. Initial
qualification runs the server in the ordinary unconfined process environment.
Its fixed source root and Python isolation are not an OS sandbox. A later,
separate check must qualify server filesystem/network permissions and actor
denial of the external journal before any native efficacy allocation.

Native catalog discovery/direct invocation would establish client compatibility.
It would not show that a model sees the whole packet, chooses the tool, repairs
code more effectively or pays lower complete cost. Those remain experimental
questions. Startup and recording overhead belong in subsequent cost accounting.

# Isolated source-server preflight plan

November 8, 2026. Unperformed follow-up to the successful native connection
check. Zero model turns are allocated. Do not run this while the current
64-identity collection has an admitted, unfinished coding episode: changing
Windows sandbox access rules can affect paths used by other native processes.

The server's fixed root and isolated Python imports are useful boundaries, but
the successful connection check ran unconfined. A subsequent repair experiment
must control both the coding actor and the source-server process. In particular,
the server invokes Git for enumeration; describing it as a parser does not
prove that every subprocess or repository configuration is harmless.

Prepare a dedicated temporary root with separate source, runtime and journal
directories. Copy the declared source-tool modules and the already qualified
SDK runtime, retaining hashes and checking actual imported versions. Keep the
research checkout and evaluator files outside this root. Do not modify global
Codex configuration or the active experiment runtime.

Use per-process native permission profiles. The actor can edit its authored
source fixture but cannot read the journal, research checkout, evaluator canary,
saved sessions or other actors. The source server can read its fixture/runtime
and write only its assigned journal directory among the external evidence
paths. Deny its access to the same research, evaluator and session files and
disable network access. Keep SDK operation and journal paths explicit.

Before a native MCP connection, execute concrete probes under each profile:
source reading, required Python imports, Git enumeration, journal access where
allowed, and rejected access to evaluator/session/other-actor canaries. Include
a local loopback network test with an owned listener to verify the intended
network boundary without contacting an external service. Record actual denials,
not only requested configuration. Stop on unexpected access or failed runtime
imports; retain each attempt and any administrative correction.

Keep the actor and server probe processes alive together. Repeat both sets of
checks after the second profile starts and after native MCP startup. Actor
journal denial and server journal writes must coexist; server source-write
denial and actor source writes must also coexist. Checking the profiles only
one at a time would miss interference from shared Windows sandbox identities
or filesystem rules. No claim about that interference is made before testing.
Use harmless existing canaries; missing files do not count as denied reads.
The owned loopback listener must pass unconfined positive controls before and
after the sandbox checks, with accepted connections recorded separately.

Implementation qualification starts with three offline positive controls:
a missing file, a readable canary and a writable canary must never be reported
as an enforced denial. The persistent probe is copied with the trusted tool
code. A fixed parent relay captures the sandbox launcher's stderr; it performs
no source analysis. The actual source server runs as its sandboxed child.
Each attempt uses a new directory, retains source/plan/runtime hashes and
executes at most twelve native RPCs from the zero-inference allowlist. The
parent launch has a 300-second deadline and stops only its owned process tree.

Then start the portable MCP server through the tested native sandbox command.
Repeat native discovery, exact packet/journal matching, a stale-source refusal
and current-source invalidation without a model turn. Qualify every server
instance, preserving separate journals and range ledgers. Record parent and
child commands, pinned executable/runtime/source hashes and process cleanup.

These probes establish only the concrete tested boundaries. They do not prove
universal OS isolation or model adoption. A coding comparison still needs a
separate frozen task population, model revision, call/episode budget, cost
accounting, information-access contract and unchanged analysis before admission.

Bounded official reading on November 8: the
[permission profile documentation](https://learn.chatgpt.com/docs/permissions)
distinguishes local-command policy from MCP-server control and describes path
precedence. The [Windows sandbox documentation](https://learn.chatgpt.com/docs/windows/windows-sandbox)
describes the selected legacy elevated fallback. The
[CLI reference](https://learn.chatgpt.com/docs/cli/reference) documents the sandbox
helper. These pages guide the proposed probes; their descriptions do not replace
observed checks of this pinned local client.

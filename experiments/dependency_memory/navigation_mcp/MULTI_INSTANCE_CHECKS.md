# Multiple MCP server instances

November 8, 2026. The fourth zero-inference native preflight records two server
processes: one initializes and answers `ListTools`; another fails because the
same exclusive journal file already exists. The earlier SDK check used one
server process. Its success did not qualify this native lifecycle.

Keep the exclusive-file option for a single owned instance. Add an external
journal directory option that creates a unique, exclusively opened file per
server process, recording its instance identifier and PID. Each server retains
its own source-range ledger. Do not merge those ledgers or silently append
different processes to one sequence. Keep original source and every failed
native attempt. The running CLI comparison remains unchanged; no models run.

Before repeating native discovery, check two independent SDK server processes
using one journal directory: both must read the same source, keep separate
ledgers, produce separately valid journals and leave no unmatched requests.
Repeat the current 23 source/SDK/deployment/journal checks because three
implementation files change. Preserve results under new names. A direct
native check must identify every instance and match its four source requests
(three successful responses and one stale-source error) to one thread's server.
Discovery-only instances remain visible with zero source requests.

This corrects local lifecycle compatibility. It does not establish voluntary
adoption, model receipt, source optimization, OS isolation or repair gain.

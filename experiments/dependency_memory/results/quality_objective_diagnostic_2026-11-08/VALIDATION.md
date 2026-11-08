# Offline verification reconciliation

November 8, 2026. The
[original offline allocation](verification/offline-suite/summary.json) covers
1,443 identities across 161 modules: 1,391 pass, 43 skip and nine error. Its
all-pass flag remains false. All four newly added diagnostic tests pass.

Eight errors are local dashboard fixtures denied a connection to their own
`127.0.0.1` listener in the workspace sandbox. One scripted pilot test fails a
Windows file replacement with WinError 5; its OS-level cause is unestablished.
The [plan declared before execution](RECHECK_PLAN.md) permits exactly one
unchanged execution of these nine IDs outside that sandbox. The
[recheck](verification/unchanged-recheck/record.json) passes all nine in 2.62
seconds with unchanged source bindings. It uses scripted clients and owned
loopback only; it makes no model call and does not retry the blocked MCP smoke.

Supplemental coverage is 1,400 passing identities and 43 skips. Keep the
original nine errors alongside those passing rechecks. The 43 skips comprise
14 Docker-dependent tests, 16 repair-witness tests needing their selected
runtime, and 13 MCP SDK tests. The unchanged MCP source separately passed those
SDK-dependent checks in the earlier
[39-test qualification](../navigation_mcp_smoke_2026-11-08/verification/sdk/record.json).

All 647 retained suite files are byte-verified in the
[copy manifest](verification/suite-copy-manifest.json). Original embedded paths
remain unchanged. New source code remained unchanged throughout the suite.

The [independent diagnostic audit](audit.json) verifies the 32-request partition,
64 alternative source packets, exact byte budgets and 5,409 original archive
source lines. Historical reader timing fields are explicit replay metadata;
newly measured diagnostic timings remain separate. The original 16 metadata
reconstruction failures and their declared continuation remain saved.

The [full scientific validator](verification/full/record.json) passes all 266
check categories with no errors and unchanged implementation bindings. The
[paper build](verification/paper/record.json) passes and resolves all 50 manuscript
citations. Final catalog/navigation checks and evidence-hash reconciliation are
recorded in `validation.json` before the milestone commit. The MCP model smoke
remains unadmitted pending explicit approval of its code/data egress.

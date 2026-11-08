# Declared verification recheck, before execution

November 8, 2026. The original offline allocation is still running. Two finished
modules have nine errors: all eight `inspectable_repair.test_server.DashboardTests`
identities fail connecting to their own `127.0.0.1` HTTP listener with WinError
10013, and
`test_development_pilot.DevelopmentPilotTests.test_budget_reservation_and_failed_attempts_do_not_retry`
fails replacing `requests.part` with `requests.jsonl` with WinError 5. That
file-access error's operating-system cause is unestablished. The tests use
scripted fixture clients, not model services.

After the original allocation finishes, permit one unchanged execution of
exactly these nine IDs in a fresh temporary workspace, outside the workspace
sandbox so the owned loopback HTTP fixture can operate. Bind the original
allocation, two module results/logs, historical test/fixture source and this
plan before execution. Do not retry a completed passing or skipped identity.
The original suite's all-pass flag remains false. An unexpected additional
failure needs separate inspection, not inclusion in this recheck automatically.

The outer process limit is 180 seconds. Save exact commands, output, terminal
test outcomes and before/after source hashes. A second failure is retained and
requires diagnosis. This local fixture check does not invoke a model, transmit
source to an external provider, or authorize/retry the blocked MCP model smoke.

# Proposed compatibility continuation

November 16, 2026. **Offline preparation only; new admission not authorized.**

The first authored smoke identity was admitted once and exited before any model
events with `invalid transport in mcp_servers.node_repl`. Retain its empty patch,
unknown usage, failed grade and replay. Never relabel it unadmitted or retry it.

The installed CLI ignores the user configuration for `exec`, leaving the old
inherited-server `enabled=false` overrides as incomplete transport tables.
The configuration-only diagnostic shows a newly named partial disabled table
fails while a complete disabled table passes. Correct every disabled table to
contain `enabled=false` and a non-executing placeholder command. The intended
source server, tool catalog, source policy and access restrictions stay unchanged.
This is a client-configuration compatibility correction, not a selector change.

Prepare a fresh `authored-required-mcp-02` identity and fixture, with separate
runtime, empty journals, full actor/server probes and exact native MCP catalog
qualification. Freeze its concrete payload before requesting admission. Its
proposed limit is one 300-second native gpt-5.6-luna low-effort subscription run.
No retries and no API fallback. Approval would increase the declared maximum
combined smoke/efficacy process-time envelope from 645 to **650 minutes**;
the original failed launch used 0.101 seconds and has no reported token usage.

The original 64 efficacy identities, their 600-second limits and all success
criteria remain unchanged. Adoption of the separate
[Boltons public-test proposal](../../results/mcp_policy_transfer_launch_2026-11-16/PUBLIC_TEST_AMENDMENT_PROPOSAL.md)
is also needed before their final launch freeze. A successful fresh smoke cannot
waive that task-access gate. Any correction to unadmitted efficacy commands and
prompts must receive fresh bindings and affected qualification before launch.

The preparation module deliberately exposes only `prepare` and `freeze`; it
does not admit or run the proposed identity. Existing model authorization covers
the original allocation, while this additional smoke identity and public-test
contract deviation remain explicit prospective decisions.

# One continuation after the math pilot account-read interruption

October 16, 2026. The original math-v1 phase stopped after four admissions:
three received replies for paths-L1-01 and one unknown initial admission for
subsets-L1-01. The latter failed at account/read with RPC -32603 before the
generating call. Preserve its conservative unknown status and reservation;
never retry it. The first task was wrong in all three conditions. These
outcomes were inspected before this amendment.

To complete the user's requested benchmark testing, permit one separately
frozen phase containing exactly the 22 tasks that were never admitted. A fresh
matching subscription preflight and all six loopback probes must pass first.
No initial or repair identity from the original phase may be sent again.
The task text, order among remaining tasks, model, effort, grading and access
contract are unchanged. Removing the first two tasks preserves the alternating
arm-order parity. There is no task selection based on model correctness.

The new phase is capped at 66 admissions; with the four original admissions,
the maximum is 70, within the original 72 ceiling. One worker; no retries.
Any further unknown stops this continuation. No recursive continuation is
authorized by this amendment. Authentication, allowance or isolation failures
remain stops. No API credentials or billing are used.

The [original protocol](PROTOCOL_MATH.md) supplies all other conditions.
Archive and bind the parent manifest, journal and receipts to the new phase.
Verify them before freezing; require current source and parent evidence to
match those hashes at dispatch. Completed or interrupted tasks are excluded
by admission identity, never by outcome. Reject a parent with unfinished
eligible repair arms rather than silently dropping them.

Display the two phases separately in the dashboard, with the continuation
scope visible. The result report combines disjoint task identities and keeps
the one missing original answer explicit: accuracy among received initials
and worst/best completion bounds over all 24 planned tasks. Summarize usage
across both phases without charging unknown usage as zero. Initial accuracy
and repair results remain descriptive development observations. No evidence
is overwritten, no interrupted request repeated, and no problem redesigned.

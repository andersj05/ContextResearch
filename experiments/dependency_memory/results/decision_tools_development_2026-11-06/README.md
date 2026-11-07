# Decision-tool development records

New tool engineering under the ongoing user goal. No native coding outcome or
practical gain is established by these records. Earlier studies remain frozen.

The source-bundle tool preserves full requested definitions while selecting
support. The diagnostic planner uses explicitly supplied priors, observation
predictions, costs and repair losses; its mathematical output is conditional on
that model. See the [tool guide](../../decision_tools/README.md) and
[development protocol](../../decision_tools/PROTOCOL.md).

Initial focused verification: 12 source-reader checks and 12 planner tests pass.
The initial source-test setup used the host sandbox's temporary folder and met
permission errors before test bodies ran. It was changed to isolated temporary
directories inside the writable checkout. No scientific coding episode was
launched or repeated. Full repository validation and old-request source
diagnostics are still required before a new native allocation.

Each later diagnostic revision uses a new output directory and preserves its
bound plan and outputs. Replayed old requests are development observations,
not fresh tasks or counterfactual coding results.

## Source exposure diagnostics

[Revision one](source-v1/report.json) and [revision two](source-v2/report.json)
reproduce all 32 original baseline packets. The new controller selects support
on 30/32 original full requests, including public tests on 15; two oversized
requests retain bounded fallbacks. It returns complete requested source on 30
requests versus 23 for the old reader. All raw-source and serialized-budget
checks pass. Both quality-versus-reader and quality-versus-cost source differ
on 30 requests. Summed response bytes are reader 401,497, bundle 432,028 and
cost-only 334,520. The bundle is about 7.6% larger, not a token-savings result.
No new model trajectory, repair outcome or practical gain follows.

Revision two adds consistent explicit support-disable semantics in the reader
control and saves implementation copies before the diagnostic. Revision one
has exact post-run copies checked against its pre-run bindings. Original plans,
outputs and source snapshots remain unchanged. [Revised focused verification](revised_checks/record.json)
records 25 passing tests, including the additional interface check. Full
repository checks remain pending.

# Analysis and interface notes

These notes concern analysis and a separate convenience interface. The frozen
controller, evaluation prompts, grading code, schedule and 70 manifest bindings
remain unchanged.

## Prompt-file line endings

The first partial accounting audit, after nine completed episodes, compared raw
saved prompt-file hashes with the stdin-text hashes in the manifest. Windows
text-file writing stores CRLF, while the frozen runner sends the original UTF-8
LF string to Codex stdin. The raw-file comparison therefore flagged all nine.
Inspection verified that normalized saved text and admission hashes exactly
match the frozen prompt hashes. The auditor now records both the raw file hash
and the transmitted-text hash. Original prompt files are unchanged.

The initial audit is preserved as [accounting_progress_initial.json](accounting_progress_initial.json).
The corrected completed-episode check passed all nine identities, usage totals,
grades, helper modes and source bindings. All 19 captured output packets matched their
receipts, and all nine initial reads preceded production edits. This was an
auditor format issue resolved during the next active episode, not a change to
the experiment or a reason to rerun an admitted identity.

## Later command adapter

Eight of the first nine episodes placed `--max-bytes` after `read` and received
an argument error; one also used an incorrect symbol ID. Those failures and
their episode costs remain in the evidence. A separate
[command adapter](../../../../scripts/context_reader.py) now accepts global
options on either side of the subcommand and delegates to the frozen controller.
Four offline checks cover equivalent source/policy output, option values,
option termination and error propagation.

The adapter was developed after observing those errors. It is not copied into
evaluation workspaces, does not change any selected source policy, and has no
new live-agent outcome evidence. Its tests are separate from the sixteen checks
available before the allocation was frozen.

## Post hoc menu replay

[replay_controller_choices.py](../../../../scripts/replay_controller_choices.py)
compares all three policies on each observed initial request with its original
roots, question and byte allowance. Eligibility requires an intact visible
packet, a parseable request and a source snapshot matching the pinned base.
The actual source ranges and their hashes must reproduce before the other menu
outputs are interpreted. Ineligible requests remain listed with reasons.

Packet matching refers to the CLI's saved command output. It does not independently
verify the exact model-side presentation or retention of that output. The audit
field `visible_full_packet_matches` uses this narrower captured-output meaning.

These are deterministic source-view diagnostics. They do not rerun a model,
predict how a different view would change a repair, or replace the prospective
whole-episode comparison. The final result must distinguish identical views,
cost-based choices, and cases where the size constraints leave only one feasible
option. Reader-internal times also exclude shell, interpreter and sandbox startup.

The initial six-request development replay checked source ranges. The final
replay also reconstructs the actor's exact index metadata, including filesystem
enumeration and the recorded index timing field, because the envelope length
can affect the byte objective and feasibility. The initial diagnostic remains
in [choice_replay_initial.json](choice_replay_initial.json). The final
[choice_replay.json](choice_replay.json) reproduces all 24 actual packet hashes,
candidate scores and source ranges. Fixed and adaptive source agrees on 19/24
requests, including five of the eight actual adaptive requests.

## Final verification and observed environment

All 24 production changes independently reproduce 18,678 trusted case outcomes:
17,566 passed, 11 failed and 1,101 skipped. All 49 captured helper responses
match their receipts and every initial read precedes production edits. The
final accounting and replay audits pass all 70 source/evidence bindings.

Nineteen failed helper commands remain charged: 17 option-position errors, one
unknown symbol and one out-of-range continuation. Fourteen episodes also log
failed Git inspections reporting that the actor directory is not a repository.
The helper's recorded enumeration is the filesystem fallback. Source snapshots,
patch collection and trusted grading remain independent of those failed Git
commands. This is an observed limitation of the study environment, not a claim
about all native Codex installations.

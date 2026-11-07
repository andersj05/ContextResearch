# Administrative continuation after workspace-access failure

Recorded November 5, 2026, before the remaining twelve admissions. This changes
the checkout preparation procedure, not the model, tasks, prompts, helper,
grading, order, time ceiling, or total allocation of fifteen episodes.

The initial boltons/native episode produced a patch. Both boltons treatment
episodes reported access denied for their entire working directory and made no
changes. These are infrastructure failures, not evidence that context selection
causes worse repairs. They remain in the all-attempt record and are not retried.
Consequently only the other four tasks can supply an unobstructed paired coding
comparison. The native boltons run also reported sandbox temporary-directory
test errors; the separate trusted grader passed all 525 tests.

The admission controller was stopped while the third child was finishing, so
that no fourth episode could start unchecked. The child's JSON stream contains
a completed model turn and usage, but its exact process exit status and client
wall time were not recovered. Both remain missing. The final event file's write
time is retained as an observation, not substituted for precise client timing.
The child was confirmed no longer running before artifact reconciliation.

Read-only ACL inspection found a persistent deny-read entry on the blocked
checkout for CodexSandboxUsers. The first preflight had tested one fixture,
not sequential transitions among all episode directories. Current upstream
[deny-read state code](https://github.com/openai/codex/blob/main/codex-rs/windows-sandbox-rs/src/deny_read_state.rs)
explains that ACLs persist between commands and are reconciled using bookkeeping.
This supports the diagnosis but is not a verified mapping of that source revision
to the installed executable. No global ACL, account, sandbox state, or policy is
manually weakened or reset.

For each **never-admitted** episode, the continuation controller archives its
prepared disposable checkout inside the existing denied grading directory, then
copies the same file bytes into a fresh directory at the original frozen path.
The prior directory and ACLs are preserved. A snapshot equality check runs before
any model call. An offline command under the same elevated permissions profile
then checks workspace read/write, pytest import, and denial of four concrete
evaluator/cross-episode targets. Failure stops before admission. Every probe is
saved. The first such probe passed for dev4/native.

The original frozen package is unchanged. The new controller is separately
hash-bound in [continuation_manifest.json](continuation_manifest.json). It resumes
only identities without an admission directory, and never replaces an attempted
identity. There are no additional calibration model calls. The original three
infrastructure smokes and all three boltons admissions remain fully accounted.

This continuation is within the user's existing authorization to build and run
the five-task development pilot. It does not authorize a new cohort or additional
samples. All scientific conclusions must disclose this intervention and the
lost boltons comparison.

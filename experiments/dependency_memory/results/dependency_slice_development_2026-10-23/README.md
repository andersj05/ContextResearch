# Source-context development checks — October 23, 2026

**Zero model generations.** These checks precede the new source-context study
and do not establish model quality, token cost or practical benefit.

The [initial selector](initial_selector.py), hash-bound in its
[profile](initial_applicability_profile.json), trimmed at least 30% of source
bytes for only **71/1,790** public function contexts in 386 tracked repository
implementation files <=32768 UTF-8 bytes. It fell back too often on relative
imports and module initialization. This failed prototype is preserved.

The revised file-local selector retains imports and initialization, plus local
definitions referenced by retained initialization. On the same frozen file/root
basis at revision `6f9263fe16a74c368028e04d57d8c349e94dccc7`, its
[profile](revised_applicability_profile.json) reaches **556/1,790** contexts with
at least 30% byte reduction. Imported implementations are not retrieved; no
general Python correctness/security guarantee follows. Related functions are
not independent trials. A source-byte profile is not a token, price or quality
measurement. The [profiler](../../../../scripts/profile_source_context.py)
records source/selector hashes and every file/function result.

Fourteen focused checks cover transitive/cyclic references, preserved imports
and initialization, revision and dynamic fallback, source-only input masks,
evaluator-secret exclusion, exact reference patch reconstruction, unchanged
out-of-scope functions, invalid-patch rejection, unknown/no-resend accounting,
the independent zero-event harm-bound formula, missing metering, cache-only
false improvements, bounded input grouping and a failure in a later group.

## Local grader recovery

The installed Docker engine was initially stopped. A task-started Desktop
instance failed on a stale zero-byte AF_UNIX reparse entry in `Docker/run`.
Ordinary inspection and per-entry rename failed with Windows error 1920.
Native directory metadata identified tag `0x80000023`; the containing directory
had only three zero-byte runtime entries. It was preserved as
`%LOCALAPPDATA%/Docker/run.stale-context-tests-20261023`.

The next startup exposed the same error for
`%LOCALAPPDATA%/docker-secrets-engine/engine.sock`. Fresh inspection confirmed
only one zero-byte reparse endpoint in each affected directory. Only Desktop
processes started by this task were stopped; both socket-only directories were
renamed to backups (`run.stale-context-tests-20261023-2` and
`docker-secrets-engine.stale-context-tests-20261023`), then Desktop restarted.
No VM disks, images, containers, volumes, secret-store files, settings, WSL
registrations or unrelated processes were moved/deleted/reset. The engine
subsequently executed the pinned grader; its input-size check then exposed
the separate preparation issue recorded below.

The local startup shape matches [Docker's issue discussion](https://github.com/docker/desktop-feedback/issues/460).
That report is troubleshooting evidence, not a guarantee of recovery on other
machines. Actual runtime readiness is established by the local pinned-image
audit and executions, not by catalog/process presence or a timed-out probe.

## Pre-live suite-size correction

The first prepared 144-task bundle hit the inherited 131072-byte suite input
limit. Seventy-one suites exceeded it; the largest was 143122 bytes, while the
largest single case was 7290 bytes. **No model identity was admitted.**
The [replacement bundle](../dependency_slice_v2_2026-10-23/README.md) preserves
the exact frozen task list and all 24 checks. A bounded wrapper groups inputs
contiguously before applying the inherited isolated checker. Container state
is shared within each group and reset between groups. No test is silently
dropped, and both conditions use the identical grouping. The first bundle's
manifest and source snapshots stay unchanged.

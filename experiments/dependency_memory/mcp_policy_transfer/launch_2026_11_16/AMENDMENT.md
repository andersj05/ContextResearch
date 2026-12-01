# Authorized execution preparation, November 16, 2026

The user explicitly requests completion of offline preparation, rebuilding the
smoke environment, runner, analysis and prompts, and authorizes all model runs.
This covers the frozen 64 efficacy identities and separate single 300-second
authored smoke via the native OpenAI Codex subscription route, including the
declared public task source and inspectable helper code. No further user
confirmation is required by the earlier preparation-only language. Technical
qualification and any actual tool-enforced approval still apply.

Preserve the [design](../design_2026-11-16/PROTOCOL.md), all thresholds, task
identities and source policies. The previous smoke was rejected before process
creation with zero admissions; rebuilding its never-admitted identity is not a
model retry. Preserve that rejection and missing-file audit. New smoke outputs
go to a separate result directory; never overwrite historical manifests.

The execution adapter uses newly staged paths outside the research checkout and the
currently installed client's measured executable hash. Current model/effort and
subscription availability must pass a no-generation catalog check. Requalify
all actor/server access under that client. No model substitution, API fallback,
relaxation of access rules or model launch on a failed gate is authorized here.

The old workflow is reused through explicit process-local path/client-pin
overrides only. These are compatibility changes, not source-selector changes.
New adapter source and runtime assets must be included in the final manifest.
The 640-minute efficacy and five-minute smoke limits are process-timeout budgets;
process cleanup, preparation and independent grading are additional measured work.

The first reconstruction under build/ passed initial actor/server access probes
but its native client failed initialization because inherited project MCP
configuration produced `invalid transport in mcp_servers.contextresearch_sources`.
Preserve smoke-rebuild as a failed zero-model preparation. Stage the next attempt
under LocalAppData/ContextResearch/pilot-20261116, outside research-project config
discovery, with separate smoke-rebuild-02 receipts. Access denial requirements
and the intended MCP catalog are unchanged and must be rechecked.

The historical task runtime contained mostly empty package directories, despite
its launcher and recorded version inventory remaining present. A clone and
pywin32-only repair did not restore PyYAML/packaging. Retain those failed controls
and the interrupted old-runtime qualification. Build task-runtime-v2 from the
exact saved package versions; the installed inventory matches every pinned
version, including pip. No original runtime is modified.

The restored Markdown public and reference controls reproduce their saved counts.
Its augmented base exceeded the old 240-second local watchdog while full offline
validation was running concurrently. Preserve that timeout. Before any model
admission, set the qualification/trusted-grading watchdog to 900 seconds and
recheck only failed controls in a separate attempt. Tests, grade predicates and
the 600-second agent limit are unchanged. This is additional evaluator time,
not an actor-budget extension or a new performance acceptance criterion.

Restored pytest controls initially failed while looking above the allowed source
root for configuration. Pin pytest's existing local pyproject.toml, rootdir and
confcutdir explicitly to that checkout. That alone was insufficient: nested
staging had denied even stat access to the actor's own container directory,
unlike the original smoke's direct-child layout. Permit read access to that
single own container, retaining the more-specific private/evaluator/journal
denials and denial of every other workspace. Recheck canaries before launch.
Preserve both collection-failure attempts and rerun affected controls separately.

The Boltons public control then stalls inside the standard-library Windows
`socket.socketpair()` implementation. An eight-second faulthandler diagnostic
under the exact qualified actor profile confirms blocking `accept()` after its
local TCP connection is denied. Preserve the diagnostic and interrupted control;
do not spend repeated 900-second controls on the same known incompatibility.
Complete unaffected Cachetools controls separately. No public cases are removed,
no network access is granted, and the 64-run executable freeze remains blocked.
The independently qualified authored smoke remains eligible for its one authorized
admission after repository verification. A passing smoke cannot waive this real-task
public-test gate.

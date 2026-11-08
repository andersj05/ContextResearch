# Public task intake fixed before search

November 8, 2026. Zero model calls. This fixes discovery and qualification for the
[prospective comparison](PROTOCOL.md), whose admissions remain separately gated.

Repository order is Python-Markdown/markdown, python-humanize/humanize,
mahmoud/boltons, tkem/cachetools, pypa/tomli, then lepture/mistune. The first two
are intended novel-repository candidates; check the retained prior-cohort
inventory rather than assuming novelty. Do not select based on source-tool
scores, predicted agent success or prior native outcomes on the candidate.

For each repository, in order, query merged PRs containing `fix` in title/body,
created before November 8, 2026, sorted by creation descending, at most 20
results. Keep the exact query and connector response. Process returned candidates
in that order. If fewer than two qualify, additionally query merged PRs containing
`bug` with the same limit/order and deduplicate. If still insufficient, inspect
at most 20 most recently created merged PRs without a keyword. A tool/connector
failure can be retried through a read-only public GitHub interface with the same
query and limits; retain the failed attempt and do not broaden selection silently.

Exclude every task/PR already used or selected in the five preceding native
coding cohorts, including the stopped C80 study's never-admitted tasks and saved
intake alternatives. Record the input paths/hashes and prior IDs before querying.
Only public merged bug fixes with identifiable source/reference commits and
executable regressions are eligible. Exclude feature-only changes, docs-only
changes, unmerged PRs and mixed changes whose target behavior cannot be isolated
without inventing an upstream outcome. Preserve upstream IDs and timestamps.

A candidate needs Python source feasible under a declared local runtime, bounded
source acquisition (25 MB compressed, 128 MB extracted, at most 25,000 archive
entries), and no required external service or live network for the chosen trusted
suite. Do not execute repository setup/install hooks just to inspect metadata.
Dependency installation must be pinned and reviewed separately. Handle any
internal archive links explicitly; reject traversal or undeclared special files.

For each screened candidate record public-base, augmented-base and upstream-
repair grades; the target regression must fail as a test assertion/behavioral
error, not collection, missing dependency or unrelated platform failure. Preserve
the full feasible project suite. List any optional/platform/stress/network
exclusions and why they do not remove the requested behavior before qualification.
Do not weaken failing tests or patch unrelated production behavior to make a
candidate eligible. Retain every unsuccessful qualification attempt.

Describe whether the prompted behavior requires reconciling distinct definitions,
modules or stateful calls, with source evidence and uncertainty. A multi-file diff
alone is insufficient. This classification does not require that the frozen
selector discovers the relationship. No selectors or coding models run during
intake. Record potential common repair families or duplicate regressions.

Retain up to four qualified candidates per repository in discovery order. The
selected cohort is the lexicographically earliest ordered set of eight qualified
candidates satisfying: at least four repositories, at most two per repository,
at least two repositories absent from the prior cohort inventory, and at least
four dependency-bearing tasks. This permits a later qualified dependency-bearing
candidate to meet the explicit quota without selecting on agent performance.
Once a feasible cohort exists using the processed repository prefix, stop intake;
do not inspect later repositories for a more favorable set.

If the bounded search cannot supply a qualified cohort, stop before model
admission and record the shortfall. A broader search or changed population needs
a new prospective amendment, preserving all original queries and decisions.
The source controller/quality weight stay frozen. Prompts state behavior and
public test instructions, without edit hints, upstream patch links or hidden
regressions. Final prompts and exact tasks are frozen only after qualification.

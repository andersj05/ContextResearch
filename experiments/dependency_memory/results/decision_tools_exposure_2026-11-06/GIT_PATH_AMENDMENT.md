# Pre-admission Git path correction

November 6 local / November 7 UTC, 2026. No model identity has been admitted.
The original [bundle preflight](sandbox/bundle.json) passes source-import,
spawned-worker, workspace-write and canary-denial checks but fails Git ownership
validation. The native sandbox receives an exact-directory safe.directory value
with Windows backslashes. The [diagnostic](sandbox/bundle-git-diagnostic.json)
shows ordinary Git fails while an explicit forward-slash command-scope value
passes. The [normalized control](sandbox/bundle-git-normalized-control.json)
then passes ordinary Git with the same forward-slash value supplied through the
declared environment and configuration.

Apply only this normalization through a separately bound resume adapter. Keep
the original runner, manifest, fixtures, prompts, helper implementations,
budgets, grading and all failed controls unchanged. Reuse the original unadmitted
bundle workspace only after verifying its complete source snapshot and helper
hashes against the frozen installation. Every full sandbox probe is repeated
under a new filename before admission. No model retry or extra identity is
authorized, and no global Git configuration is changed.

The native client itself appends additional workspace trust entries; the local
control records them. Our correction adds no wildcard entry and makes no claim
about universal host isolation. The two authored outcomes still cannot establish
a practical coding gain.

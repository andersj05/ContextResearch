# Repository verification for the fresh controller study

November 6, 2026. Offline verification only; no new model admissions.
The 24-episode allocation remains closed, with every original outcome retained.

## Repository checks

The complete offline test discovery covers **1,230 IDs in 135 modules**. Its
initial bounded four-worker run records 1,208 passes, 14 skips and eight errors,
with exact terminal coverage and no automatic retries. All eight errors are
`PermissionError: [WinError 10013]` while connecting to the local dashboard on
`127.0.0.1` inside the host network sandbox.

Only those eight test IDs were rechecked outside that restriction, without
changing their code or assertions. All eight passed. Combined verification
therefore covers **1,216 passes and 14 skips**; the initial failures remain
visible and are not overwritten. These are environment rechecks of offline
tests, not reruns of any native coding episode.

- [Coverage ledger](validation/offline_coverage.json): counts, exact recheck IDs,
  commands, environment, evidence hashes and test-module source hashes.
- [Initial discovery](validation/offline_initial_manifest.json) and
  [initial outcomes](validation/offline_initial_summary.json): complete ID
  allocations and dispositions, including the eight errors.
- [Original error traces](validation/offline_initial_socket_errors.txt) and
  [recheck outcomes](validation/offline_socket_recheck.json), with the
  [recheck console](validation/offline_socket_recheck.txt).
- [Full scientific validation](validation/scientific_validation.json):
  **PASS**, 259 check categories, zero errors, from
  `python scripts/validate_context_repo.py`. The original
  [console record](validation/scientific_validation_console.txt) is preserved.

The repository-wide validator is distinct from the additional study-specific
checks below. Its saved counts describe the files present when that run began;
the subsequent verification records and documentation receive a final
navigation/catalog check.

## Study-specific checks

All 24 production patches independently reproduce **18,678 trusted case
outcomes**: 17,566 passes, 11 failures and 1,101 skips. Failures remain failures
in the scientific result. These test cases are not independent model trials.
The [replay audit](replay_audit.json) and [accounting audit](accounting_audit.json)
also verify 70 frozen bindings, 24 prompt identities and usage ledgers, 24
concrete boundary probes and 49 captured helper packets. All initial source
reads precede production edits.

The post hoc [menu replay](choice_replay.json) exactly reproduces all 24 actual
source packets. It does not predict alternative model outcomes. The saved
analysis and [mechanism counts](mechanisms.json) pass their independent `--check`
commands. Sixteen controller/harness tests preceded the frozen allocation; four
later offline tests cover the convenience adapter, which no evaluated actor used.

The three-page PDF was rendered and visually checked on every page. The
experimental intervention, prompts, task allocation and grading code were not
changed during analysis or verification. No old closed study was reopened.

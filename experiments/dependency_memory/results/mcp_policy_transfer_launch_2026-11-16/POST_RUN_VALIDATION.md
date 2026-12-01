# Post-run verification

Completed 2026-11-16T23:47:51.422064+00:00. No additional model runs.

| Check | Result | Saved output |
|---|---|---|
| index-check | PASS | [log](post-run-validation/index-check.txt) / [receipt](post-run-validation/index-check.json) |
| tools-check | PASS | [log](post-run-validation/tools-check.txt) / [receipt](post-run-validation/tools-check.json) |
| scientific-validator | PASS | [log](post-run-validation/scientific-validator.txt) / [receipt](post-run-validation/scientific-validator.json) |
| diff-check-lf | PASS | [log](post-run-validation/diff-check-lf.txt) / [receipt](post-run-validation/diff-check-lf.json) |
| paper-build | PASS | [log](post-run-validation/paper-build.txt) / [receipt](post-run-validation/paper-build.json) |
| closeout-audit | PASS | [log](post-run-validation/closeout-audit.txt) / [receipt](post-run-validation/closeout-audit.json) |

The full scientific validator passes 270 check categories in 1085.959 seconds. The paper builds with 58 cited sources.

The closeout audit verifies all 13,499 launch bindings, 64 distinct native session IDs, raw accounting, all grades and 49,200 matched case outcomes. It reproduces the frozen analysis and independently checks the exact primary inequalities. Final analysis: common validity passes; joint primary and selector-use gates fail.

The first documentation whitespace check failed because Windows text writes introduced CRLF endings. Those documentation files were normalized to LF without changing model evidence. The [original failure log](post-run-validation/diff-check.txt) and [passing recheck](post-run-validation/diff-check-lf.txt) are both retained.

The prelaunch 1,503-test sweep had 1,454 passes, 43 skips, four failures and two errors. All six unchanged scoped rechecks subsequently passed; four used restored historical runtime paths. Preserve those dispositions rather than relabeling the original sweep as clean. The 35 focused launch/analysis/adapter checks passed before admission. This closeout is not a new full unittest sweep. See [the retained prelaunch record](validation.json) and [approved-execution checks](approved-execution/validation.json).

[Machine-readable verification summary](post-run-validation/summary.json) · [Final report](REPORT.md) · [Closeout audit](closeout-audit.json)

After the final report links were added, [navigation](post-run-validation/navigation-final.json), [catalog](post-run-validation/index-final.json) and [whitespace](post-run-validation/diff-final.json) checks also pass.

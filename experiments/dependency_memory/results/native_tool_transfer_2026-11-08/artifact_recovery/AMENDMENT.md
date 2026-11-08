# Reviewed generated-cache export and administrative continuation

November 8, 2026, after five native admissions and before any sixth admission.
This note precedes the fifth repair's first trusted grade. It follows the
user's continuing tool-research instruction; no additional model allocation is
created and no admitted identity is repeated.

The original collector stopped after `c4--r1--reader` completed, during its
text-diff export: `ValueError: Changed binary artifact requires manual review`.
The original [execution](../episodes/c4--r1--reader/execution.json),
[events](../episodes/c4--r1--reader/events.jsonl), prompt, usage and source
workspace remain intact. The agent completed in 191.4482154 seconds; the
export failure occurred afterward, before trusted grading. The initial four
terminal identities remain untouched. This is an infrastructure stop, not an
observed failed repair or a missing model response.

## Manual artifact review

All 16 new binary artifacts are SQLite files under
`tests/mypy/.mypy_cache/3.11/`. The source's existing mypy tests invoke mypy after
changing to that directory; the saved actor command ran that full test suite.
These files were absent from pristine source, untracked in the original Git
index and outside the declared production root. Their SQLite headers, hashes
and exact bytes are preserved in the [export receipt](exports/c4--r1--reader.json)
and its linked blobs. Those observations support classifying them as test
caches; they are not source changes or a general binary-file exemption.

The [baseline reconstruction](baselines/c4--r1--reader.json) matches all **112**
original staged file blob identities and all installed helper hashes. It uses
the frozen source archive, runtime and installation code. The saved before/after
snapshots retain every source and binary identity. The actor command history
contains Git diff inspection and no index-changing Git command. Independent
event accounting matches the original execution record. All **227** frozen
manifest bindings remain unchanged.

## Narrow continuation rule

The separate [export adapter](../../../native_tool_transfer/artifact_recovery.py)
retains only **new, untracked, nonproduction SQLite cache binaries** under that
exact Typeguard cache path outside the text diff. It rejects changed existing
binary files, tracked caches, other repositories, other paths and bad headers.
All text changes remain in the saved patch, including the cache's text tags.
The unchanged trusted grader accepts only original production paths, rebuilds
pristine source and runs the same complete suite. The cache bytes are never
copied into grading. Thus no candidate source edit, test, outcome or accounting
entry is substituted by this recovery.

Complete the fifth identity by exporting its existing patch and invoking its
original first trusted grade. Then the original collector may continue through
only the remaining **59 never-admitted identities**, with the reviewed parent
diff callback. The original workflow, snapshot, diff, policy, prompts, ordering,
runtime, timeout, source access and allocation remain frozen on disk. The new
callback records every subsequent export, including exports with no caches.
It runs after native timing ends. All original stop conditions still apply.

This administrative correction follows observed completions and must be
reported in final findings. Independent production-patch replay remains
required; recovery itself is neither a model rerun nor efficacy evidence.

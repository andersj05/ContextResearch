# Natural derivation errors on fresh tasks

The [completed results](../results/natural_derivation_continuation_2026-10-19/README.md)
contain 1,700 admissions, 1,699 replies and one preserved timeout. On 12 genuine
local errors, edits score 6/12 versus keep 2/12 (p=0.125), answer-only 6/12 and
removal 9/12. The frozen screen matches 14 cases including two false positives
documented before repair outcomes. Neither cohort meets the 40-pair gate;
replication is not confirmed. All controls, successes and defects are retained.

The [protocol](PROTOCOL.md) fixes 768 fresh unhinted initials, then controls on
every genuine schema-valid wrong answer. A conservative screen adds a local
frame correction only to explicit naturally occurring one-step-gap/multiset
errors. Original wrong numbers and all numeric explanation tokens are preserved.
Unclassified errors are retained and receive all three ordinary controls.

Both phases are one-time allocations. The 3,840 cumulative ceiling includes
768 initials and at most four corrections per failure. The second manifest
binds every initial receipt, exact screen decision and conditional arm schedule
before any repair. Eight isolated workers; GPT-5.6 Luna low subscription;
no fallback, API billing, retries or replacement tasks.

The original repair phase later stopped under its frozen rule at 116 admissions
after one 180-second collection timeout. The separate [continuation amendment](PROTOCOL_CONTINUATION.md)
freezes the 816 never-admitted identities, preserving the original 932-repair
cap. It changes future declared timeout handling while retaining those outcomes
as unknown. See the [continuation checkpoint](../results/natural_derivation_continuation_2026-10-19/README.md).
Never run the stopped original allocation again.

```powershell
python -m unittest experiments.dependency_memory.natural_derivation.test_study -v
python -m experiments.dependency_memory.natural_derivation prepare-initials --run experiments/dependency_memory/results/natural_derivation_initials_2026-10-19 --preflight tmp/natural-derivation-preflight-2026-10-19.json
python -m experiments.dependency_memory.natural_derivation run --run experiments/dependency_memory/results/natural_derivation_initials_2026-10-19
python -m experiments.dependency_memory.natural_derivation prepare-repairs --run experiments/dependency_memory/results/natural_derivation_repairs_2026-10-19 --parent experiments/dependency_memory/results/natural_derivation_initials_2026-10-19 --preflight tmp/natural-derivation-repair-preflight-2026-10-19.json
python -m experiments.dependency_memory.natural_derivation run --run experiments/dependency_memory/results/natural_derivation_repairs_2026-10-19
```

Prepare and verify make no model calls. Never rerun an admitted identity or
restart a started phase. The targeted edit repairs one local mathematical
assertion, not the entire explanation or its arithmetic. Sparse certified
errors leave the primary question unresolved; they never justify planted
failures or an authored replacement study. Full results include every initial,
control, screen decision, unknown and unsent disposition.

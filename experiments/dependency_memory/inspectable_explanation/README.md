# Failed explanation ablation

The [frozen protocol](PROTOCOL.md) defines 240 fresh modular-counting tasks,
60 discovery and 180 prospectively reserved confirmation tasks, and four
single-correction conditions per natural initial mistake. GPT-5.6 Luna low
uses the existing subscription; the ceiling is 1,200 admissions and eight
isolated workers. Completed/stopped allocations cannot restart.

This follows one selected historical multiset error. It tests the answer and
explanation fields separately with complete task facts preserved. No private
reasoning, native compaction, new-task population effect or novelty is assumed.

The original October 19 run is sealed after a progress-file interruption.
The [separate continuation amendment](PROTOCOL_CONTINUATION.md) binds its 181
admissions and sends only never-admitted work, preserving all seven unknowns
and the original 1,200 cumulative ceiling. See the [continuation report](../results/explanation_ablation_continuation_2026-10-19/README.md).

```powershell
python -m unittest experiments.dependency_memory.inspectable_explanation.test_study -v
python -m experiments.dependency_memory.inspectable_explanation prepare --run experiments/dependency_memory/results/explanation_ablation_2026-10-19 --preflight tmp/explanation-preflight-2026-10-19.json
python -m experiments.dependency_memory.inspectable_explanation run --run experiments/dependency_memory/results/explanation_ablation_2026-10-19
python -m experiments.dependency_memory.inspectable_explanation verify --run experiments/dependency_memory/results/explanation_ablation_2026-10-19
```

Prepare makes no model calls. Run is a one-time dispatch. Verify reads and
independently regrades existing evidence with zero model calls. Fixture
transports in tests are synthetic and excluded from reported observations.

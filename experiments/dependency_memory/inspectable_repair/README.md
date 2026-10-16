# Inspectable repair lab

A small GPT-5.5 pilot with exact graders and a local run-replay dashboard.
See the [frozen protocol](PROTOCOL.md) for the information boundary and budget.

From the repository root:

```powershell
python -m experiments.dependency_memory.inspectable_repair preflight --output tmp/inspectable-preflight.json
python -m experiments.dependency_memory.inspectable_repair prepare --output experiments/dependency_memory/results/inspectable_gpt55_2026-10-16 --preflight tmp/inspectable-preflight.json
python -m experiments.dependency_memory.inspectable_repair run --run experiments/dependency_memory/results/inspectable_gpt55_2026-10-16
python -m experiments.dependency_memory.inspectable_repair verify --run experiments/dependency_memory/results/inspectable_gpt55_2026-10-16
python -m experiments.dependency_memory.inspectable_repair serve
```

The dashboard listens on localhost only. Open the URL printed by `serve`.
Recorded replay makes no model calls. Existing frozen study reports are listed
in the study library; new inspectable runs support full step-by-step replay.
The model's short explanation is self-reported and is not private reasoning.

`prepare --fixture` creates a clearly labeled deterministic software fixture.
Fixture runs do not need sign-in or make network requests. Live runs use the
existing Codex subscription and refuse fallback or an already started run.
No API keys are needed. Raw account/credential data are never saved.

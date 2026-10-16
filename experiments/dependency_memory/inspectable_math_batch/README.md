# Larger paired mathematics batch

The [frozen protocol](PROTOCOL.md) expands the text-only math pilot to 120 new
problems, with 10 per family/level and balanced correction order. GPT-5.6 Luna
low uses the existing subscription. The maximum is 360 admissions with four
isolated requests in flight. Prior pilot results are not pooled.

The [result directory](../results/inspectable_math_batch_2026-10-16/README.md)
records the allocation, exact responses, independent checks and paired analysis.
The local [dashboard](../inspectable_repair/README.md) shows the result and replay.

```powershell
python -m experiments.dependency_memory.inspectable_math_batch prepare --run experiments/dependency_memory/results/inspectable_math_batch_2026-10-16 --preflight tmp/math-batch-preflight.json
python -m experiments.dependency_memory.inspectable_math_batch run --run experiments/dependency_memory/results/inspectable_math_batch_2026-10-16
python -m experiments.dependency_memory.inspectable_math_batch verify --run experiments/dependency_memory/results/inspectable_math_batch_2026-10-16
python -m experiments.dependency_memory.inspectable_math_batch audit --run experiments/dependency_memory/results/inspectable_math_batch_2026-10-16
```

Prepare and run are one-time operations. Never restart a started allocation.
Verify and audit read stored evidence without model calls (audit writes a new
certificate only). Synthetic test transports are not observations.

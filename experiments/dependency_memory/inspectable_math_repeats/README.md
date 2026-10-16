# Repeated repairs of the same math failures

Six new keep/remove pairs for every original modular-counting or
rotational-coloring failure in the completed 120-task batch: 17 original tasks,
102 paired repeats and at most 204 new responses on GPT-5.6 Luna low.
The original failed answer and explanation stay fixed across repeats.

Read the [frozen protocol](PROTOCOL.md) and
[saved result](../results/inspectable_math_repeats_2026-10-16/README.md).
Historical initials are labeled replay context and excluded from new-call
accounting. Results are separate from the parent batch. Repeats share tasks;
no independent-pair p-value is reported.

```powershell
python -m experiments.dependency_memory.inspectable_math_repeats prepare --run experiments/dependency_memory/results/inspectable_math_repeats_2026-10-16 --preflight tmp/math-repeats-preflight.json
python -m experiments.dependency_memory.inspectable_math_repeats run --run experiments/dependency_memory/results/inspectable_math_repeats_2026-10-16
python -m experiments.dependency_memory.inspectable_math_repeats verify --run experiments/dependency_memory/results/inspectable_math_repeats_2026-10-16
python -m experiments.dependency_memory.inspectable_math_repeats audit --run experiments/dependency_memory/results/inspectable_math_repeats_2026-10-16
```

Prepare and run are one-time operations. Never restart a started allocation.
Verify and audit use saved evidence only. Synthetic test responses are not model
observations.

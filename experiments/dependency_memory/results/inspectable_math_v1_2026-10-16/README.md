# Math and abstract reasoning pilot — October 16, 2026

The original phase stopped after four admissions: three received replies for
`paths-L1-01` and one unknown initial admission for `subsets-L1-01`. The latter
failed at `account/read` with RPC -32603 before generation. It is conservatively
retained as unknown and is never retried. The first task's answer is 28; the
initial and both correction answers were incorrect. One task cannot calibrate
accuracy across the benchmark.

The [manifest](manifest.json) and [frozen protocol](source/experiments/dependency_memory/inspectable_repair/PROTOCOL_MATH.md)
retain all 24 tasks and the original 72-admission ceiling. All original task,
source and receipt bytes are sealed. The [independent audit](independent_audit.json)
agrees with all 24 expected answers and three received grades.

A [separate continuation](../inspectable_math_v1_continuation_2026-10-16/README.md)
completed only the 22 never-admitted tasks after a successful fresh
preflight, with 42 further received replies and no additional unknowns. Its [amendment](../../inspectable_repair/PROTOCOL_MATH_CONTINUATION.md)
discloses the inspected outcomes and a maximum of 66 new admissions, so at most
70 across both phases. No request is repeated and no task is replaced.

The combined result is 12/23 correct received initials, with one unknown
among 24 planned tasks. Initial-accuracy completion bounds are 50.0–54.2%.
Eleven eligible mistakes yield keep 4/11 and remove 3/11. This is development calibration, not a general effect.

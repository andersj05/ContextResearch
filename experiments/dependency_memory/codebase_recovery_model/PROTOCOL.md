# Erased evidence and complete recovery

Version 1, November 14, 2026. Frozen before the report is generated. This is
authored offline mathematical development: no provider calls, target-code
execution, extracted repository facts or agent measurements.

## Contract

There are n >= 1 required, independently addressable binary payloads. All
payload assignments are admissible and the terminal task is their parity.
Each cheap probe i costs c_i > 0 and returns the exact payload with known
probability p_i, or an explicit erasure otherwise. Availability is drawn once
per investigation, independently between items and independently of payloads.
Repeated probes supply no new observation. Identifiers, initial metadata and
the declared version label are identical across payload worlds. No content
hash or side channel identifies a hidden assignment.

A complete recovery operation costs F > 0 and supplies all payloads exactly,
at the same price after any history. The only other actions are cheap probes
and a terminal parity answer. Opening the cheap interface incurs b >= 0 once;
direct recovery avoids b. Policies must be correct for every payload and
every availability mask of positive probability, retain their transcript, and
have no undeclared observations. Costs are synthetic scalar units.

The principal claim is the exact minimum expected cost under this interface,
not optimality against ordinary unrestricted source tools. The ordering rule
is classical sequential series-system testing; the draft supplies an explicit
recovery-task specialization and its information contract.

## Fixed finite verification

1. For n = 1, 2, 3, 4, take every item parameter pair with p in {0, 1/2, 1}
   and c in {1, 2}: 1,554 ordered parameter vectors. Enumerate every permutation
   and every binary availability mask. Compute costs by executing the stopping
   rule on the mask, independently of the prefix-product formula. Compare the
   sorted-order formula with the best enumerated order. For F in {1, 3, 8}
   and b in {0, 1}, compare the complete optimum with a subset Bellman solver:
   9,324 recovery/setup configurations.
2. A separate full-world decision-tree solver retains actual payload and
   erasure observations, permits recovery at every history and permits further
   probes even after an erasure. It does not assume the subset reduction,
   stopping rule or ordering theorem. Compare all n <= 3 vectors with p in
   {1/4, 3/4}, c in {1, 2}, F in {2, 8}, b in {0, 1}: 336 configurations.
   A uniform full-support payload prior is used only in this finite check;
   terminal validity is checked against every compatible payload world.
3. Execute the exhibited optimal policy on every payload and mask for the
   three-item example, including zero-error recovery and all-success decoding.
4. Retain controls for independent versus correlated masks with equal
   marginals; silent false evidence; missing payloads; partial certificates;
   setup cost; p = 0 and p = 1; and an alternative individual-recovery interface.
   Correlated inputs and silent corruption are outside the principal theorem.

All arithmetic is rational. Counts are deterministic configurations, not
independent statistical trials. Reference formulations are independently
structured within this project; there is no external proof certification.

## Outputs and reproducibility

Run `python -m unittest experiments.dependency_memory.codebase_recovery_model.test_model -v`
and `python -m experiments.dependency_memory.codebase_recovery_model.checks`.
The latter writes the report under
`../results/codebase_recovery_model_2026-11-14/verification.json` and binds this
protocol, the implementation, checker, tests and package initializer by SHA-256.
`--check` verifies bindings and regenerates the mathematical report in memory
without rewriting evidence. Preserve failures before changing a formulation.
No empirical calibration or production savings are inferred from the numbers.

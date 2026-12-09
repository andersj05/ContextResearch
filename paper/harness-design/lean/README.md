# Lean proofs for the harness design results

This project contains formalizations for fifteen paper results. The first fourteen entries retain the numbering used on December 6. The fifteenth gives the sharp guarantee for making review optional. The [proof table](../references.tex) maps the current result numbers to the Lean declarations.

## Run the checks

Open a terminal in this directory. You need Git, Python 3 and Lean **4.24.0** with its Lake build tool. The [toolchain file](lean-toolchain) selects the compiler under elan, the Lean version manager. The [Lake configuration](lakefile.toml) pins mathlib to commit `f897ebcf72cd16f89ab4577d0c826cd14afaafc7`. The [manifest](lake-manifest.json) records the remaining dependency revisions. [Lean installation guide](https://lean-lang.org/install/)

With elan installed and `lake` on your path, run these commands in order.

```sh
elan toolchain install leanprover/lean4:v4.24.0
lake exe cache get
python check.py
```

The first setup downloads dependencies. The cache command obtains mathlib's precompiled files. Subsequent checks can reuse the toolchain and populated `.lake` directory offline. With a standalone Lean 4.24.0 installation, add its `bin` directory to your terminal's `PATH` before running the cache command. The checker also accepts `python check.py --lake PATH` with the path to the Lake executable. [Mathlib project setup](https://leanprover-community.github.io/install/project.html)

The [checker](check.py) verifies the compiler version, runs `lake build`, then runs `lake env lean Audit.lean`. The [audit](Audit.lean) checks that every proof module was imported and follows the dependencies of the project declarations. It fails if it reaches an axiom outside Lean's standard `propext`, `Classical.choice` and `Quot.sound`, including any admitted proof. The final audit message reports the theorem count.

## Proof index

The names below can be found directly in the linked files. In the control modules, `n` counts decisions **remaining**. An intervention indexed by `n` leads from a history with `n+1` decisions remaining to one with `n`. A probability law has nonnegative real weights summing to one.

| Paper result | What to look for in Lean | Proof |
|---|---|---|
| 1. Optimal intervention and certificate | `greedy_optimal` constructs a deterministic minimizing controller. `optimal_iff_certificate` characterizes optimality for a randomized controller by equality on positive-probability paths. | [Control](Harness/Control.lean) |
| 2. Optimal first intervention | `plan_optimum` compares all immediate and test-contingent repair plans. `first_intervention_all_priors` and `testing_continuation` give the switching probabilities and the actions after each report. | [Repair](Harness/Repair.lean) |
| 3. Joint optimum over installation and operation | `workload_optimum` allows later controllers to depend on previous jobs under reset. `optimal_installed_controller` chooses an installation. `joint_cost_set_iff` matches the attainable policy and binary-flow costs in both directions. | [Workload](Harness/ControlWorkload.lean) · [Installation](Harness/Design.lean) · [Flow objective](Harness/FlowObjective.lean) |
| 4. When the core is optimal | `core_optimal_iff` compares the total savings on the workload with each bundle's price. `eventually_core` proves strict optimality once the core-to-full loss gap tends to zero at fixed workload and positive minimum installation price. | [Architecture](Harness/Architecture.lean) · [Limit result](Harness/Design.lean) |
| 5. Optimal installation for the repair workload | `installation_rule` treats any workload size. `installation_600` gives both exact accuracy thresholds and their ties. `table_totals` and `table_controllers` verify the three examples in Table S1 of the technical companion. | [Repair](Harness/Repair.lean) |
| 6. Design stability | `tv_span` and `simulation_bound` propagate input errors. `fitted_joint_regret`, `fitted_installation_margin` and `action_margin` give the loss bound and the two strict optimality tests. | [Stability](Harness/ControlStability.lean) |
| 7. Comparative value of information | `blackwell_iff_convex` relates monotonicity under all finite stochastic garblings to convexity on the simplex. Indexing states by the support of the prior gives the paper's support face. | [Blackwell comparison](Harness/InformationBlackwell.lean) |
| 8. Finite convexity check | `finite_menu_certificates` constructs the corners and affine pieces from the two loss tables. `convex_iff_corner_test` gives the test. `convex_iff_slope_jumps` treats a one-dimensional piecewise-linear function represented by its distinct interior knots and slope jumps. | [Menu cells](Harness/MenuCertificate.lean) · [Corner test](Harness/InformationGeometry.lean) · [Slope test](Harness/InformationSlopes.lean) |
| 9. Worst-case gain at a given diagnostic | `worst_refinement` bounds every posterior split and constructs one attaining the bound. `greatest_convex_minorant` identifies the lower convex envelope. `sparse_optimal_weights` bounds the number of positive weights by the number of supported states. | [Envelope](Harness/InformationEnvelope.lean) · [Sparse optimum](Harness/InformationSparse.lean) |
| 10. Optimal placement of checks | `independent_completion` gives the success product. `optimal_checks` proves that taking the largest log scores maximizes success at fixed cardinality, including ties. | [Checks](Harness/Checks.lean) |
| 11. The price of asking after commitment | `early_le_late` proves the timing inequality. `early_eq_late_iff` gives equality exactly when one assignment minimizes the conditional cost for every answer with positive weight. | [Expert advice](Harness/InformationExpert.lean) |
| 12. Cost along the histories a policy visits | `occupation_identity` sums action gaps using actual forward history probabilities. `split_gap` separates each mean gap into the nonnegative menu restriction and subsequent choice costs. | [Occupation](Harness/ControlOccupancy.lean) |
| 13. Preserving an optimal policy | `restricted_loss_bounds` bounds excess loss by the probability of ever choosing a positive-gap action. `preserving_optimal_iff` proves zero excess exactly when the minimum hit probability is zero. | [Reachability](Harness/ControlReach.lean) |
| 14. Simultaneous intervals | `simultaneous` gives the two tier radii and the interaction radius for independent clusters of bounded paired differences. The two tiers may be dependent within a cluster. | [Inference](Harness/Inference.lean) |
| 15. Retiring a mandatory check | `overlap_iff` bounds the error mass in skipped jobs from two marginals. For different repair values across strata, `sharp_extremes` proves the two filling rules attain the endpoints, `attain_between` realizes every intermediate value, and `retire_check_iff` gives the strict guarantee. | [Check retirement](Harness/CheckRetirement.lean) |

For Table S2 of the technical companion, `table_two_net_gains` computes all six gains by minimizing loss separately after each observed report. For the advice example, `four_filing_risks` enumerates the writer's observations in sixteen independent-bit worlds and two repeated-bit worlds. With two investigators and independent, visibly reported delivery, `delivery_breakpoint` proves the earlier meeting breaks even at delivery probability 4/5 and yields a positive net gain above it. [Worked tables](Harness/WorkedTables.lean)

## Interpreting the result

The control proofs assume specified conditional response probabilities and costs. The repair thresholds use the paper's stated test accuracy, call fee and distribution of job types. The stability result says how large estimation errors may be before a design decision can change. Establishing those error bounds for a deployed system requires data on the relevant choices. The archived command timings and the published model comparisons have separate evidence and reproduction instructions. [Computational reproduction guide](../REPRODUCTION.md)

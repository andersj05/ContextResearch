# Finite codebase graph semantics checks

November 14, 2026. Offline mathematical development. No model, provider,
network, target-code execution or benchmark allocation. All finite relations
are authored objects, not automatically extracted program semantics.

## Questions

Check the central model's incidence representation, positive relation queries,
finite possible-world answers and lifting of coarse paths. Keep exhaustive
finite checks distinct from the written general arguments P6–P8 and from
correctness of a real extractor. Do not interpret check counts as independent
trials, codebase coverage or agent improvements.

## Fixed domains and checks

- Incidence reconstruction: arities one through four; all ordered tuples over
  two entities; distinct assertion identities and repeated arguments retained.
  Explicit malformed-incidence cases must be rejected.
- Positive-query bounds: all 256 nested triples of binary relations on two
  vertices, assigning each of four possible edges one of four membership
  states (outside upper; upper only; middle+upper; lower+middle+upper).
  Check one-edge, two-edge and three-edge path queries. Compare each query
  evaluation with a separate exhaustive assignment semantics.
- Coarse-path lifting: all 512 directed graphs, including self-loops, on three
  vertices; all eight maps to two coarse labels; all eight two-edge coarse
  sequences. Compare the witness-based join with direct enumeration of the
  27 fine vertex sequences. The 32,768 configurations include absent coarse
  arcs; no case is dropped because it has no witness.
- Authored obstructions: loss of key/handler association; incompatible worlds;
  false paths after merging distinct functions; interval bounds that lose
  correlated certainty; nonmonotone absence queries; alternative and conjunctive
  provenance; inconsistent/empty world sets; malformed typed facts.

The core implements finite ground facts and positive conjunctive queries.
It does not implement general negation, recursive Datalog, probabilistic
inference, source extraction, abstract interpretation or program execution.
The absence example is an explicit set complement, not a claim that negative
queries inherit the positive-query guarantee.

## Independence and output

The production-style query evaluator extends partial variable bindings by
matching relation rows. The reference evaluator enumerates all complete
assignments over the finite active domain and tests each atom directly.
The path checker uses frontier extension over edge witnesses; its reference
enumerates complete vertex sequences without calling the frontier code.
These are independent formulations within one authored check implementation,
not an external audit or independently authored proof certification.

Run focused tests and the deterministic report:

```powershell
python -m unittest experiments.dependency_memory.codebase_graph_model.test_model -v
python -m experiments.dependency_memory.codebase_graph_model.checks
```

The report is saved under `results/codebase_graph_model_2026-11-14/` and binds
the protocol, model, checker and tests by SHA-256. No timing or random seed is
needed for the deterministic enumeration; the Python revision is recorded.
Retain failing development executions when changing a checked formulation.
Any later enlargement or change to the declared domain needs a new versioned
report and an explicit protocol amendment.

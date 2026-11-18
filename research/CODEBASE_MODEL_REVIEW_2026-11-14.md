# Review of the central codebase model

November 14, 2026. Local design and mathematical review, not external proof
certification. This retained review concerns [draft 0.3](CODEBASE_MODEL_DRAFT_0_3_2026-11-14.md).
The subsequent [draft 0.4](CODEBASE_MODEL_DRAFT_0_4_2026-11-14.md) focuses on recovery. This review tests whether its definitions can guide tool design
without silently assuming a complete program analyzer or a helpful task graph.

## What the model now fixes

The semantic object is a family of typed relations over declarations,
occurrences, resources and other explicitly identified entities. Graphs are
views with declared projection and witness rules. Extracted assertions carry
evidence and scope; a query result becomes an agent observation only through
a budgeted response contract. Task loss and resource accounting determine
whether an observation is useful. This connects the previous drafts without
making tool benefit an intrinsic property of a graph.

An n-ary fact preserves participants that must stay together. Evidence records
separate candidate extraction from semantic possibility and runtime observation.
Source text remains available because edge topology alone does not specify
assignment values, conditions, invariants or test assertions.

## Assumption and implementation matrix

“Representable” below means the general definitions can express the feature.
It does not mean our finite core extracts or solves it. No general extractor
is implemented in this package.

| Feature | Required model choice | Current support / boundary |
|---|---|---|
| Names, scopes and overloads | Revision-bound declarations and occurrence-to-binding evidence | Representable; finite core uses already-resolved constant IDs |
| Higher-order calls and dynamic dispatch | Call site, target, receiver/call context and analysis warrant | Representable; no call resolution or sound upper bound implemented |
| Registries and configuration | Association identity, participant roles and activation condition | N-ary ground facts checked; extraction/condition solving open |
| Abstract storage and aliases | Resource concretization, receiver/key/position sensitivity | Representable; finite core treats resources as supplied entities |
| Mutation through containers | Distinguish binding, pointee mutation, membership and index roles | Motivated by TOMLKit; no alias/effect analysis implemented |
| Context managers, exceptions and callbacks | Invocation identity and activation/exit ordering | Representable with events/context; attrs walkthrough is source reasoning, not a trace engine |
| Recursion and cycles | Positive fixed-point semantics or bounded walks; explicit witness budget | Written P7 extension; only nonrecursive positive conjunctions/bounded walks implemented |
| Concurrent and distributed execution | Allowed executions, ordering/consistency, external model | Boundary made explicit; no concurrency or service analysis |
| Macros, generated code and foreign calls | Expansion/bridge evidence and external identities | Representable; unresolved boundary unless a profile supplies evidence |
| Tests, fixtures and parameters | Framework activation, source declarations, run IDs and oracle evidence | Source walkthrough and proposed contracts; no collection/runtime extractor |
| Incomplete knowledge | Nonempty admissible-world set; grounded answer domain/alignment | Finite worlds and ground tuple bounds checked; general satisfiability open |
| Correlated assertions | Shared premises and compatible world/context variables | Boolean lineage and authored correlation counterexamples checked; no probability solver |
| Negation and absence | Domain closure, coverage certificate and negative dependencies | Counterexample checked; no general negative query evaluator |
| Coarse views | Fine witnesses and compatible intermediate identities | Incidence recovery and bounded path lifting checked; behavioral feasibility separate |
| Revision and invalidation | Content binding plus positive/negative rule dependencies | Contract defined; incremental implementation and equivalence proof open |
| Large answers and provenance | Output size, witness selection and continuation | Contract defined; no production ranking/pagination service |
| Agent usefulness | Task acceptance, policy restrictions and explicit observation channel | General definition; this release adds zero agent observations |

The matrix is intentionally broad enough to expose unsupported features. It
does not claim that a single practical analysis will handle all rows with the
same accuracy, computational cost or guarantee.

## Adversarial review

The following objections changed or constrained the design:

1. **A file-level path can have no matching callable path.** Preserve witnesses
   and join their intermediate identities. This still does not prove execution.
2. **True may edges can be incompatible.** Distinguish alternative executions
   within a world from uncertainty between worlds. A union of edges is useful
   for broad search but loses joint feasibility.
3. **A registry's pairwise links can invent key/handler combinations.** Keep
   assertion identity and ordered argument roles. Binary graph storage can
   represent n-ary facts through an incidence construction.
4. **Ground certainty is not all knowledge.** A world may guarantee that some
   intermediate exists without fixing which one. Query the possible-world
   relation first; do not claim that querying its ground-atom intersection
   always returns all certain answers.
5. **Positive provenance cannot protect every absence claim from updates.**
   A new file or registration can invalidate a conclusion whose cited lines
   did not change. Track domain/negative dependencies or recompute.
6. **“Same field” does not imply “same cell.”** Resource abstraction must be
   declared. The attrs flag and TOMLKit's object/container state require
   different identities and precision.
7. **More related code need not help.** The Jinja example supplies a local
   case where expansion misses the decisive receiver/field relation. Preserve
   complete local reading and task-dependent stopping.
8. **An empty result can hide several failures.** Separate unsupported scope,
   unresolved targets, unfinished evaluation, output omission and certified
   absence. Candidate-test lists do not become test-coverage guarantees.
9. **Backend knowledge is not an agent observation.** Keep the backend's
   evidence separate from the agent's accessible state, including after
   compression. Task sufficiency must not assume access to an undelivered
   index, forgotten transcript or undeclared provider/archive channel.
10. **One run can contain unrelated calls.** Matching run IDs does not make
    the callee activation of one edge the caller activation of another.
    Behavioral paths also need activation/value identity and ordering.

The finite checks cover authored instances of objections 1–4 and 8's semantic
absence distinction. Walkthroughs motivate 5–8; they do not constitute an
exhaustive software-conformance suite. Objections 9–10 add contract distinctions,
without a runtime or agent-memory implementation. Inspection also clarified that “path”
means a directed walk with repeated vertices permitted, and that incidence
reconstruction preserves a collection rather than serialization order.

## Relationship to established work

### CodeGraph as an instance of the model

The [pinned CodeGraph inspection](../sources/CODEBASE_MODEL_SOURCES_2026-11-13.md)
at `f72c9d2efb14454ff4f9fd7b8460abd82f19a287` maps naturally into this framework:

| Inspected implementation choice | Model interpretation | Guarantee still requiring evidence |
|---|---|---|
| Node/edge kinds and source coordinates | Typed entities and relation assertions with source identities | Meaning and coverage of each extracted relation |
| Multiple resolution strategies, guards and confidence selection | An extraction procedure producing candidate assertions | Soundness/completeness or calibrated probability under a declared profile |
| Restart ranking over selected relationships | A query-selection/navigation policy | Agreement of the score with task-relevant evidence or decision value |
| File aggregation and context budgets | A coarse view plus output-allocation policy | Retained fine witnesses, sufficient source context and whole-task cost |

This is an interpretation of inspected ranges, not a certification of the
whole repository or its current release. The graph can be mathematically
well-defined even when its extraction accuracy and selector utility have not
been proved. Conversely, adding formal notation does not make either property
true. Static analysis, database querying and decision theory supply rigorous
existing foundations; the useful work here is choosing defensible contracts
and checking whether the implementation and task assumptions satisfy them.

### Established ingredients and open contribution

| Established ingredient | Role here | What remains specific research work |
|---|---|---|
| Typed code graphs and program analyses | Relation/entity vocabulary and layered source/behavior views | Select and validate useful profiles for agent questions |
| Relational queries and incidence representations | Preserve multi-participant associations; compose navigation requests | Response contracts, witnesses and output selection for bounded agents |
| Incomplete databases / certain answers | Separate accepted constraints, possible worlds and answer bounds | Define practical incomplete extraction and calibrated guarantees |
| Query provenance | Retain alternative versus joint evidence | Useful bounded explanations and revision-aware invalidation |
| Decision/inspection complexity and information theory | State task-dependent sufficiency and access costs | Realistic repository/task families and measured or proved regimes |
| RepoGraph and repository maps | Published/practical precedent for graph-backed agent navigation | Controlled comparison of relation semantics, ranking and agent adoption |

The [foundation source review](../sources/CODEBASE_MODEL_SOURCES_2026-11-13.md),
[graph/navigation review](../sources/CODEBASE_GRAPH_SOURCES_2026-11-14.md) and
[relational source review](../sources/CODEBASE_RELATIONAL_MODEL_SOURCES_2026-11-14.md)
record bounded primary-source readings. This table is positioning, not a
completed priority survey. No novelty claim follows from combining these
established ingredients.

## Verification boundary and release gates

| Gate | Evidence/status |
|---|---|
| Central definitions | Draft 0.3 ties scopes, relations, assertions, queries, observations, tasks and costs together |
| Feature/assumption review | Matrix and adversarial review above; unsupported features retained |
| Concrete operations | [Tool contracts](CODEBASE_MODEL_TOOL_CONTRACTS.md) specify inputs, output warrants, coverage and costs |
| Real-code examples | Three worked attrs/TOMLKit questions plus the Jinja local countercase; source inspection only |
| Written arguments and finite checks | P6–P8 and [saved report](../experiments/dependency_memory/results/codebase_graph_model_2026-11-14/README.md); 15 focused tests pass; no external certification |
| Literature comparison | Bounded source notes above; broader priority review open |
| Repository integration | C82 and study registration added; [validation](../experiments/dependency_memory/results/codebase_graph_model_2026-11-14/VALIDATION.md) passes 266 scientific categories and accounts for 1,470 test identities, including the retained environment recheck and 43 skips |

The finite program is a reference semantics, not an optimized query engine.
It uses a fixed ground domain, strict supplied types and positive conjunctions.
The broader model's context solving, subtype reasoning, open-world domains,
general recursion, runtime analysis, source extraction and incremental updates
are not implemented. Its independent enumerative formulations check finite
instances; they do not prove all inputs correct. The prescribed commands use
ordinary Python execution, with assertions enabled.

The earlier C81 propositions retain their written-proof and review status;
P6–P8 checks do not silently certify P1–P5. Historical model outcomes and
stopped experiment allocations are unchanged.

Section 9.1 additionally gives an elementary conditional traversal-cost
deduction. It fixes seeds, degree, radius and indexed access, and requires a
known task-sufficient decoder before transferring the query bound to a decision.
Its record bound is not a constant-byte or constant-token claim. This written
accounting example is outside the frozen finite enumeration and establishes
no observed repository locality or advantage over an equally indexed baseline.

## Next research questions with concrete success conditions

1. **Can one source profile honor the response contract?** Implement selected
   relation families over the current navigation code, and check literal
   witnesses, role preservation, stale revisions, unresolved edges and output
   cutoffs. This is an extraction/interface result, not an efficacy result.
2. **When does selective refinement reduce total access cost?** Fix repository
   families, seed access, index build/update costs, output budgets and strong
   indexed baselines. Prove a conditional bound or retain a counterexample;
   repository size alone is insufficient.
3. **Does the agent use the evidence and improve its decision?** Freeze tasks,
   tool availability, source access and complete accounting, including negative
   cases and unchanged quality gates, before a new authorized experiment.

These are subsequent research projects. This foundational release makes their
assumptions and possible failure modes explicit; it does not predetermine their
outcomes.

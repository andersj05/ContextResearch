# A general model of code relationships and agent navigation

Foundational draft 0.3, November 14, 2026. This is the **canonical model** for the
codebase-graph research track. It brings the graph, its evidence, agent queries
and costs into one specification. The dated [foundation](CODEBASE_EVIDENCE_MODEL_2026-11-13.md),
[graph draft](CODEBASE_GRAPH_CONTRACT_2026-11-14.md) and
[navigation audit](CODEBASE_NAVIGATION_MODEL_AUDIT_2026-11-14.md) preserve their
original scope and reasoning; future model changes belong here.

The purpose is to design tools that help an agent locate code, understand a
relationship, inspect supporting evidence, and decide what to read, change or
validate next. The central object is a **versioned, typed relational model with
graph views and evidence-bearing queries**. Binary edges are an important view
of this object. Some relationships need additional participants or conditions.

This working version defines a research framework, not a complete program
analyzer or an established practical speedup. Published foundations, deductions,
finite checks and agent measurements are different evidence categories.

Read the [source walkthroughs](CODEBASE_MODEL_WALKTHROUGHS.md) for concrete
agent questions, the [tool contracts](CODEBASE_MODEL_TOOL_CONTRACTS.md) for
operation inputs and permitted inferences, and the
[assumption review](CODEBASE_MODEL_REVIEW_2026-11-14.md) for support boundaries.
The [finite reference core](../experiments/dependency_memory/codebase_graph_model/README.md)
implements a deliberately smaller part of the model.

## 1 What the model must connect

The following layers have distinct jobs. None substitutes for the next layer.

| Layer | Object | Question answered |
|---|---|---|
| Program and environment | Versioned artifacts and a declared execution model | What code and behavior are in scope? |
| Relations | Typed predicates on entities, sites, resources and events | What does it mean for these things to be related? |
| Knowledge | Extracted assertions, observations, conditions and provenance | What evidence do we actually have about those relations? |
| Views and queries | Projections, joins, traversals and source retrieval | What can an agent ask, and what is returned? |
| Investigation | Task, observations, policy, actions and acceptance | How can the returned evidence help a decision? |
| Resources and revision | Construction, access, output, memory and invalidation | What does the investigation cost, and when is evidence stale? |

A relation can be structurally accurate but irrelevant to a task. A heuristic
candidate can be useful for navigation without proving runtime behavior.
An inexpensive backend query can still return too much context for an agent.
These are separate properties in this model.

## 2 Program worlds and scopes

Let \(w\) be a world containing repository artifacts \(X_\rho\), dependency and
build selections, environment/configuration, and declared language/runtime
semantics \(\Sigma_w\). The revision \(\rho\) identifies content, not just a
branch name. Artifacts can include source, schemas, build files, tests and
documentation; imported artifacts retain their own versions and provenance.

Let \(\Omega_w\) be the admissible executions in world \(w\). It records entry
points, allowed inputs, runtime versions, external-service models and scheduling
assumptions. It is a set, not a probability distribution. Distinguish uncertainty
about which world is actual from the different executions possible within one
world. A configuration that selects an implementation belongs in the world or
execution input according to an explicit profile; do not move it between them
halfway through an argument.

An analysis scope \(\sigma\) additionally names included artifacts, relation
families, language/framework coverage, entity abstraction and extractor version.
Scope applies to positive and negative claims. A closed source checkout is not
a closed runtime: plugin loading, foreign code, generated source and services
need explicit models or boundaries.

The general model permits these features. An individual analysis profile may
leave them unresolved. Representability, extraction support and a soundness
guarantee are three different levels of support.

## 3 Entity identity

Use a typed universe \(U\), with distinguished sorts:

| Sort | Examples | Identity and precision |
|---|---|---|
| Artifact/container | File, package, module, generated artifact | Content revision plus logical identity; module and file need not coincide |
| Declaration | Function, type, parameter, field, exported symbol | Revision and source anchor; names alone are not IDs |
| Occurrence | Call, reference, access, import, registration site | A particular source occurrence, including a role/disambiguator if spans coincide |
| Abstract resource | Object field, module state, table, queue, configuration key | Abstraction identity and concretization; object instances and keys may be merged only explicitly |
| Value/key/type | Route key, constant, type expression, protocol identifier | Tagged value and interpretation; equal text across domains need not mean identity |
| Runtime event | Invocation, return, access, message, test execution | Run identity and event identity; repeated source visits are distinct |
| Evidence item | Source slice, trace record, derivation, test result | Producer, version, content binding and observation conditions |
| Boundary | Identified external entity or unresolved target | Distinguish known identity with missing body from unknown identity |

Subtypes are permitted; site roles need not be mutually exclusive. Source
entities have a source-anchor map, possibly partial for synthetic entities.
Generated entities retain their generating artifact/rule rather than invented
source coordinates. Runtime events have a partial origin map to source sites.
Cross-revision correspondence is an explicit relation and can be ambiguous.

Query comparisons across worlds require a common typed answer domain or an
explicit alignment map. Fresh allocations and unknown external entities do not
acquire shared identity merely because two worlds use the same display name.
The finite reference core fixes one domain before enumerating worlds.

For an abstract resource \(\ell\), \(\gamma_\sigma(\ell)\) identifies the concrete
locations/resources it represents under the profile. Object identity, key,
version and time can matter. A field declaration is not itself a unique runtime
storage location. A shared-resource edge does not establish that two accesses
touch the same concrete cell in a compatible execution.

## 4 Relations are the semantic core

A relation schema assigns each predicate \(r\) a finite arity \(k_r\), typed
signature \(T_{r,1}\times\cdots\times T_{r,k_r}\), a context signature and an
interpretation. In a world and context \(c\),

\[
R_r^*(w,c)\subseteq U_{T_{r,1}}\times\cdots\times U_{T_{r,k_r}}.
\]

Context can identify a lexical scope, receiver abstraction, build profile,
invocation, trace interval or test environment. An omitted context is not
automatically universal: the relation specification must say whether omission
means existential projection, an explicit default, or an unresolved variable.
The table below makes context visible as an argument where helpful for joins.
A concrete schema may equivalently encode that context as a relation index;
it must retain the same variables and compatibility conditions when evaluating
a query. The finite core expects such arguments to be supplied ground entities.

Relations that are useful for navigation include the following. Their names
describe proposed contracts, not newly available tool commands.

| Family | Representative predicate and direction | Interpretation boundary |
|---|---|---|
| Structure | `contains(parent, child)`; `owns(callable, site)` | Lexical structure; immediate parent differs from executable owner |
| Binding | `binds(reference, declaration, scope)` | Scope resolution, not feasible execution |
| Modules | `imports(site, module)`; `exports(module, name, declaration)` | Declared module/linking behavior under a build profile |
| Calls | `may_target(site, callable, context)` | Some allowed execution invokes this target at this site/context |
| Types | `has_type(entity, type, context)`; `implements(type, interface)`; `overrides(method, method)` | Declare whether source annotation, inferred type or runtime observation |
| Construction | `constructs(site, type, context)` | Candidate/possible construction; not a universal alias relation |
| State | `may_read(site, resource, context)`; `may_write(site, resource, context)` | Possible access to the resource abstraction; both arrows point toward storage |
| Flow | `value_flow(source_site, sink_site, context)`; `controls(condition, site, context)` | Defined by a particular data/control analysis; not generic proximity |
| Wiring | `registers(site, registry, key, handler, condition)` | Participants of one registration must remain associated |
| Configuration | `configures(binding_site, key, consumer, profile)` | Distinguish a declaration, a selected value and an observed effect |
| Build/external | `build_depends(artifact, artifact, profile)`; `communicates(site, endpoint, protocol)` | Dependency or communication model must be supplied |
| Tests | `test_references(test, entity)`; `observed_executes(run, event)`; `checks(test, contract)` | Static references, trace coverage and an asserted contract are different |
| Change | `corresponds(old_entity, new_entity, mapping)`; `historically_cochanged(a,b,window)` | Matching/correlation, not proof of causal impact |
| Search/documentation | `mentions(artifact, term)`; `documents(artifact, entity)` | Evidence for discovery; similarity scores do not become semantic dependence |

No global untyped `depends_on` predicate is the default. A tool can expose such
a summary only with a declared union or query of named relations and preserved
reasons. Directions used for navigation may be inverses of semantic directions.

### 4.1 Why binary graphs are views

For binary relations, use the attributed directed multigraph of the earlier
draft. For an n-ary assertion, introduce one assertion node and role-labeled
incidence edges to its participants. Each incidence edge retains its argument
position. Repeated participants in different positions must remain distinct
incidences, and separate assertions retain separate identities. Assertion and
entity nodes use disjoint tagged namespaces even if their display IDs coincide.

For example, registrations `(registry, key1, handler1)` and
`(registry, key2, handler2)` must not become an unqualified cross product of
registry-to-key and registry-to-handler edges. Keeping the registration identity
preserves which key belongs with which handler. This is an established relational
modeling issue; the choice here keeps it explicit in the codebase graph.

### 4.2 Three call relations

For a faithful trace \(\omega\in\Omega_w\), let \(O_\omega\) be its projected
site/target pairs. The ideal possible-call relation is

\[
M^*(w)=\bigcup_{\omega\in\Omega_w}O_\omega.
\]

The extractor's candidate set \(\widehat M_\theta\) is another object. It is
not automatically a subset or superset of \(M^*\). A source binding in an
unreachable branch, a proposed target and an observed invocation consequently
remain different assertions. An observed edge gives evidence of a possible
edge only under faithful instrumentation, source mapping and scope membership.

## 5 Assertions, evidence and incomplete knowledge

An assertion record contains an ID, predicate, participants, context/guard,
revision, polarity, evidence references, producer/rule version and status.
Keep the asserted relation separate from its warrant. Typical warrants include
literal source structure, a heuristic resolver result, an observed event and
a certified analysis consequence. An uncalibrated numeric score is metadata,
not a probability or a semantic inclusion guarantee.

Let \(\mathcal E\) be the available evidence base. A declared evidence
interpretation determines a nonempty set \(\Gamma(\mathcal E)\) of admissible
worlds. Only statements accepted as constraints by that interpretation restrict
this set. Heuristic proposals can guide search without eliminating worlds.
Conflicting hard constraints produce an inconsistency requiring diagnosis;
they must not yield every answer by vacuous truth. The actual world lies in
\(\Gamma(\mathcal E)\) only under the stated evidence-correctness assumptions.

For a query \(Q\) whose answers are ground tuples over a fixed domain, define

\[
\operatorname{certain}(Q,\mathcal E)=
  \bigcap_{w\in\Gamma(\mathcal E)}Q(w),\qquad
\operatorname{possible}(Q,\mathcal E)=
  \bigcup_{w\in\Gamma(\mathcal E)}Q(w).
\]

These are set-valued answer bounds, not necessarily a complete representation
of what is known. Conditional and existential facts can carry information
that neither ground-tuple list preserves. Different unknown objects must not
be silently merged into one boundary node. Incomplete-database work supplies
the precedent and warns that certainty depends on the answer language and
semantics. [@libkin2014certain]

Evidence and admissible worlds are observer-relative. The backend may possess
\(\mathcal E_B\), while the agent has only the evidence delivered through its
allowed observations and still available in state \(m_t\). The agent's decision
criterion must use worlds consistent with \(m_t\), the task and its permitted
prior information, not silently substitute the backend's smaller world set.
A retained server-side source range is not automatically retained agent evidence.

In a bounded profile, certified relation bounds
\(R_r^-\subseteq R_r^*(w,c)\subseteq R_r^+\) can be useful. Every inclusion
needs a common entity domain, scope and justification. A heuristic graph is
not an upper bound merely because its edges are called candidates.
Open external domains may prevent any finite useful upper bound.

### 5.1 Absence and completeness

An empty result can mean no matching known fact, insufficient scope, unresolved
analysis, a response cutoff, or a certified absence. Return these separately.
An absence certificate needs a relation, domain, context, revision and coverage
claim. A page with no further items establishes pagination completion only;
it does not establish extractor completeness or runtime impossibility.

### 5.2 Provenance and conditions

A query answer should retain which assertions and rules support it. Alternative
derivations combine as alternatives; premises required together combine as a
conjunction. Provenance semirings provide established algebraic foundations
for this distinction. This model can begin with Boolean lineage while keeping
rule/evidence identities. [@green2007provenance]

Lineage is not a probability calculation. Shared premises, common resolver
failures and incompatible contexts destroy naive independence assumptions.
A conjunction of conditions must be checked in one compatible interpretation
when the query claims joint feasibility. Cyclic rules use an explicitly chosen
least-fixed-point semantics; a finite graph need not have finitely many distinct
recursive proof trees.

## 6 Queries, paths and abstractions

The core query language uses typed selection, projection, union, inverse
relations, joins with shared variables, and bounded traversal. A profile can
add recursive reachability, negation, aggregation or ranking with their own
semantics and computational assumptions. Query evaluation and answer ranking
are separate: changing a rank must not change what an edge asserts.

An investigation query can deliberately return broad candidate associations.
A claim about a feasible execution needs compatible execution/context witnesses.
The labels and output contracts must make this distinction visible.

Here a path means a directed walk: repeated vertices are allowed, as in
recursive calls. A query for a simple path must add a distinctness constraint.

### 6.1 Two different losses of compatibility

First, a callable-to-file projection can merge distinct intermediate functions.
The projected path `A → B → C` can use one function of B for its incoming edge
and another for its outgoing edge, without a fine callable path. Retain the
fine witnesses and refine only when the question requires them.

Second, even exact semantic may edges can come from different executions.
`a → b` under one argument and `b → sink` under another do not establish a
single feasible execution from a to sink. Preserve context variables or return
the result explicitly as a context-insensitive candidate path.

Even matching run IDs are insufficient for a call-chain claim: the callee
activation of one edge must match the caller activation of the next. For
value-flow claims, value versions and appropriate ordering must match too.
An execution can contain two unrelated activations of the same source function.

Both coarse views can still guide useful source reads. The guarantee is tied
to the query interpretation, not to whether the display looks like a path.

### 6.2 Elementary obligations for the query layer

The following elementary written arguments state the contracts. The
[saved finite checks](../experiments/dependency_memory/results/codebase_graph_model_2026-11-14/README.md)
exercise their representation, positive-conjunction and bounded-walk instances.
These are established mathematical ingredients, not novelty claims. General
implementation and extraction correctness do not follow from them.

**P6, incidence reconstruction.** If each assertion node has exactly one typed
incidence for each ordered argument position, decoding those incidences
reconstructs its n-ary tuple. Conversely, the encoding reconstructs the same
assertion identities and incidences, up to collection ordering. This follows by reading the unique value
at each position. Dropping assertion IDs or positions violates the premises.

**P7, positive query bounds.** For instances over the same domain and schema,
\(I^-\subseteq I\subseteq I^+\) implies
\(Q(I^-)\subseteq Q(I)\subseteq Q(I^+)\) for positive relational queries.
Proof is by structural induction: selection, projection, union and join preserve
inclusion. A bounded composition of these operations does too. For finite-domain
positive recursive rules, iterate the monotone immediate-consequence operator
from the empty derived relations; induction on iterations gives the same
inclusion at the least fixed point. Negation and top-k ranking are outside
this proposition. Bounds can be loose because they forget correlations.

**P8, lifting a displayed path.** Fix a coarse path of length k, with k at least
one, and let
\(W_i\subseteq U\times U\) be the fine edge witnesses of its i-th arc. A fine
path realizing those arcs exists exactly when
\(W_1(x_0,x_1)\Join\cdots\Join W_k(x_{k-1},x_k)\) is nonempty. In one direction,
the path supplies a satisfying assignment; in the other, a satisfying assignment
supplies compatible consecutive edges. This is structural lifting only. A
single-execution claim additionally requires all witnesses and conditions to
be jointly realizable; pairwise semantic may edges do not provide that premise.

**Counterexample obligation.** The reference checks must include incompatible
conditions, false joins after file projection, loss of n-ary association,
nonmonotone absence queries and alternative derivations. Passing positive cases
alone cannot validate the distinctions this model relies on.

## 7 Agent observations and tool contracts

An operation has explicit inputs, backend access, query semantics, output
selection and resource charges. The response has five components:

\[
o=(\text{answers},\text{witnesses},\text{source handles},
   \text{coverage/unknowns},\text{continuation}).
\]

Its revision and scope are mandatory. Every field actually visible to the agent
is an information channel, including names, paths, hashes, scores and failures.
The backend graph is not automatically an agent observation. Nor is a record
of previously delivered source proof that an agent remembers or understood it.

An output budget is a serialization constraint. Truncating a set-valued query
must preserve the distinction between omitted answers and unknown relations.
Budgeted packets should include the selected answer's supporting source or
handles to read it, with enough provenance to identify what remains unverified.
Minimal source snippets may omit a governing branch or declaration; their scope
must be visible. Source read, query explanation and candidate ranking can be
separate operations without exposing backend implementation details to users.

Initial tools to derive from this common model are:

| Tool design | Query/evidence requirement | Agent decision it supports |
|---|---|---|
| Locate | Search artifacts and declarations; explain matches and scope | Choose initial seeds |
| Neighborhood | Typed incoming/outgoing relations with fine witnesses | Choose callers, dependencies or consumers to inspect |
| Implementations | Bindings, types, overrides and registration contexts | Identify plausible implementations |
| State users | Join accesses through a declared resource abstraction | Inspect other readers/writers or invariants |
| Explain connection | Relation sequence, shared participants and conditions | Assess why two pieces of code may be related |
| Candidate tests | Separate mentions, references, fixture links and runtime evidence | Select checks while retaining unresolved coverage |
| Read/refine | Literal versioned source and finer identities/contexts | Verify a candidate or disambiguate a coarse view |

Their [concrete contracts](CODEBASE_MODEL_TOOL_CONTRACTS.md) specify inputs,
query composition, permitted inferences and failure/coverage behavior. These
are designs, not additions to the current MCP menu. The existing map/read/state and CLI tools are partial instances;
their current [availability and limits](../docs/AGENT_TOOLS.md) remain authoritative.

## 8 Tasks, understanding and information

A task \(q\) supplies allowed actions \(\mathcal A_q\), a loss
\(L(q,w,a)\), and any acceptance/validation contract. Multiple actions can be
acceptable. A valid patch need not match a reference patch or require knowing
one designated hidden fact. Explanations and navigation tasks also need an
acceptance criterion; subjective confidence is not enough.

At step t, a policy observes the task, allowed initial information and its
accessible history/state, then chooses a tool operation or terminal action.
The policy class \(\Pi\) states reasoning, memory and tool restrictions. Ideal
unbounded inference gives an inspection-complexity benchmark, not a prediction
of an LLM's behavior. Empirical agent policies are evaluated separately.

The common-action criterion from foundation P1 governs exact evidence
sufficiency: the worlds still consistent with the observations must share at
least one acceptable action. A set of candidate symbols is therefore useful
only through what it helps discover, distinguish or validate for q.
After forgetting or compression, use the agent's actually accessible state
rather than an unavailable complete transcript in this criterion. Hidden
provider state and external archives are additional channels only if the
declared access contract permits them.

Information-theoretic quantities require a distribution over worlds/tasks and
the actual observation channel. A graph deterministically computed from source
does not introduce facts beyond that source, but can make selected facts cheaper
to retrieve or easier for a bounded policy to use. External traces or documents
can add information; their acquisition is then part of the model.
Complementary evidence need not have diminishing returns. Edge count, graph
entropy and centrality are not generic measures of task understanding.

## 9 Cost, scale and fair comparisons

Keep a resource vector rather than adding incompatible units:

\[
\mathbf C=(C_{\rm build},C_{\rm update},C_{\rm query},
           B_{\rm read},B_{\rm output},T_{\rm model},
           \Lambda_{\rm latency},M_{\rm retained}).
\]

The components require concrete definitions: CPU/time or operations for backend
work, bytes for transfers, tokenizer/provider rules for model tokens, and an
accessible-state contract for memory. Dollars require an explicit pricing map.
Repeated tasks share build costs only under a declared workload and cache
lifetime. Concurrent requests and overlapping latency need their own accounting.

For a scalarized cost c chosen with explicit conversion weights, one possible
design objective is minimizing expected whole-workload cost over \(\pi\in\Pi\)
subject to an expected loss bound. Other objectives retain the Pareto frontier
of resources and error. There is no universally optimal tool without a task
family, observation interface and cost criterion.

For asymptotic claims, specify a family of repositories/tasks and how it grows.
Relevant parameters include artifact bytes, entity/relation counts, relation
degree, relevant neighborhood size, unknown seed cost, answer/witness size,
context alternatives, missing-edge structure, update rate and workload reuse.
Adding irrelevant files and adding tightly coupled code are different regimes.

A precomputed adjacency index may make a local graph query inexpensive while
its construction reads the whole repository. An ordinary text or language-server
index can also encode relations. Comparisons should isolate access and indexing
capabilities rather than assume that one textual representation must scan every
file. Foundation P2–P5 retain their restricted comparison assumptions.

### 9.1 A conditional local-traversal bound

Here is an elementary accounting deduction, not an empirical scaling claim.
Fix a materialized relation view with N vertices, s supplied seed vertices,
and maximum eligible expansion degree \(\Delta\geq1\). Degree counts the
directed incidences actually traversed, including parallel edges and reverse
edges when the query enables them. An r-step expansion reports reached
vertices and traversal witnesses; it does not promise all induced edges among
boundary vertices or every alternative path.

Assume adjacency lookup and visited-set operations have expected constant
cost in a declared word-access model. Breadth-first traversal expands each
visited vertex at most once and examines at most

\[
K=\min\!\left(N,s\sum_{i=0}^{r}\Delta^i\right)
\]

vertices and at most \(s\sum_{i=1}^{r}\Delta^i\) incidences. These bounds follow
by induction on depth: the initial frontier has at most s vertices and each
next frontier has at most \(\Delta\) times the previous frontier's size.
Repeated endpoints only reduce the number of distinct vertices. Runtime is
bounded by the vertices and incidences actually visited plus serialization;
these upper bounds need not be tight.

To turn this into a task guarantee, additionally assume that the returned
neighborhood's evidence admits a known decoder whose action is acceptable
in every consistent world, with decoder work charged separately. Merely
assuming that a small certificate exists somewhere is insufficient, as
foundation P2 shows. Extraction must preserve the needed relationships and
payloads; an incomplete candidate graph supplies no such guarantee by default.

With fixed s, r and degree, the number of graph records inspected can remain
bounded as unrelated code grows. This is a **record-access** statement. IDs,
source bodies, conditions and witnesses have byte sizes; identifiers alone may
require logarithmically growing bit width. Charge actual bytes/tokens, seed
discovery, decoder work, construction and updates before calling it a total
speedup. Dense hubs, larger radii, missing links, long bodies or many contexts
can remove the favorable regime.

For J tasks, let B be index construction cost, U total maintenance cost, and
\(\ell_j\) local query/decision cost in one consistent scalar unit. Comparing
with a specifically defined scan baseline of costs \(n_j\), the index wins
only if \(B+U+\sum_j\ell_j<\sum_j n_j\). Another indexed baseline may already
achieve the same local bound. The research question is whether real tasks
justify the locality, evidence and cost assumptions—not whether a graph
drawing by itself proves a speedup.

## 10 Revisions and incremental maintenance

Every answer is bound to an evidence revision. Editing an artifact creates new
entities or an explicit identity mapping; the old graph does not silently become
current. Derived assertions retain their data and rule dependencies.

Invalidation needs both positive and negative dependencies. A new file can
change a formerly unresolved name or an absence claim even if no previously
cited source line changed. A rule based on all subclasses, all registrations,
or no other definitions depends on the relevant domain/coverage certificate.
Maintaining only links to supporting positive facts is insufficient in general.

An incremental implementation must state when it is equivalent to recomputing
the declared analysis. Where that cannot be justified, return stale/unknown
status or recompute the affected scope. Edits, tests and external configuration
changes belong to state transitions of the investigation, not a fixed-world
proof that quietly assumes immutable evidence.

## 11 Assumptions and feature profiles

Each concrete tool/profile must declare the following choices. A supported
representation does not imply that its extractor or solver is implemented.

| Choice | Why it can change the answer or cost |
|---|---|
| Open versus closed dependency/environment boundary | Determines whether absent targets are meaningful |
| Lexical versus resolved versus observed identity | Changes what joins and references are justified |
| Context/receiver/object/key sensitivity | Trades merged candidates for larger graphs and more expensive queries |
| Build/configuration/feature selection | Some definitions and registrations never coexist |
| Exceptions, callbacks and lifecycle phases | A flat call graph can lose order or activation conditions |
| Aliasing and mutation abstraction | Shared names may not be shared cells; one cell can have many names |
| Concurrency and external services | Requires ordering/consistency assumptions beyond a sequential trace |
| Macros, code generation and foreign languages | Requires expansion/bridge provenance or explicit boundaries |
| Recursive and higher-order behavior | Requires a fixpoint/context policy; finite source need not imply finite behavior |
| Tests, fixtures, parameters and oracles | Candidate links, executed coverage and bug detection are different |
| Source and index revision | Determines whether a witnessed answer still applies |
| Query negation and completeness | An absent fact is not automatically a negative fact |
| Seed discovery and source recoverability | Can dominate the cost of acquiring sufficient evidence |
| Agent memory and reasoning class | Determines whether retrieved evidence becomes usable evidence |
| Query/workload distribution | Required for expected costs, probabilities and information measures |

Keep assumptions local to the claim that needs them. Profiles may range from
lexical navigation to context-sensitive static analysis and recorded runtime
evidence. Their outputs can coexist if relation meaning, scope and provenance
remain explicit. No universal completeness guarantee is required merely to
offer a candidate navigation tool.

## 12 Foundational release and remaining gates

The [review](CODEBASE_MODEL_REVIEW_2026-11-14.md) records the status of these
foundational-release requirements and the boundaries that remain open:

1. One coherent definition of relations, evidence, views, observations and costs.
2. A reviewed assumption/feature matrix, including unresolved boundaries.
3. Concrete tool contracts derived from shared relations, not unrelated heuristics.
4. At least three source-grounded navigation walkthroughs, including a case
   where additional graph expansion contributes little.
5. Written arguments and independent finite checks for the core representation
   and query properties, including adversarial counterexamples.
6. A bounded literature comparison with provenance for source examples.
7. Repository checks, updated navigation and an explicit review of remaining gaps.

The offline reference core now implements typed facts, positive conjunctions,
Boolean lineage, incidence encoding, witnessed projections and finite
possible-world answers. Its 15 focused tests pass, including adverse examples.
Its exhaustive finite report covers 30 incidence cases, 768 query-bound checks
over 256 nested relation triples, 2,304 comparisons with complete-assignment
evaluation and 32,768 path-lifting configurations. These are authored
deterministic cases, not independent agent trials or extracted-program coverage.

Production extraction, source-profile conformance, incremental maintenance,
probability calibration and broad scaling results remain further research.
The first implementable step is a shared response contract for an existing
source relation profile, followed by task-specific evaluation with construction,
seed discovery, updates and ordinary indexed baselines charged fairly.

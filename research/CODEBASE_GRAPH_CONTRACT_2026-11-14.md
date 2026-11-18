# Codebase graph specification, draft 0.2

November 14, 2026. This is the graph-definition iteration requested after
[foundation v0.1](CODEBASE_EVIDENCE_MODEL_2026-11-13.md). It specifies objects,
relation meanings and projections before further speedup arguments. Status:
**proposed definitions and authored explanatory examples**, not an extractor,
an experiment, independently certified theorems or evidence of agent gains.
Claim C81 and the foundation's five restricted propositions retain their scope.

The [central model draft 0.3](CODEBASE_MODEL.md) is now the maintained entry
point; this companion preserves the preceding definitions and illustrations.

The intended application is agent understanding and navigation: identify
related code, inspect the evidence, choose the next action and validate a change.
The later November 14 [navigation audit](CODEBASE_NAVIGATION_MODEL_AUDIT_2026-11-14.md)
clarifies that this draft is the relation-semantics core, not a complete model
of useful agent tools. The audit adds a task-oriented relationship inventory
and a concrete source example; proposed query operations remain unimplemented.

The working object is a family of typed graphs over a pinned codebase, with
explicit maps between them. A single picture can display several layers, but
their relations keep different meanings. A source relation, an analysis
candidate and an event in an execution must remain distinguishable.

## 1 Scope and identity

Fix the following parameters before interpreting a graph:

| Parameter | Meaning |
|---|---|
| \(R_\rho\) | Repository snapshot at revision \(\rho\), with included files and dependency boundaries |
| \(\Sigma\) | Declared language/runtime semantics, external-library models and supported constructs |
| \(\Omega\) | Admissible executions: entry points, inputs, configurations, environment and scheduling assumptions |
| \(\theta\) | Extractor versions, resolution rules, exclusions and abstraction choices |

These choices are part of the model. A closed repository does not automatically
give a closed execution environment. Reflection, generated code, plugins and
foreign calls need models or explicit boundaries. The diagrams below use a
small, sequential, Python-shaped language with ordinary functions and maps;
they exclude rebinding, monkey patching, overloaded map operations and reflection.
They are hand-authored illustrations, not output from Python analysis or CodeGraph.

Use the finite, disjoint carrier sets

\[
V=C\uplus D\uplus S\uplus L\uplus B.
\]

| Set | Entities | Identity rule |
|---|---|---|
| \(C\) | Files and logical containers such as modules/packages | Revision plus canonical container identity; a module is not necessarily one file |
| \(D\) | Declarations, including callables, types, parameters and fields | Revision, source anchor, kind and disambiguator |
| \(S\) | Source occurrences: call, reference, read, write and import sites | Revision plus occurrence anchor; two calls to the same function are two sites |
| \(L\) | Abstract memory locations or resources | Named abstraction and abstract location ID |
| \(B\) | External or unresolved boundaries | Boundary kind and origin, without an invented concrete target |

A site can have multiple roles, such as both reading and writing. Its roles are
attributes, not a reason to duplicate its identity. Synthetic declarations,
such as module initialization, carry explicit synthetic origins. Names are
labels; two declarations called `get` are not the same node. Cross-revision
matching is a separate relation, not equality of nodes.

Callables form \(D_{\rm fn}\subseteq D\). For modeled executable sites, define
\(\operatorname{owner}:S_{\rm exec}\to D_{\rm fn}\) as the innermost lexical
callable, using a synthetic initialization callable where needed. Lexical
ownership is different from the runtime caller. An occurrence under an
unsupported ownership construct remains explicitly unresolved.

An abstract location is different from a field declaration. The field `items`
can describe storage on many instances. A location abstraction specifies a
concretization \(\gamma:L\to 2^{\mathit{Addr}_\Omega}\), where concrete addresses
include object identity and storage slot across the declared executions.
Grouping all instances, all keys, or all versions of a resource is an explicit
loss of precision. External databases and configuration resources need their
own identity and access semantics; source spellings alone do not identify them.

## 2 The graph and its assertions

Each layer is a typed, attributed directed multigraph

\[
G=(V,E,s,t,\tau_V,\tau_E,\alpha).
\]

Here \(s,t:E\to V\) give endpoints, the two \(\tau\) maps give primary node and
relation types, and \(\alpha\) carries attributes. Subtypes and site roles impose
the more specific domain/codomain constraints below. Distinct edge identities
preserve separate sites and evidence even when endpoints agree. A relation set
used in a theorem is the appropriate projection of these edge records.

| Relation | Direction | Intended assertion |
|---|---|---|
| `contains` | Container/declaration/site → immediate lexical child | Lexical structure in the modeled source; acyclic, separate from imports |
| `owns` | Callable → executable site | The site has that lexical owner; not necessarily executed |
| `binds` | Reference site → declaration | Name binding under the declared scope rules; not execution feasibility |
| `candidate_target` | Call site → callable or boundary | An extractor proposes this target; no general inclusion guarantee |
| `may_target` | Call site → callable | Some execution in \(\Omega\) invokes this callable at this site |
| `may_read`, `may_write` | Access site → abstract location | Some declared execution accesses storage in that location's concretization |
| `imports` | Import site → module or boundary | Declared module-resolution relation; not a claim that all module code executes |

`contains` is a forest on the selected lexical entities with a declared root
convention. Shared logical membership, inheritance and dependency cycles use
other relations. `owns` can be derived from lexical containment; it is not the
same as an immediate-parent edge. All displayed omissions must be declared:
the explanatory views below omit most expressions, parameters and syntax.

An assertion record needs: relation, endpoints, revision, source/evidence
anchors, producing rule/version, scope, and evidence status. Optional guards
retain context restrictions. A guard is a formal predicate only if its language
and interpretation are declared; free text is explanatory metadata. A score
remains a score until a calibration model justifies a probability interpretation.

Unknown and external are different: an identified external function may have
known identity but unavailable body; an unresolved call has unknown target.
An unresolved boundary records missing knowledge. It must not silently act as
one universal callable that joins all unresolved calls into invented paths.

## 3 Source, candidates and executions

Keep three kinds of evidence and a semantic reference separate:

1. \(G_{\rm src}(R_\rho)\): syntax, ownership and declared bindings.
2. \(\widehat G_\theta(R_\rho)\): analysis assertions, with heuristic and certified
   relations explicitly distinguished. It may reuse the source nodes.
3. \(T_\omega\), for \(\omega\in\Omega\): a runtime **event graph**. Repeated
   visits to one source site produce different event identities. Calls, returns,
   reads, writes and order belong here; their exact event schema is an extension.
4. \(G^*_{\Sigma,\Omega}\): ideal relations specified by the semantics, whether
   or not they can be computed by the chosen extractor.

A partial map from runtime events to source entities records their origins.
Unmapped native or generated events remain boundaries. Define the projected
observed call relation

\[
O_\omega=\{(c,f):\text{an invocation event in }T_\omega
                  \text{ maps to source call site }c\text{ and callable }f\}.
\]

On the modeled entity domain, the reference relation is

\[
M^*_{\Sigma,\Omega}=\bigcup_{\omega\in\Omega}O_\omega.
\]

Consequently, a faithful observation of a declared execution gives
\(O_\omega\subseteq M^*_{\Sigma,\Omega}\). This inclusion is definitional;
instrumentation coverage and correct source mapping are separate obligations.
A candidate relation \(\widehat M_\theta\) has **no default inclusion direction**.
Calling it a sound overapproximation requires
\(M^*_{\Sigma,\Omega}\subseteq\widehat M_\theta\) on a common domain. A candidate
may otherwise omit real targets, include impossible targets, or do both.
Coverage claims involving boundary nodes require a concretization for those
nodes; ordinary named-node set inclusion is insufficient.

Even a direct source binding need not be a feasible call: in this language,
`if False: f()` contains a reference to `f` but contributes no observed
invocation. Conversely, no call seen in one run does not mean no possible call.
Store the evidence type rather than assigning every edge a vague confidence.

## 4 Projections and admissible paths

A callable call graph can be derived from a chosen site-target relation \(M\):

\[
E_{\rm call}(M)=\{(\operatorname{owner}(c),f):(c,f)\in M\}.
\]

Retain \(c\) and its evidence as edge witnesses, even if a display aggregates
parallel edges. Choosing candidates, semantic may edges or one trace's edges
gives three different call graphs. Symmetrizing one of them creates a navigation
graph; its reverse arcs do not assert reversed execution.

For a declared assignment \(p:D_{\rm fn}\to C\), a file/module view uses
\((p(a),p(b))\) for each callable edge \((a,b)\). Specify what happens to
self-edges and multiplicity. A many-to-one projection loses internal identity;
a path in the coarser picture needs compatible fine witnesses before being
interpreted as a callable path. Example C makes the lost identity visible.
Such a coarse path can still guide an agent to a useful file. Its use for
navigation does not require claiming that it is one executable call chain.

A path query must declare its relation sequence. For instance,

\[
a\xrightarrow{\rm owns}w\xrightarrow{\rm may\_write}\ell
 \xrightarrow{\rm may\_read^{-1}}r\xrightarrow{\rm owns^{-1}}b
\]

selects callable pairs that might interact through an abstract resource.
The inverses are explicit: both original access edges point **toward** the
resource. This query establishes shared abstract storage, not an actual
write-to-read event, causal influence or a bug. A temporal/aliasing model and
compatible execution witnesses are needed for those stronger interpretations.
Do not run reachability on a type-erased union and call every result a dependency.

There is a second compatibility problem even before coarsening: each semantic
may edge has its own existential execution witness. A chain of such edges does
not imply one execution realizes the whole chain. For example:

```python
def entry(flag):
    if flag:
        a()
    else:
        b(True)

def a():
    b(False)

def b(v):
    if v:
        sink()
```

With executions starting at `entry` for either Boolean flag, `a → b` and
`b → sink` each occur, but no invocation of `a` reaches `sink`. Context-sensitive
nodes or constraints may preserve the distinction; this draft does not assume
that all path feasibility can be decided.

## 5 Three visual examples

These small examples accompany the interactive explanation. Their graphs are
manually specified under the assumptions above. Counts and paths here describe
the authored objects, not measurements of an extractor or coding agent.

### A. One call site, two possible targets

```python
def run(mode, x):
    target = fast if mode == "fast" else safe
    return target(x)  # call site c1

def fast(x):
    return x + 1

def safe(x):
    return x - 1
```

Let `mode` range over `fast` and `safe`, and `x` over integers. The displayed
source nodes are `run`, `c1`, `fast`, `safe`. `owns(run,c1)` is lexical;
\(M^*=\{(c1,fast),(c1,safe)\}\). A single illustrated execution uses one target.
The two target edges describe alternatives, not two calls in every execution.

```mermaid
flowchart LR
    run["run: callable"] -->|owns| c1["c1: target(x)"]
    c1 -. "may target: mode fast" .-> fast["fast: callable"]
    c1 -. "may target: mode safe" .-> safe["safe: callable"]
```

### B. A dependency missed by calls alone

```python
class Cache:
    def put(self, k, v):
        self.items[k] = v  # write site w1

    def get(self, k):
        return self.items[k]  # read site r1
```

Assume one initialized `Cache` instance with a plain map and executions that
may call these methods in either order using integer keys and values. The
location `items[*]` groups that instance's map entries. The diagrams show the
entry access and omit evaluation of the receiver and attribute lookup.
There is no call edge between `put` and `get` in this example. Both access edges
point to `items[*]`; only the explicitly derived potential-influence view
reverses the read relation. Matching keys and an appropriate write/read ordering
can create actual communication, while different keys or overwritten values
need not. A field declaration alone would not encode those conditions.

```mermaid
flowchart LR
    put["put: callable"] -->|owns| w1["w1: write site"]
    w1 -->|may write| items["items[*]: abstract location"]
    get["get: callable"] -->|owns| r1["r1: read site"]
    r1 -->|may read| items
```

### C. Collapsing nodes can invent an apparent route

Consider this declared callable-edge set with no other callable edges:

```text
file A                 file B                 file C
A.entry  ------------> B.helper
                       B.other  ------------> C.db
```

The callable view contains no path from `A.entry` to `C.db`: `B.helper` has
no outgoing edge. The file projection contains `A → B → C`, because the two
different members of B become one node. Each coarse edge has a witness, but
those witnesses do not join at the callable level. This tiny authored object
is a reason to retain member and call-site witnesses when navigating file views.
It does not imply all useful coarse abstractions are invalid.

## 6 Relation to existing systems

The typed-multigraph representation and call-site nodes are established choices.
Joern's CPG specification defines layered graph schemas with endpoint constraints
and separates call occurrences from methods. Its call relation connects a site
to a method; unresolved dynamic targets can remain unspecified. Our proposed
evidence statuses and interpretation rules are research choices, not a claim
of a new graph representation. [@joern-cpg-spec11]

CodeQL's Python documentation distinguishes syntax nodes from control-flow
nodes and permits several flow nodes for one source construct. That is a useful
precedent for declaring which identities a view preserves. This draft's runtime
event graph is a separate object, not a renaming of a static control-flow graph.
[@codeql-python-control-flow]

For CodeGraph, retain the
[existing pinned review](../sources/CODEBASE_MODEL_SOURCES_2026-11-13.md).
Its inspected schema represents call-site coordinates on edges; the proposed
explicit site nodes are an alternative representation, not a finding that
CodeGraph necessarily loses all site identity. The reviewed resolution and
ranking code do not by themselves certify \(M^*\subseteq\widehat M_\theta\).
No new source execution or current-release compatibility claim is made here.
[@codegraph-f72c9d2]

The [focused source addendum](../sources/CODEBASE_GRAPH_SOURCES_2026-11-14.md)
records the exact documentation sections consulted for this iteration.

## 7 What must be fixed before a speedup statement

Attach an access interface \(\mathcal A\) and resource accounting to the selected
graph: operations, initial observations, source payloads, indexing, updates,
output sizes, batching and retained memory. Materialized outgoing adjacency and
reconstructing neighbors by scanning source are different access models even
if they describe the same graph. These costs are defined in
[foundation Sections 3–5](CODEBASE_EVIDENCE_MODEL_2026-11-13.md#3-tools-and-information-available-to-the-investigator).

The next comparison should freeze: (a) task and accepted answers; (b) node
granularity and relation semantics; (c) entity/edge coverage and unknowns;
(d) projection and compatible-witness rules; (e) initial seeds; and (f) operations
and units of cost. Only then choose a repository family with a growing size
parameter. Fewer displayed nodes or a short graph path alone is not a speedup.

For the information-theoretic extension, distinguish the reference graph from
the observed graph. \(\Omega\) is a set, not a probability distribution: entropy
and mutual information additionally require a law on worlds, tasks and channels.
If a coarsening merges worlds that require incompatible answers, its suitability
depends on whether source reads or other observations can recover the distinction.
This connects to C81's common-action criterion without assigning an invented
probability to an edge or a generic entropy to a repository.

The next concrete milestone is three worked navigation questions on pinned
repositories, as specified in the [audit](CODEBASE_NAVIGATION_MODEL_AUDIT_2026-11-14.md).
Connect each question to relation queries and inspectable source evidence,
including a local task where expansion adds little. Use the walkthroughs to
freeze a small relation/query contract; then add conformance fixtures with
occurrence IDs, witnesses, omissions and trace projections where applicable.
Only then compare a relation-specific task and an explicit access-cost model.
Control-flow contexts, concurrency, edits across revisions and calibrated
uncertainty remain explicit extensions; they are not silently supplied by this
draft. No new model experiment is authorized or launched by this specification.

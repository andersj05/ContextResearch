# A mathematical model of codebase evidence acquisition

Version 0.1, November 13, 2026. Research foundation with elementary written
proofs, explicit restricted models, and open extensions. Claim C81 records this
scope. The propositions below are not claims of mathematical novelty or measured
coding-agent improvement.

The [central model](CODEBASE_MODEL.md) is now the maintained entry
point. This dated foundation retains the original scope of P1–P5 and C81.

The question is how the structure of a repository and the capabilities of its
tools determine the cost of obtaining enough evidence for a coding decision.
A useful theory should predict both advantages and failures: when dependencies
guide a cheap investigation, when discovery dominates the cost, when a bundle
beats sequential reads, and when an extracted graph omits a necessary distinction.

The foundation separates **program meaning**, **extracted representation**, and
**permitted observation**. These are different objects. A static graph can be an
accurate representation of syntax while remaining incomplete for a behavioral
question. An index can inspect the entire repository while exposing only a small
packet to the investigator. A small sufficient packet can be expensive to find.

This extends the project's [decision-theory design](DECISION_THEORY_FOR_CODEBASE_TOOLS_2026-11-06.md)
and [finite inspection model](../experiments/dependency_memory/codebase_policy/MODEL.md).
The earlier [collision auditor](COMPACTION_COLLISION_AUDIT_2026-09-21.md) already
handles multiple valid actions and costly recovery. Those established ideas are
retained here, with explicit graph extraction, discovery, preprocessing, and
downstream-agent boundaries. The [source review](../sources/CODEBASE_MODEL_SOURCES_2026-11-13.md)
identifies the relevant prior work and the pinned CodeGraph implementation.

## 1 Worlds and coding tasks

A **world** \(w\in\mathcal W\) specifies a repository revision \(X_w\), dependency
versions, relevant configuration and environment, and the scope in which program
behavior is interpreted. The scope might be a finite input domain, a specified
execution, or a language semantics with stated assumptions. Environment facts
that can affect the answer belong in the world even when they are unavailable
to the investigator.

A task \(q\in\mathcal Q\) has an action space \(\mathcal A_q\) and a loss
\(L_q(w,a)\geq0\). Its acceptable actions are

\[
\operatorname{Acc}_q(w)=\{a\in\mathcal A_q:L_q(w,a)=0\}.
\]

Several patches can be acceptable. A unique target answer \(f_q(w)\) is a useful
special case, not a requirement of the framework. Passing a specified test suite
defines acceptance under that suite; it does not establish correctness for all
inputs. A task may also be unachievable with the allowed actions or observations.

Examples include identifying an active backend, finding all callers in a declared
static analysis, choosing between candidate repairs, or producing a patch that
satisfies a specified behavioral contract. Each example must declare its own
acceptance condition. We do not equate these tasks merely because all use source.

For the first propositions, \(\mathcal W\) and \(\mathcal A_q\) are finite, source
is fixed during inspection, observations are deterministic, and policies must
terminate. The investigator knows the model and allowed observations, but not
the realized world. This is an ideal analysis model. Inferring that model from
an unfamiliar repository is additional work.

## 2 Graphs as representations of specified relations

An extracted graph is a typed, attributed directed multigraph

\[
\widehat G_\theta(X_w)=(V,E,s,t,\tau_V,\tau_E,\alpha),
\]

where \(s,t:E\to V\) give endpoints, \(\tau_V,\tau_E\) give node and edge types,
and \(\alpha\) holds attributes such as source locations, signatures, extraction
rules, and unresolved references. Separate edge identities permit distinct call
sites between the same pair of symbols. A source location refers to a revision;
reading it is an observation, not automatically free information.

The parameter \(\theta\) includes parser and resolver versions, supported
languages, exclusions, and graph-construction rules. Nodes may include functions,
types, configuration entries, tests, or explicit external boundaries. No one
choice of granularity is presumed optimal.

Correctness is relative to a **relation specification**. For example, distinguish
an explicit syntactic call, a candidate statically resolved target, a call possible
under the declared semantics, and a call observed in one execution. For a chosen
semantic relation \(R^*_j(w)\), a sound overapproximation requires

\[
R^*_j(w)\subseteq\widehat R_j(w)
\]

over a declared domain and identification of entities. An observed trace usually
provides a different kind of evidence: it records executions that occurred within
its coverage. A missing trace edge does not exclude other executions. A heuristic
candidate graph supplies neither inclusion direction without further analysis.

An edge should therefore retain its relation, provenance, revision, applicable
scope, and resolution status. A resolver score is a ranking attribute unless a
calibration study gives it a probability interpretation. False positive and
false negative rates, when used, need a reference relation and sampling law.

A simple boundary example is changing a function from `return 1` to `return 2`.
Its function/call topology can remain identical while its output changes. A
topology-only representation cannot answer that output question on both versions.
Retaining the body or allowing a source read can restore the distinction. The
claim is about a specified representation and task, not an inherent inability
of graphs to carry program information.

Abstract interpretation supplies an established framework for relating program
abstractions to semantics. IFDS supplies a precise graph-reachability formulation
for a restricted class of interprocedural dataflow problems. Neither result
automatically certifies a new parser or resolver. [@cousot1977abstract;
@reps1995reachability]

## 3 Tools and information available to the investigator

A tool system \(\mathcal T_\theta\) consists of a preprocessor, stored index,
permitted operations, observation rules, and costs. Its internal state may contain
the graph and source that the investigator has not yet seen. For the deterministic
core, an operation \(u\) returns

\[
o=O_\theta(w,h,u),
\]

where \(h\) is the preceding interaction history. The observation includes every
returned field: source, paths, scores, identifiers, hashes, errors, and continuation
markers. Visible timing or other channels also belong in the access contract.
The external accounting ledger is not an investigator observation unless exposed.

An initial observation \(z_0(w,q)\) specifies what is available before the first
operation. The history is \(h_t=(q,z_0,u_1,o_1,\ldots,u_t,o_t)\). A policy chooses
another permitted operation or a terminal action using only its available state.
It cannot access evaluator labels, the realized world identity, or hidden index
contents by definition.

The initial observation is particularly important in finite models. A revision
hash can identify the entire world if the investigator knows a lookup table of
all candidate revisions. A graph exposed upfront may also distinguish worlds
before any charged source read. Such information must be counted or withheld
explicitly; it cannot be ignored because it looks like metadata.

| Operation | Observation to model | Work to account for |
|---|---|---|
| Lexical or semantic search | Ranked hits, snippets, omissions and scores | Indexing, query computation, payload and follow-up reads |
| Read a symbol | Literal content at a pinned revision, with limits | Lookup, source bytes, serialization and delivery |
| Follow dependencies | Candidate targets and relationship evidence | Resolution, traversal, filtering and returned attributes |
| Retrieve a bundle | Several selected source regions and their links | Selection, overlap, backend reads and delivery |
| Execute a diagnostic | Outcome under declared inputs and environment | Execution, setup, observation and any side effects |

A diagnostic can fit the fixed-world core if it observes a reproducible isolated
execution without modifying the source. Editing and then testing requires a
state-transition model \(w_{t+1}\sim P(\cdot\mid w_t,u_t)\), with invalidation of
stale evidence. That extension is not assumed by the first propositions.

## 4 Memory and costs

The first proofs allow the policy to retain its complete transcript and perform
unbounded inference. They measure inspection complexity, not human or LLM
reasoning complexity. A practical agent is a separately specified policy whose
performance can differ substantially from this optimum.

For bounded memory, define an update rule
\(m_{t+1}=F(m_t,u_t,o_t)\) and require all decisions to use \((q,m_t)\), plus
explicitly permitted public state. A bit budget means \(|\mathcal M|\leq2^{B_{bit}}\).
A token budget instead requires a specified serialization and tokenizer. Neither
budget can silently exclude world-dependent pointers, previous queries, provider
history, files, caches, or opaque state still available to the policy.

If source remains retrievable, forgetting a packet can increase recovery cost
without destroying the information in the environment. Irreversible compression
is a different access condition. Persistent server indexes and model-visible
context therefore have separate storage and access accounts.

Record a resource vector rather than treating all lengths as interchangeable:

- preprocessing and update time, index storage, and backend source reads;
- tool computation, calls and sequential round trips;
- delivered bytes, tokenizer-specific tokens, and peak accessible context;
- agent computation or measured inference usage, elapsed time, and observed cost.

For a scalar theorem, state nonnegative weights \(\lambda\) and use a declared
scalar cost \(C_\lambda\). For \(J\) tasks on a maintained index, total cost includes

\[
C_{build}+\sum C_{update}+\sum_{j=1}^{J}C_{query,j}.
\]

Reporting only the last term is an explicit warm-index comparison. Dividing the
first terms by \(J\) requires a specified workload and update process. Measuring
both cold and warm cases avoids assuming preprocessing is either always free or
always repeated. This distinction follows established external-memory and data
structure accounting. [@vitter2006external]

## 5 Objectives and fair comparisons

Given a declared distribution \(D\) over worlds and tasks, an access contract,
and a policy class \(\Pi\), define the ideal frontier

\[
C^*_{\mathcal T,D,\Pi}(\varepsilon)
=\inf_{\pi\in\Pi}\left\{\mathbb E_D[C_\lambda(\pi)]:
\mathbb E_D[L_q(W,A_\pi)]\leq\varepsilon\right\}.
\]

For zero-one loss the constraint is task-error probability. An empty feasible
set has value \(+\infty\). A worst-case counterpart uses supremum cost and loss
over the declared world/task domain. Bayesian average error and correctness on
every possible input are different guarantees.

A scaling claim must specify a family of instances, task distributions and
interfaces indexed by size N, and say whether N counts records, symbols, source
bytes or another quantity. It must also state which other parameters stay fixed.
One repository or arbitrary padding with unrelated files does not establish an
asymptotic claim about real-code workloads.

Comparison claims must fix the task semantics, public information, admissible
prior knowledge, preprocessing allowance, memory, and policy class. A task-aware
oracle is a useful lower benchmark, but is not a fair substitute for an ordinary
tool baseline. Comparing two interfaces under optimal policies also differs from
comparing two hand-set selectors or two observed coding-agent workflows.

An ideal policy that knows the observation and loss model fits established
sequential decision theory. The hard practical question is how to approximate
that policy when the model and task-relevant dependencies are unknown.
[@hay2012computations]

## 6 Sufficient evidence and discovery

For a reachable deterministic history \(h\), let \(\mathcal W(h)\) contain exactly
the worlds consistent with its initial observation and all returned observations.
This is a mathematical set used by the analyst; computing it from real code is
not presumed tractable.

### Proposition 1 When an observation permits a correct decision

A terminal action can be correct for every world in \(\mathcal W(h)\) if and only if

\[
\bigcap_{w\in\mathcal W(h)}\operatorname{Acc}_q(w)\ne\varnothing.
\]

**Proof.** An action correct in every consistent world belongs to every acceptance
set. Conversely, any member of the intersection is correct in every such world.
The finite model allows an ideal decoder to choose it. This is a criterion for
available information, not an algorithm for arbitrary program verification.

For a unique answer, the condition says \(f_q\) is constant on the consistent
worlds. For multiple valid patches, pairwise overlap is insufficient: acceptance
sets \(\{a,b\},\{b,c\},\{a,c\}\) have pairwise overlap but no common action.
This preserves the earlier collision auditor's whole-group condition.

A fixed representation \(z=e(w)\), with no further reads, is sufficient for a
task family exactly when the condition holds in every nonempty fiber of
\((q,z_0,e(w))\). Further source retrieval can split those fibers, so representation
insufficiency alone is not impossibility for a tool-using investigator.

For a finite random unique answer \(Y\), sufficiency corresponds to
\(H(Y\mid H,Q)=0\) on the distribution's support. This does not certify worlds
outside that support. Task-specific compression and characteristic graphs over
possible source states are established information-theoretic objects; their
vertices are not the function vertices in a repository graph.
[@functionalcoloring2010; @tishby2000bottleneck]

### Evidence certificates

In a fixed record-access model, a certificate for \((w,q)\) is a set of observed
records \(S\), with an action \(a\), such that all worlds agreeing on those records
and the initial public information accept \(a\). Let \(\kappa(w,q)\) be its minimum
record cost. Costs here concern revealing distinct records, excluding discovery
overhead. A correct transcript consisting solely of such reads supplies a
certificate, so its record cost is at least \(\kappa(w,q)\).

The certificate is defined with hindsight. It need not be identifiable in advance
or recognizable efficiently. Minimal sufficient sets can be represented as a
task- and world-dependent hypergraph, but supplying that hypergraph would give
the policy substantial additional information. It is an analysis object unless
an extraction method is separately specified. This uses established certificate
and decision-tree concepts. [@buhrman2002decisiontrees]

### Proposition 2 Small certificates can require expensive discovery

There are \(N\geq1\) addressable records. Exactly one is marked; its payload is an
arbitrary bit. The task is to return that bit. Only individual record reads are
available; the public structure, identifiers, and metadata reveal no marked
location or payload. No index or precomputed answer is supplied.

Every world has a one-record certificate. Nevertheless, the optimal deterministic
zero-error policy has worst-case cost \(N\) record reads.

**Proof.** Reading the marked record determines the answer, and without any reads
both answer bits remain possible. For the lower bound, an adversary answers
unmarked on the first \(N-1\) distinct reads. The last record must then be marked,
but its payload can still be either bit, so it too must be read. Scanning all
records attains the bound.

This is a promise problem, not a claim about every Boolean function or every
repository. A search operation that reveals the mark changes the access model;
its backend scanning or indexing must then be accounted for. The example shows
why evidence size alone cannot predict investigation cost.

## 7 Adaptation and the cost of large neighborhoods

### Proposition 3 Exact separation for a routing tree

Fix \(d\geq2\) and depth \(r\geq1\). The public graph is a complete rooted
\(d\)-ary tree, with

\[
N=\sum_{i=0}^{r}d^i.
\]

Each internal vertex has one hidden selector in \(\{1,\ldots,d\}\); each leaf has
one hidden bit. All assignments are admissible worlds. The task is to follow
the selected children from the known root and return the reached leaf's bit.
A read reveals one vertex record. Both policies know the topology and routing
semantics. There are no summaries, extra search predicates, or observable hashes.

The exact worst-case deterministic zero-error read complexities are:

| Policy class | Record reads |
|---|---:|
| Sequential adaptive reads | \(r+1\) |
| One batch fixed before observing any selector or payload | \(N\) |

**Adaptive upper bound.** Read the \(r\) selectors along the selected path and
then its leaf. This uses \(r+1\) records.

**Adaptive lower bound.** Choose a path whose leaf bit is zero; set every other
leaf to one and choose path selectors leading to that zero leaf. Flipping the
selected leaf changes the answer. Changing any one path selector to a different
child also changes the answer, regardless of downstream selectors, because all
leaves in that alternative subtree are one. If an exact policy fails to read
one of these \(r+1\) records, modifying that record yields the same transcript
and a different answer. All must therefore be read on this world.

**Fixed-batch lower bound.** Every leaf can be made the selected leaf, so omitting
it leaves an indistinguishable pair with different payloads. Every internal
selector is also essential: route to that vertex and assign zero to all leaves
under one child and one to all leaves under another. Two assignments differing
only in that selector require different answers. A fixed successful batch must
therefore contain every vertex. Reading all \(N\) vertices is sufficient.

For fixed \(d\), this is \(\Theta(\log N)\) versus \(\Theta(N)\). It compares
policy classes under the same graph and record access. It does not prove that
graph search universally beats text search, or that CodeGraph implements the
adaptive optimal policy. Root discovery and interpretation of routing code are
provided by this restricted model. They are costs to restore in later models.

The required output here is a bit. A repair task may instead admit a single
general patch that works for every configuration without revealing that bit.
Proposition 1 must therefore be checked before transferring this inspection
lower bound to a repair problem.

### Round trips change the comparison

Let each record cost \(c>0\) and each tool call have overhead \(h\geq0\), in the
same declared synthetic units. The two exhibited implementations cost

\[
C_{path}=(r+1)(c+h),\qquad C_{all}=Nc+h.
\]

Sequential path reading is cheaper exactly when

\[
rh<c(N-r-1).
\]

This compares these two strategies; it is not an optimum over hybrid batches.
A tool may follow the route internally and return the result in one call. Its
backend still reads the path, and interpreting the routing rule is part of that
tool's capability and cost. Backend adaptivity and agent round trips must be
distinguished. The decision-tree and local-computation literatures provide
relevant foundations for further analysis. [@buhrman2002decisiontrees;
@rubinfeld2011local]

## 8 What an ideal tool advantage would establish

### Proposition 4 Dominance by simulation

Suppose system \(\mathcal T_A\) can simulate every operation of \(\mathcal T_B\),
including its initial observations, permitted state, and returned content,
with no greater declared total cost and within the same resource constraints.
Assume the policy class for A includes those simulations. Then A's ideal
cost-error frontier is no worse than B's.

**Proof.** Replace every B operation in any feasible B policy with its A
simulation. Induction over its history preserves observations and the terminal
action, while the simulation assumptions preserve feasibility and do not increase
cost. Taking the infimum over B policies gives the result.

The condition includes preprocessing and memory; an expensive index is not a
free simulation. It also concerns optimal policy classes. A particular LLM can
choose a worse investigation when given another tool, so interface inclusion
does not establish observed-agent improvement. Conversely, a restrictive tool
can help a bounded agent by doing useful computation internally; its cost belongs
in the account rather than in a claim of newly created information.

## 9 A conditional explanation of CodeGraph ranking

The inspected CodeGraph revision is
`f72c9d2efb14454ff4f9fd7b8460abd82f19a287`. Its graph relevance function uses
selected call/reference-related edges in both directions, a seed distribution,
restart probability \(\alpha=0.25\), and 25 iterations. The broader explore
operation adds file aggregation, lexical guards, pinned targets, and source
budget rules. The source mapping and review limits are in the
[implementation review](../sources/CODEBASE_MODEL_SOURCES_2026-11-13.md).
[@codegraph-f72c9d2]

### Proposition 5 When restart scores justify selection

Fix a finite graph, row-stochastic transition matrix \(P\), and initial vertex
distribution \(s\). An isolated vertex stays in place. Suppose a task needs
exactly one evidence vertex, generated by starting from \(s\), stopping with
probability \(\alpha\in(0,1)\), or taking a transition and repeating. Then the
required vertex has distribution

\[
p=\alpha\sum_{j=0}^{\infty}(1-\alpha)^j(P^\top)^j s,
\qquad p=\alpha s+(1-\alpha)P^\top p.
\]

If every vertex costs one unit, reading it reveals all needed evidence, and a
single batch may contain at most \(k\) vertices for an integer
\(0\leq k\leq |V|\), selecting the \(k\) largest
components of \(p\) maximizes the probability of obtaining the needed evidence.

This is an evidence-coverage objective. Turning coverage into a correct terminal
action requires a separately specified decoder.

**Proof.** The process stops after exactly \(j\) transitions with probability
\(\alpha(1-\alpha)^j\), giving the displayed mixture. The series converges and
satisfies the fixed-point equation. A set \(S\) contains the needed vertex with probability
\(\sum_{v\in S}p_v\). Replacing a selected vertex by an unselected vertex of
larger mass cannot decrease this sum; repeated replacements give a top-k set.

Power iteration converges because \(P^\top\) is nonexpansive in the L1 norm, so
each update contracts differences by \(1-\alpha\). From any initial probability
vector the distance to \(p\) after \(t\) updates is at most
\(2(1-\alpha)^t\). The bound applies in exact arithmetic to the stated matrix.

This is a conditional rationale for a graph score. The task law is an assumption,
not a distribution inferred from CodeGraph's implementation. Real tasks may need
several complementary records, costs vary, and source packets aggregate symbols
into files. Those changes invalidate this simple top-k argument. Nor does a bound
on numerical convergence bound repair error. A useful empirical question is
whether graph proximity predicts needed evidence after controlling for lexical
matches, symbol popularity, and task type.

A predictive use requires estimating or justifying the task law independently
of the ranking, then evaluating on tasks excluded from calibration. Choosing a
law solely because it makes an existing heuristic optimal supplies no evidence
that the heuristic will work on the intended workload.

## 10 Extensions that need additional assumptions

| Extension | Required specification | Initial research question |
|---|---|---|
| Imperfect extracted graph | Reference relation, error model, fallback access and calibration | Which missed relations destroy all cheap certificates, and which merely add reads? |
| Unknown task location | Seed-discovery observations and costs | When is finding the relevant neighborhood harder than reading it? |
| Joint evidence | Acceptance conditions for bundles, with actual source costs | When do complementary records defeat marginal relevance scores? |
| Bounded memory | Complete accessible-state contract and recovery costs | Which distinctions should survive between investigations? |
| Multiple tasks | Workload, reusable index or summaries, updates and invalidation | When does shared preprocessing pay for itself? |
| Edits and tests | State transitions, diagnostic outcomes and regression obligations | How should inspection and verification alternate? |
| Bounded agent reasoning | Agent policy or measurable approximation assumptions | When does useful evidence become usable evidence? |

For a fixed needed path, conditional per-hop failure bounds can be combined by
a union bound without independence. The difficult part is establishing those
conditional bounds on the task distribution. Repository-wide edge accuracy or
uncalibrated resolver confidence does not supply them.

Complementary evidence also prevents automatic use of diminishing-returns
guarantees. For independent fair bits U and V, either alone gives zero information
about U XOR V, while both determine it. The existing finite model already uses
this example. Adaptive-submodularity guarantees require their own conditions;
they are not generic guarantees for code retrieval. [@golovin2017adaptive]

Large N alone cannot establish an advantage. Relevant parameters include
certificate size, discovery cost, dependency branching and depth, ambiguity,
source-unit sizes, query overhead, update frequency, and the agent's ability to
interpret observations. Unrelated added files and densely coupled added files
should not be treated as the same scaling operation.

## 11 Iteration plan and acceptance criteria

The next iteration should improve a small set of explicit models rather than
add unconstrained notation. Keep this file as the dated foundation and increment
its version; record changed assumptions and any withdrawn statements. Frozen
experiments and source snapshots remain separate.

| Iteration | Concrete deliverable | Acceptance condition |
|---|---|---|
| 0.1, this draft | Definitions, five elementary propositions, implementation mapping | Assumptions and proof scope are stated; no practical gain inferred |
| 0.2, proposed | Adversarial proof review and finite verification for routing, discovery and multi-action examples | Independent formulations agree; counterexamples and failures retained |
| 0.3, proposed | One imperfect-graph model and a budgeted batching model | At least one upper bound, one obstruction, and a stated regime change |
| 0.4, proposed | Mapping to a small set of pinned real repository tasks | Each abstraction assumption has supporting evidence or an explicit mismatch |
| Later, unperformed | Controlled tool and agent comparison | Same information access and budgets; strong baselines; source, backend, and agent costs separated |

The next proof questions are whether noisy paths with fallback still permit a
useful separation, and how many adaptive rounds are worth their overhead.
The next empirical question is whether sufficient evidence is usually local
and cheaply discoverable for a declared task family. These are open questions,
not assumptions that every large repository must satisfy.

Before a real-agent comparison, compare the implemented policy with simple
lexical search and source reading, structural neighborhood retrieval, and a
clearly labeled oracle lower benchmark. Hold the decoder fixed when isolating
retrieval. Then separately measure the complete workflow, including voluntary
tool use and interpretation. A theorem about an ideal decoder and a finite
diagnostic are distinct from an observed repair improvement.

## 12 Status and revision record

Version 0.1 establishes a proposed common language and provides written proofs
of elementary restricted statements. No new model experiments, provider calls,
CodeGraph execution, finite enumeration, or independent proof certification are
reported here. Numerical or empirical claims from earlier studies retain their
original scope and evidence paths.

The immediate review obligations are the observer's full information contract,
the fair-baseline assumptions in Proposition 3, the distinction between one
batch and general nonadaptive or multiround policies, and the unvalidated task
law in Proposition 5. Bibliographic comparison continues before any novelty claim.
